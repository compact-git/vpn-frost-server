"""証明書(自前CA / Let's Encrypt)。導入者ごとにどちらか1つを選び、あとから切り替えられる。"""
import datetime
import ipaddress
import os
import shutil
import subprocess

from . import config as C
from . import strongswan as W

CA_DIR = os.path.join(C.STATE_DIR, "ca")
CA_KEY = os.path.join(CA_DIR, "ca.key")
CA_CERT = os.path.join(CA_DIR, "ca.pem")
OWN_KEY = os.path.join(CA_DIR, "server.key")
OWN_CERT = os.path.join(CA_DIR, "server.pem")
LE_NAME = "vfse"
LE_LIVE = "/etc/letsencrypt/live/" + LE_NAME
LE_RENEWAL = os.environ.get("VFSE_LE_RENEWAL", "/etc/letsencrypt/renewal/%s.conf" % LE_NAME)
VFSE_BIN = "/usr/local/sbin/vfse"


def _run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", "replace") if isinstance(r.stderr, bytes) else r.stderr
        raise RuntimeError("%s: %s" % (cmd[0], (err or "").strip()[-800:]))
    return r


def pki_bin():
    """strongSwan の pki コマンド(OS によって名前や場所が違う)。"""
    for name in ("pki", "strongswan-pki"):
        p = shutil.which(name)
        if p:
            return p
    for p in ("/usr/libexec/strongswan/pki", "/usr/lib/strongswan/pki"):
        if os.path.exists(p):
            return p
    return "pki"


def _pki(*args):
    return _run([pki_bin(), *args]).stdout


def ca_cn(fqdn):
    return "VPN Frost SE CA (%s)" % fqdn


def is_ip(name):
    try:
        ipaddress.ip_address(name)
        return True
    except ValueError:
        return False


def _nc(name):
    return name + ("/32" if ":" not in name else "/128") if is_ip(name) else name


class NeedNewCA(Exception):
    """今の CA では発行できない名前がある(名前制約のため)。CA の作り直しが必要。"""


# ---------- 自前CA ----------
def ensure_ca(names):
    """CA がなければ作る。名前制約を付け、このサーバーの名前にしか証明書を発行できない CA にする。"""
    if isinstance(names, str):
        names = [names]
    os.makedirs(CA_DIR, mode=0o700, exist_ok=True)
    if os.path.exists(CA_CERT):
        return False
    if not os.path.exists(CA_KEY):
        key = _pki("--gen", "--type", "rsa", "--size", "3072", "--outform", "pem")
        C.write_private(CA_KEY, key.decode())
    args = ["--self", "--ca", "--lifetime", "3650", "--in", CA_KEY, "--type", "rsa",
            "--dn", "CN=%s, O=VPN Frost SE" % ca_cn(names[0])]
    # 名前制約は、名前(と IP アドレス)が 1 つずつのときだけ付ける。
    # strongSwan(Android の strongSwan アプリや Linux)は、同じ種類の制約が 2 つ以上あると
    # どの証明書も受け付けないため(制約の 1 つ 1 つにすべての名前が合うことを求める)。
    dns = [n for n in names if not is_ip(n)]
    ips = [n for n in names if is_ip(n)]
    if len(dns) <= 1 and len(ips) <= 1:
        for n in names:
            args += ["--nc-permitted", _nc(n)]
    cert = _pki(*args, "--outform", "pem")
    C.write_private(CA_CERT, cert.decode(), 0o644)
    return True


def ca_permitted():
    """CA の名前制約で許されている名前([] なら制約なし)。"""
    txt = _x509(CA_CERT, "-text") if os.path.exists(CA_CERT) else ""
    out, inside = [], False
    for line in txt.splitlines():
        t = line.strip()
        if t.startswith("Permitted:"):
            inside = True
            continue
        if inside:
            if t.startswith("DNS:"):
                out.append(t[4:].lower())
            elif t.startswith("IP:"):
                out.append(t[3:].split("/")[0])
            else:
                break
    return out


def ca_allows(names):
    allowed = ca_permitted()
    if not allowed:
        return True
    for n in names:
        if is_ip(n):
            if n not in allowed:
                return False
        elif not any(n == a or n.endswith("." + a) for a in allowed if not is_ip(a)):
            return False
    return True


def recreate_ca(cfg):
    """CA を作り直す(名前を増やしたとき)。端末には CA 証明書を入れ直してもらう必要がある。"""
    for p in (CA_CERT, CA_KEY, OWN_CERT, OWN_KEY):
        try:
            os.unlink(p)
        except FileNotFoundError:
            pass
    names = W.server_names(cfg)
    ensure_ca(names)
    issue_own(names)
    if cfg["cert_mode"] == "ownca":
        deploy(cfg)


