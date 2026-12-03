"""証明書(自前CA / Let's Encrypt)。導入者ごとにどちらか1つを選び、あとから切り替えられる。"""
import datetime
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
VFSE_BIN = "/usr/local/sbin/vfse"


def _run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", "replace") if isinstance(r.stderr, bytes) else r.stderr
        raise RuntimeError("%s: %s" % (cmd[0], (err or "").strip()[-800:]))
    return r


def _pki(*args):
    return _run(["pki", *args]).stdout


def ca_cn(fqdn):
    return "VPN Frost SE CA (%s)" % fqdn


# ---------- 自前CA ----------
def ensure_ca(fqdn):
    """CA がなければ作る。名前制約を付け、このサーバーの名前にしか証明書を発行できない CA にする。"""
    os.makedirs(CA_DIR, mode=0o700, exist_ok=True)
    if os.path.exists(CA_CERT):
        return False
    if not os.path.exists(CA_KEY):
        key = _pki("--gen", "--type", "rsa", "--size", "3072", "--outform", "pem")
        C.write_private(CA_KEY, key.decode())
    cert = _pki("--self", "--ca", "--lifetime", "3650", "--in", CA_KEY, "--type", "rsa",
                "--dn", "CN=%s, O=VPN Frost SE" % ca_cn(fqdn),
                "--nc-permitted", fqdn, "--outform", "pem")
    C.write_private(CA_CERT, cert.decode(), 0o644)
    return True


def issue_own(fqdn, days=825):
    if not os.path.exists(CA_KEY):
        raise RuntimeError("ca-key-missing")
    key = _pki("--gen", "--type", "rsa", "--size", "3072", "--outform", "pem")
    C.write_private(OWN_KEY, key.decode())
    pub = _run(["pki", "--pub", "--in", OWN_KEY, "--type", "rsa"]).stdout
    cert = _run(["pki", "--issue", "--lifetime", str(days), "--cacert", CA_CERT, "--cakey", CA_KEY,
                 "--dn", "CN=%s" % fqdn, "--san", fqdn,
                 "--flag", "serverAuth", "--flag", "ikeIntermediate", "--outform", "pem"],
                input=pub).stdout
    C.write_private(OWN_CERT, cert.decode(), 0o644)


# ---------- Let's Encrypt ----------
def le_obtain(cfg):
    fqdn = cfg["fqdn"]
    cmd = ["certbot", "certonly", "--non-interactive", "--agree-tos", "--cert-name", LE_NAME,
           "--key-type", "rsa", "--rsa-key-size", "3072", "-d", fqdn,
           "--deploy-hook", VFSE_BIN + " cert deploy"]
    if cfg.get("le_email"):
        cmd += ["-m", cfg["le_email"]]
    else:
        cmd += ["--register-unsafely-without-email"]
    if cfg.get("le_challenge") == "http":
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


def deploy(cfg):
    """選ばれている方式の証明書を strongSwan と Web UI 用の場所に置き、読み込み直す。"""
    cert, key, chain = current_files(cfg)
    for p in (cert, key, chain):
        if not os.path.exists(p):
            raise RuntimeError("missing: " + p)
    d = C.SWANCTL_DIR
    shutil.copyfile(cert, os.path.join(d, "x509", W.SERVER_CERT))
    with open(key, encoding="utf-8") as f:
        C.write_private(os.path.join(d, "private", W.SERVER_KEY), f.read())
    shutil.copyfile(chain, os.path.join(d, "x509ca", W.CA_CERT))
    # Web UI 用(証明書の後ろに中間証明書をつなげる)
    with open(cert, encoding="utf-8") as a, open(chain, encoding="utf-8") as b:
        full = a.read().rstrip("\n") + "\n" + b.read()
    C.write_private(os.path.join(C.ETC_DIR, "web.pem"), full, 0o600)
    with open(key, encoding="utf-8") as f:
        C.write_private(os.path.join(C.ETC_DIR, "web.key"), f.read())
    W.reload_creds()
    subprocess.run(["systemctl", "try-restart", "vfse-web.service"], capture_output=True)


def setup(cfg, mode=None):
    """方式を決めて証明書を用意する。切り替えのときも使う。"""
    mode = mode or cfg["cert_mode"]
    fqdn = cfg["fqdn"]
    # 自前CA はどちらの方式でも作っておく(切り替えたときに作り直さなくて済むように)
    ensure_ca(fqdn)
    if mode == "letsencrypt":
        le_obtain(cfg)
    elif not os.path.exists(OWN_CERT) or cert_subject_cn(OWN_CERT) != fqdn:
        issue_own(fqdn)
    cfg["cert_mode"] = mode
    C.save(cfg)
    deploy(cfg)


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
    }


def renew_if_needed(cfg, threshold_days=45):
    """自前CA のサーバー証明書は期限が近づいたら自動で作り直す(Let's Encrypt は certbot が更新する)。"""
    if cfg["cert_mode"] != "ownca":
        return False
    end = not_after(OWN_CERT) if os.path.exists(OWN_CERT) else None
    if end and (end - datetime.datetime.now(datetime.timezone.utc)).days > threshold_days:
        return False
    if not os.path.exists(CA_KEY):
        return False   # CA の秘密鍵を取り外している場合は自動更新できない(画面で知らせる)
    issue_own(cfg["fqdn"])
    deploy(cfg)
    return True


def ca_der():
    return _run(["openssl", "x509", "-in", CA_CERT, "-outform", "der"]).stdout


def ca_pem():
    with open(CA_CERT, encoding="utf-8") as f:
        return f.read()
