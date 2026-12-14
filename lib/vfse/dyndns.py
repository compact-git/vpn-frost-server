"""ダイナミック DNS(サーバーのアドレスに使う名前に、いまのグローバル IP アドレスを知らせる)。

選べるサービス(cfg["ddns"]["service"]):
- mydns   … MyDNS.jp(おすすめ)。IP の通知と、Let's Encrypt の DNS 認証(DirectEdit)
- duckdns … DuckDNS。IP の通知と、Let's Encrypt の DNS 認証(TXT)
- dyndns2 … No-IP・Dynu など、dyndns2 方式に対応したサービス。IP の通知だけ
- url     … サービスが案内する「更新用の URL」を開く。IP の通知だけ
- none    … 使わない(固定のグローバル IP アドレス・ほかの機械が通知している など)

Let's Encrypt の DNS 認証は mydns と duckdns だけ。ほかは HTTP 認証(80 番を転送)か自前CA。
MyDNS の ID・パスワードは、前からの cfg["mydns"] にそのまま置く(Multi Frost Server も enabled を見ている)。
"""
import base64
import datetime
import logging
import os
import time
import urllib.parse
import urllib.request

from . import config as C

log = logging.getLogger("vfse.dyndns")

SERVICES = ("mydns", "duckdns", "dyndns2", "url", "none")
DNS01 = ("mydns", "duckdns")
LABELS = {"mydns": "MyDNS", "duckdns": "DuckDNS", "dyndns2": "dyndns2", "url": "URL", "none": "-"}
LABELS_LONG = {"mydns": "MyDNS.jp(おすすめ)/ MyDNS.jp (recommended)",
               "duckdns": "DuckDNS",
               "dyndns2": "No-IP・Dynu など(dyndns2 方式)/ No-IP, Dynu, etc. (dyndns2)",
               "url": "更新用の URL を開く / Open an update URL",
               "none": "使わない / None"}               # Let's Encrypt の DNS 認証に使えるサービス
NOTIFY_INTERVAL = 3600                     # IP が変わらなくても 1 時間ごとに通知する
IP_CHECK_URLS = ["https://api.ipify.org", "https://ipv4.icanhazip.com", "https://checkip.amazonaws.com"]
IP6_CHECK_URLS = ["https://api6.ipify.org", "https://ipv6.icanhazip.com"]

MYDNS_NOTIFY = {"ipv4": "https://ipv4.mydns.jp/login.html", "ipv6": "https://ipv6.mydns.jp/login.html"}
MYDNS_DIRECTEDIT = "https://www.mydns.jp/directedit.html"
DUCKDNS_UPDATE = "https://www.duckdns.org/update"
# dyndns2 のよく使うサーバー(画面で選べる。ほかは自由に書ける)
DYNDNS2_PRESETS = {"noip": "dynupdate.no-ip.com", "dynu": "api.dynu.com"}
# 名前の終わり方から、サービスの見当をつける(初期設定の初期値)
SUFFIX_HINTS = (
    ("mydns.jp", "mydns", ""),
    ("duckdns.org", "duckdns", ""),
    (".ddns.net", "dyndns2", "noip"), (".hopto.org", "dyndns2", "noip"), (".zapto.org", "dyndns2", "noip"),
    (".sytes.net", "dyndns2", "noip"), (".myftp.org", "dyndns2", "noip"), (".servebeer.com", "dyndns2", "noip"),
    (".dynu.net", "dyndns2", "dynu"), (".freeddns.org", "dyndns2", "dynu"), (".mywire.org", "dyndns2", "dynu"),
)


# ---------------------------------------------------------------- 設定
def settings(cfg):
    """cfg["ddns"] を、足りないキーを補って返す(前の版の設定は MyDNS の有無から作る)。"""
    d = dict(cfg.get("ddns") or {})
    if d.get("service") not in SERVICES:
        d["service"] = "mydns" if (cfg.get("mydns") or {}).get("enabled") else "none"
    d.setdefault("duckdns_token", "")
    d.setdefault("dyndns2_server", DYNDNS2_PRESETS["noip"])
    d.setdefault("dyndns2_user", "")
    d.setdefault("dyndns2_password", "")
    d.setdefault("url4", "")
    d.setdefault("url6", "")
    d.setdefault("ipv6", bool((cfg.get("mydns") or {}).get("ipv6")))
    return d