def issue_own(names, days=825):
    if isinstance(names, str):
        names = [names]
    if not os.path.exists(CA_KEY):
        raise RuntimeError("ca-key-missing")
    if not ca_allows(names):
        raise NeedNewCA(",".join(names))
    key = _pki("--gen", "--type", "rsa", "--size", "3072", "--outform", "pem")
    C.write_private(OWN_KEY, key.decode())
    pub = _run([pki_bin(), "--pub", "--in", OWN_KEY, "--type", "rsa"]).stdout
    cmd = [pki_bin(), "--issue", "--lifetime", str(days), "--cacert", CA_CERT, "--cakey", CA_KEY,
           "--dn", "CN=%s" % names[0]]
    for n in names:
        cmd += ["--san", n]
    cmd += ["--flag", "serverAuth", "--flag", "ikeIntermediate", "--outform", "pem"]
    cert = _run(cmd, input=pub).stdout
    C.write_private(OWN_CERT, cert.decode(), 0o644)


def cert_names(path):
    """証明書の SAN に入っている名前。"""
    txt = _x509(path, "-ext", "subjectAltName")
    out = []
    for part in txt.replace("\n", ",").split(","):
        part = part.strip()
        if part.startswith("DNS:"):
            out.append(part[4:].lower())
        elif part.startswith("IP Address:"):
            out.append(part[11:])
    return out


# ---------- Let's Encrypt ----------
def le_obtain(cfg):
    fqdn = cfg["fqdn"]
    if is_ip(fqdn):
        raise RuntimeError("le-ip")   # Let's Encrypt は名前で使う(IP アドレスでは使わない)
    cmd = ["certbot", "certonly", "--non-interactive", "--agree-tos", "--cert-name", LE_NAME,
           "--key-type", "rsa", "--rsa-key-size", "3072", "-d", fqdn,
           "--deploy-hook", VFSE_BIN + " cert deploy"]
    if cfg.get("le_email"):
        cmd += ["-m", cfg["le_email"]]
    else:
        cmd += ["--register-unsafely-without-email"]
    from . import dyndns
    if dyndns.le_challenge(cfg) == "http":
        cmd += ["--standalone", "--preferred-challenges", "http"]
    else:
        cmd += ["--manual", "--preferred-challenges", "dns",
                "--manual-auth-hook", VFSE_BIN + " mydns acme-auth",
                "--manual-cleanup-hook", VFSE_BIN + " mydns acme-cleanup"]
    _run(cmd, timeout=600)


# ---------- strongSwan へ配置 ----------
def current_files(cfg):
    if cfg["cert_mode"] == "letsencrypt":
        return (os.path.join(LE_LIVE, "cert.pem"), os.path.join(LE_LIVE, "privkey.pem"),
                os.path.join(LE_LIVE, "chain.pem"))
    return OWN_CERT, OWN_KEY, CA_CERT


def split_pem(path):
    """PEM ファイルの中の証明書を 1 枚ずつに分ける(Let's Encrypt の chain.pem は 2 枚入り)。"""
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    out, cur = [], None
    for line in txt.splitlines():
        if line.startswith("-----BEGIN CERTIFICATE-----"):
            cur = [line]
        elif cur is not None:
            cur.append(line)
            if line.startswith("-----END CERTIFICATE-----"):
                out.append("\n".join(cur) + "\n")
                cur = None
    return out


def _place_split(certs_pem, d, base, ext):
    """1 枚ずつ別のファイルに置く(strongSwan・SoftEther は 1 つのファイルから 1 枚しか読まないため)。
    1 枚目は base.ext、2 枚目から base-2.ext …。前に置いた余りのファイルは消す。"""
    names = [base + ext] + ["%s-%d%s" % (base, i, ext) for i in range(2, len(certs_pem) + 1)]
    for n, pem in zip(names, certs_pem):
        C.write_private(os.path.join(d, n), pem, 0o644)
    for f in os.listdir(d):
        stale = f.startswith(base + "-") and f.endswith(ext) and f not in names
        # 以前の手直し(vfse-le-N.pem)も片づける
        if stale or (f.startswith("vfse-le-") and f.endswith(".pem")):
            os.unlink(os.path.join(d, f))