def apply_settings(cfg, d):
    """cfg に書き戻す。MyDNS の enabled・ipv6 も合わせる(Multi Frost Server などが見ている)。"""
    d = dict(d)
    cfg["ddns"] = d
    m = cfg.setdefault("mydns", {"enabled": False, "master_id": "", "password": "", "ipv6": False})
    m["enabled"] = d["service"] == "mydns"
    m["ipv6"] = bool(d.get("ipv6"))
    if d["service"] not in DNS01 and cfg.get("le_challenge") in ("mydns", "dns"):
        cfg["le_challenge"] = "http"
    return cfg


def guess(fqdn):
    """名前からサービスの見当をつける: (service, dyndns2 のプリセット名)。分からなければ ("", "")。"""
    f = (fqdn or "").lower()
    for suf, svc, preset in SUFFIX_HINTS:
        if f.endswith(suf):
            return svc, preset
    return "", ""


def service(cfg):
    return settings(cfg)["service"]


def dns01_ok(cfg):
    return service(cfg) in DNS01


def le_challenge(cfg):
    """Let's Encrypt でいま実際に使う認証: "dns" か "http"。"""
    if cfg.get("le_challenge") == "http" or not dns01_ok(cfg):
        return "http"
    return "dns"


def configured(cfg):
    """通知に必要なものがそろっているか。"""
    d, m = settings(cfg), cfg.get("mydns") or {}
    s = d["service"]
    if s == "mydns":
        return bool(m.get("master_id") and m.get("password"))
    if s == "duckdns":
        return bool(d["duckdns_token"] and duck_domain(cfg))
    if s == "dyndns2":
        return bool(d["dyndns2_server"] and d["dyndns2_user"] and d["dyndns2_password"])
    if s == "url":
        return bool(d["url4"] or d["url6"])
    return False


def public_view(cfg):
    """画面・他のキット向け(パスワード・トークンは出さない)。"""
    d, m = settings(cfg), cfg.get("mydns") or {}
    return {"service": d["service"], "name": cfg.get("fqdn", ""), "ipv6": bool(d.get("ipv6")),
            "dns01": d["service"] in DNS01, "configured": configured(cfg),
            "mydns_id": m.get("master_id", ""), "mydns_has_password": bool(m.get("password")),
            "duckdns_has_token": bool(d["duckdns_token"]),
            "dyndns2_server": d["dyndns2_server"], "dyndns2_user": d["dyndns2_user"],
            "dyndns2_has_password": bool(d["dyndns2_password"]),
            "url4_set": bool(d["url4"]), "url6_set": bool(d["url6"]),
            "status": C.load_status().get("ddns")}


# ---------------------------------------------------------------- 通信
def _get(url, headers=None, data=None, timeout=20):
    h = {"User-Agent": "vpn-frost-se"}
    h.update(headers or {})
    req = urllib.request.Request(url, headers=h, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")


def _basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(("%s:%s" % (user, pw)).encode()).decode()}


def public_ip(v6=False):
    for u in (IP6_CHECK_URLS if v6 else IP_CHECK_URLS):
        try:
            st, body = _get(u, timeout=10)
            ip = body.strip()
            if st == 200 and ((":" in ip) if v6 else ip.count(".") == 3):
                return ip
        except Exception:  # noqa
            continue
    return ""


def duck_domain(cfg):
    """DuckDNS のサブドメイン(myvpn.duckdns.org → myvpn)。"""
    f = (cfg.get("fqdn") or "").lower()
    return f[:-len(".duckdns.org")].split(".")[-1] if f.endswith(".duckdns.org") else ""