def deploy(cfg):
    """選ばれている方式の証明書を strongSwan と Web UI 用の場所に置き、読み込み直す。"""
    # Let's Encrypt に切り替える途中で certbot から呼ばれたときは何もしない(切り替えの最後に置く)
    if os.environ.get("VFSE_CERT_SWITCHING"):
        return
    cert, key, chain = current_files(cfg)
    for p in (cert, key, chain):
        if not os.path.exists(p):
            raise RuntimeError("missing: " + p)
    d = C.SWANCTL_DIR
    shutil.copyfile(cert, os.path.join(d, "x509", W.SERVER_CERT))
    with open(key, encoding="utf-8") as f:
        C.write_private(os.path.join(d, "private", W.SERVER_KEY), f.read())
    chain_certs = split_pem(chain)
    _place_split(chain_certs, os.path.join(d, "x509ca"), W.CA_CERT[:-4], ".pem")
    # Web UI 用(証明書の後ろに中間証明書をつなげる)
    with open(cert, encoding="utf-8") as a:
        full = a.read().rstrip("\n") + "\n" + "".join(chain_certs)
    C.write_private(os.path.join(C.ETC_DIR, "web.pem"), full, 0o600)
    with open(key, encoding="utf-8") as f:
        C.write_private(os.path.join(C.ETC_DIR, "web.key"), f.read())
    W.reload_creds()
    try:
        to_softether(cfg)
    except Exception:  # noqa  SoftEther に入れられなくても、IKEv2 と Web UI は続ける
        pass
    # Web 画面の証明書を入れ替えるため、Web 画面を入れ直す。
    # 画面から頼まれた操作のときは、結果を画面に届けてから入れ直す(呼び出した側が入れ直す)
    if not os.environ.get("VFSE_NO_WEB_RESTART"):
        subprocess.run(["systemctl", "try-restart", "vfse-web.service"], capture_output=True)


def softether_uses(cfg):
    """SoftEther VPN にも同じ証明書を使うか(新しく入れたときは使う。既存の SoftEther は、いまの証明書を残す)。"""
    v = cfg.get("softether_cert")
    return (cfg.get("mode") == "new") if v is None else bool(v)


def to_softether(cfg):
    """キットの証明書を SoftEther VPN にも入れる(MS-SSTP は、信頼できて名前の合う証明書でないとつながらないため)。"""
    if not softether_uses(cfg):
        return False
    from . import softether as S
    cert, key, chain = current_files(cfg)
    cert_der = _run(["openssl", "x509", "-in", cert, "-outform", "der"]).stdout
    key_der = _run(["openssl", "pkey", "-in", key, "-outform", "der"]).stdout
    S.SoftEther(cfg["admin_password"], cfg["rpc_port"]).set_server_cert(cert_der, key_der)
    # Let's Encrypt のときは中間証明書も送るように、SoftEther の chain_certs に置く
    d = os.path.join(cfg.get("softether_dir", ""), "chain_certs")
    if os.path.isdir(cfg.get("softether_dir", "")):
        os.makedirs(d, exist_ok=True)
        # Let's Encrypt の中間証明書は 2 枚(YR1 と、ISRG Root X1 の署名つきの Root YR)。1 枚ずつ置く
        pems = split_pem(chain) if cfg["cert_mode"] == "letsencrypt" else []
        if pems:
            _place_split(pems, d, "vfse-chain", ".crt")
        else:
            for f in os.listdir(d):
                if f.startswith("vfse-chain") and f.endswith(".crt"):
                    os.unlink(os.path.join(d, f))
    return True


def setup(cfg, mode=None):
    """方式を決めて証明書を用意する。切り替えのときも使う。"""
    mode = mode or cfg["cert_mode"]
    names = W.server_names(cfg)
    # 自前CA はどちらの方式でも作っておく(切り替えたときに作り直さなくて済むように)
    ensure_ca(names)
    if mode == "letsencrypt":
        os.environ["VFSE_CERT_SWITCHING"] = "1"
        try:
            le_obtain(cfg)
        finally:
            os.environ.pop("VFSE_CERT_SWITCHING", None)
    elif not os.path.exists(OWN_CERT) or cert_names(OWN_CERT) != names:
        issue_own(names)
    cfg["cert_mode"] = mode
    C.save(cfg)
    deploy(cfg)


# ---------- 時間のかかる操作(切り替え・作り直し)の進み具合 ----------
# Web UI の外(systemd-run)で動かし、進み具合と結果をファイルに残す。
# Web UI が途中で再起動しても、画面は結果を読み直して表示できる。
JOB_FILE = os.path.join(C.STATE_DIR, "cert-job.json")
JOB_UNIT = "vfse-cert"


def job_write(**kw):
    import json
    import time
    d = job_read() or {}
    d.update(kw)
    d["time"] = int(time.time())
    C.write_private(JOB_FILE, json.dumps(d, ensure_ascii=False), 0o600)


def job_read():
    import json
    try:
        with open(JOB_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def job_running():
    r = subprocess.run(["systemctl", "is-active", JOB_UNIT + ".service"], capture_output=True, text=True)
    return r.stdout.strip() in ("active", "activating")


def job_status():
    d = job_read()
    if not d:
        return None
    # 途中で止まった(電源が切れたなど)ときは、失敗として見せる
    if d.get("state") == "running" and not job_running():
        d["state"] = "failed"
        d["error"] = d.get("error") or "interrupted"
    return d


def short_error(e):
    """画面に出す失敗の理由(長いときは後ろを残す)。"""
    msg = str(e).strip()
    return msg[-600:]


# ---------- 情報 ----------
def _x509(path, *opts):
    r = subprocess.run(["openssl", "x509", "-noout", "-in", path, *opts], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def cert_subject_cn(path):
    s = _x509(path, "-subject", "-nameopt", "multiline")
    for line in s.splitlines():
        line = line.strip()
        if line.startswith("commonName"):
            return line.split("=", 1)[1].strip()
    return ""


def not_after(path):
    s = _x509(path, "-enddate")
    if not s.startswith("notAfter="):
        return None
    return datetime.datetime.strptime(s[9:].replace("  ", " "), "%b %d %H:%M:%S %Y %Z").replace(
        tzinfo=datetime.timezone.utc)


def info(cfg):
    cert, _key, _chain = current_files(cfg)
    end = not_after(cert) if os.path.exists(cert) else None
    days = None
    if end:
        days = (end - datetime.datetime.now(datetime.timezone.utc)).days
    return {
        "mode": cfg["cert_mode"],
        "fqdn": cfg["fqdn"],
        "not_after": end.isoformat() if end else None,
        "days_left": days,
        "ca_key_present": os.path.exists(CA_KEY),
        "ca_present": os.path.exists(CA_CERT),
        "names": W.server_names(cfg),
        "cert_names": cert_names(cert) if os.path.exists(cert) else [],
        "ca_allows": ca_allows(W.server_names(cfg)),
    }


def le_renewal_sync(cfg):
    """certbot の自動更新の設定を、いまのダイナミック DNS に合わせる(DNS 認証 ⇔ 80番ポート)。
    ダイナミック DNS のサービスを変えても、証明書を取り直さずに次の更新が通るようにする。変えたら True。"""
    from . import dyndns
    try:
        with open(LE_RENEWAL, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        return False
    if dyndns.le_challenge(cfg) == "dns":
        want = ["authenticator = manual",
                "manual_auth_hook = %s mydns acme-auth" % VFSE_BIN,
                "manual_cleanup_hook = %s mydns acme-cleanup" % VFSE_BIN,
                "pref_challs = dns-01,"]
    else:
        want = ["authenticator = standalone", "pref_challs = http-01,"]
    drop = ("authenticator", "manual_auth_hook", "manual_cleanup_hook", "pref_challs")
    out, in_params, placed = [], False, False
    for ln in lines:
        head = ln.strip()
        if head.startswith("["):
            if in_params and not placed:
                out += want
                placed = True
            in_params = head == "[renewalparams]"
            out.append(ln)
            continue
        if in_params and head.split("=")[0].strip() in drop:
            continue
        out.append(ln)
    if in_params and not placed:
        out += want
        placed = True
    if not placed or out == lines:
        return False
    write_if_changed_plain(LE_RENEWAL, "\n".join(out) + "\n")
    return True


def write_if_changed_plain(path, text):
    with open(path + ".vfse-tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(path + ".vfse-tmp", 0o644)
    os.replace(path + ".vfse-tmp", path)


def renew_if_needed(cfg, threshold_days=45):
    """自前CA のサーバー証明書は期限が近づいたら自動で作り直す(Let's Encrypt は certbot が更新する)。"""
    if cfg["cert_mode"] != "ownca":
        return False
    end = not_after(OWN_CERT) if os.path.exists(OWN_CERT) else None
    if end and (end - datetime.datetime.now(datetime.timezone.utc)).days > threshold_days:
        return False
    if not os.path.exists(CA_KEY):
        return False   # CA の秘密鍵を取り外している場合は自動更新できない(画面で知らせる)
    issue_own(W.server_names(cfg))
    deploy(cfg)
    return True


def ca_der():
    return _run(["openssl", "x509", "-in", CA_CERT, "-outform", "der"]).stdout


def ca_pem():
    with open(CA_CERT, encoding="utf-8") as f:
        return f.read()