def _send(cfg, kind, ip):
    """1 回の通知。戻り値: (成功したか, 結果の短い文字)"""
    d, m = settings(cfg), cfg.get("mydns") or {}
    s = d["service"]
    if s == "mydns":
        code, body = _get(MYDNS_NOTIFY[kind], headers=_basic(m.get("master_id", ""), m.get("password", "")))
        ok = code == 200 and "login failed" not in body.lower()
        return ok, "ok" if ok else "failed"
    if s == "duckdns":
        q = {"domains": duck_domain(cfg), "token": d["duckdns_token"]}
        if kind == "ipv6":
            q["ipv6"] = ip
        else:
            q["ip"] = ""                       # 空なら DuckDNS が送り元の IPv4 を使う
        code, body = _get(DUCKDNS_UPDATE + "?" + urllib.parse.urlencode(q))
        ok = code == 200 and body.strip().startswith("OK")
        return ok, "ok" if ok else (body.strip()[:40] or "failed")
    if s == "dyndns2":
        if kind == "ipv6":
            return True, "skip"                # dyndns2 は IPv4 だけ通知する
        q = urllib.parse.urlencode({"hostname": cfg.get("fqdn", ""), "myip": ip})
        code, body = _get("https://%s/nic/update?%s" % (d["dyndns2_server"].strip().strip("/"), q),
                          headers=_basic(d["dyndns2_user"], d["dyndns2_password"]))
        word = body.strip().split(" ")[0].lower() if body.strip() else ""
        ok = code == 200 and word in ("good", "nochg")
        return ok, "ok" if ok else (body.strip()[:40] or "failed")
    if s == "url":
        url = d["url6"] if kind == "ipv6" else d["url4"]
        if not url:
            return True, "skip"
        url = url.replace("{ip}", ip if kind == "ipv4" else "").replace("{ipv6}", ip if kind == "ipv6" else "")
        code, body = _get(url)
        return code == 200, "ok" if code == 200 else "HTTP %d" % code
    return True, "skip"


def notify(cfg, force=False):
    """必要なときだけ通知する(IP が変わった、前回失敗した、前回から 1 時間たった)。"""
    d = settings(cfg)
    if d["service"] == "none" or not configured(cfg):
        return None
    st = C.load_status().get("ddns") or {}
    ip = public_ip()
    ip6 = public_ip(v6=True) if d.get("ipv6") else ""
    now = time.time()
    due = (force or not st.get("ok") or st.get("service") != d["service"] or ip != st.get("ip")
           or ip6 != st.get("ip6", "") or now - st.get("last", 0) >= NOTIFY_INTERVAL)
    if not due:
        return st
    results, ok = {}, True
    kinds = ["ipv4"] + (["ipv6"] if d.get("ipv6") else [])
    for k in kinds:
        try:
            good, msg = _send(cfg, k, ip6 if k == "ipv6" else ip)
        except Exception as e:  # noqa  401 など
            good, msg = False, "error: %s" % str(e)[:80]
        results[k] = msg
        ok &= good
    st = {"service": d["service"], "ok": ok, "ip": ip, "ip6": ip6, "last": now if ok else st.get("last", 0),
          "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "results": results}
    C.update_status(ddns=st)
    if not ok:
        log.warning("dyndns %s: %s", d["service"], results)
    return st


# ---------------------------------------------------------------- Let's Encrypt の DNS 認証
def acme(cmd):
    """certbot の --manual-auth-hook / --manual-cleanup-hook から呼ばれる。cmd は REGIST か DELETE。"""
    cfg = C.load()
    d, m = settings(cfg), cfg.get("mydns") or {}
    val = os.environ.get("CERTBOT_VALIDATION", "")
    if d["service"] == "duckdns":
        q = {"domains": duck_domain(cfg), "token": d["duckdns_token"]}
        if cmd == "REGIST":
            q["txt"] = val
        else:
            q.update(txt="", clear="true")
        code, body = _get(DUCKDNS_UPDATE + "?" + urllib.parse.urlencode(q), timeout=60)
        if code != 200 or not body.strip().startswith("OK"):
            raise RuntimeError("DuckDNS TXT: %s" % body.strip()[:40])
    elif d["service"] == "mydns":
        fields = {k: os.environ.get(k, "") for k in ("CERTBOT_DOMAIN", "CERTBOT_VALIDATION", "CERTBOT_TOKEN")}
        fields["EDIT_CMD"] = cmd
        headers = _basic(m.get("master_id", ""), m.get("password", ""))
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        code, _body = _get(MYDNS_DIRECTEDIT, headers=headers, data=urllib.parse.urlencode(fields).encode(), timeout=60)
        if code != 200:
            raise RuntimeError("MyDNS DirectEdit: HTTP %d" % code)
    else:
        raise RuntimeError("dns-01 is not available for %s" % d["service"])
    if cmd == "REGIST":
        time.sleep(int(os.environ.get("VFSE_ACME_WAIT", "60")))   # DNS に反映されるまで待つ
