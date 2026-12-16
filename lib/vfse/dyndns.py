"""ダイナミック DNS(サーバーのアドレスに使う名前に、いまのグローバル IP アドレスを知らせる)。

選べるサービス(cfg["ddns"]["service"]):
- mydns   … MyDNS.jp(おすすめ)。IP の通知と、Let's Encrypt の DNS 認証(DirectEdit)
- duckdns … DuckDNS。IP の通知と、Let's Encrypt の DNS 認証(TXT)
- dyndns2 … No-IP・Dynu など、dyndns2 方式に対応したサービス。IP の通知だけ
- cloudflare … Cloudflare で管理している自分のドメイン(API トークン)。IP の通知と、Let's Encrypt の DNS 認証(TXT)
- url     … サービスが案内する「更新用の URL」を開く。IP の通知だけ
- none    … 使わない(固定のグローバル IP アドレス・ほかの機械が通知している など)

Let's Encrypt の DNS 認証は mydns・duckdns・cloudflare。ほかは HTTP 認証(80 番を転送)か自前CA。
MyDNS の ID・パスワードは、前からの cfg["mydns"] にそのまま置く(Multi Frost Server も enabled を見ている)。
"""
import base64
import datetime
import json
import logging
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from . import config as C

log = logging.getLogger("vfse.dyndns")

SERVICES = ("mydns", "duckdns", "cloudflare", "dyndns2", "url", "none")
DNS01 = ("mydns", "duckdns", "cloudflare")     # Let's Encrypt の DNS 認証に使えるサービス
LABELS = {"mydns": "MyDNS", "duckdns": "DuckDNS", "cloudflare": "Cloudflare", "dyndns2": "dyndns2", "url": "URL", "none": "-"}
LABELS_LONG = {"mydns": "MyDNS.jp(おすすめ)/ MyDNS.jp (recommended)",
               "duckdns": "DuckDNS",
               "cloudflare": "Cloudflare(自分のドメイン・API トークン)/ Cloudflare (own domain, API token)",
               "dyndns2": "No-IP・Dynu など(dyndns2 方式)/ No-IP, Dynu, etc. (dyndns2)",
               "url": "更新用の URL を開く / Open an update URL",
               "none": "使わない / None"}               # Let's Encrypt の DNS 認証に使えるサービス
NOTIFY_INTERVAL = 3600                     # IP が変わらなくても 1 時間ごとに通知する
IP_CHECK_URLS = ["https://api.ipify.org", "https://ipv4.icanhazip.com", "https://checkip.amazonaws.com"]
IP6_CHECK_URLS = ["https://api6.ipify.org", "https://ipv6.icanhazip.com"]

MYDNS_NOTIFY = {"ipv4": "https://ipv4.mydns.jp/login.html", "ipv6": "https://ipv6.mydns.jp/login.html"}
MYDNS_DIRECTEDIT = "https://www.mydns.jp/directedit.html"
DUCKDNS_UPDATE = "https://www.duckdns.org/update"
CF_API = "https://api.cloudflare.com/client/v4"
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
    d.setdefault("cloudflare_token", "")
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
    if s == "cloudflare":
        return bool(d["cloudflare_token"] and "." in (cfg.get("fqdn") or "") and not _is_ip(cfg.get("fqdn")))
    if s == "dyndns2":
        return bool(d["dyndns2_server"] and d["dyndns2_user"] and d["dyndns2_password"])
    if s == "url":
        return bool(d["url4"] or d["url6"])
    return False


def _is_ip(s):
    import ipaddress
    try:
        ipaddress.ip_address(s or "")
        return True
    except ValueError:
        return False


def public_view(cfg):
    """画面・他のキット向け(パスワード・トークンは出さない)。"""
    d, m = settings(cfg), cfg.get("mydns") or {}
    return {"service": d["service"], "name": cfg.get("fqdn", ""), "ipv6": bool(d.get("ipv6")),
            "dns01": d["service"] in DNS01, "configured": configured(cfg),
            "mydns_id": m.get("master_id", ""), "mydns_has_password": bool(m.get("password")),
            "duckdns_has_token": bool(d["duckdns_token"]),
            "cloudflare_has_token": bool(d["cloudflare_token"]),
            "dyndns2_server": d["dyndns2_server"], "dyndns2_user": d["dyndns2_user"],
            "dyndns2_has_password": bool(d["dyndns2_password"]),
            "url4_set": bool(d["url4"]), "url6_set": bool(d["url6"]),
            "status": C.load_status().get("ddns")}


# ---------------------------------------------------------------- 通信
def _get(url, headers=None, data=None, timeout=20, method=None):
    h = {"User-Agent": "vpn-frost-se"}
    h.update(headers or {})
    req = urllib.request.Request(url, headers=h, data=data, method=method)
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


# ---------------------------------------------------------------- Cloudflare
def _cf(token, method, path, body=None):
    """Cloudflare の API を呼ぶ。失敗したら RuntimeError(Cloudflare の理由つき)。"""
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
    try:
        _code, text = _get(CF_API + path, headers=headers, data=data, method=method, timeout=30)
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
    try:
        j = json.loads(text)
    except ValueError:
        raise RuntimeError("Cloudflare: %s" % text[:60])
    if not j.get("success"):
        errs = j.get("errors") or [{}]
        raise RuntimeError("Cloudflare: %s" % (errs[0].get("message") or "error")[:80])
    return j.get("result")


def cf_zone(token, name):
    """名前(vpn.example.co.jp)が入っているゾーンの ID。後ろから順に探す。"""
    parts = (name or "").strip(".").lower().split(".")
    for i in range(len(parts) - 1):
        zone = ".".join(parts[i:])
        res = _cf(token, "GET", "/zones?" + urllib.parse.urlencode({"name": zone}))
        if res:
            return res[0]["id"]
    raise RuntimeError("Cloudflare: zone not found for %s" % name)


def cf_set(token, name, rtype, content, ttl=1):
    """name の rtype(A・AAAA)のレコードを content にする(なければ作る)。プロキシは必ずオフ。
    戻り値: "ok"(プロキシをオフにしたときは "ok proxy-off")"""
    zid = cf_zone(token, name)
    recs = _cf(token, "GET", "/zones/%s/dns_records?%s" % (zid, urllib.parse.urlencode({"type": rtype, "name": name})))
    body = {"type": rtype, "name": name, "content": content, "ttl": ttl, "proxied": False}
    if not recs:
        _cf(token, "POST", "/zones/%s/dns_records" % zid, body)
        return "ok"
    r = recs[0]
    if r.get("content") == content and not r.get("proxied"):
        return "ok"
    _cf(token, "PATCH", "/zones/%s/dns_records/%s" % (zid, r["id"]), body)
    return "ok proxy-off" if r.get("proxied") else "ok"


def cf_txt(token, name, value, add=True):
    """Let's Encrypt の確認用の TXT を足す・消す。"""
    zid = cf_zone(token, name)
    if add:
        _cf(token, "POST", "/zones/%s/dns_records" % zid, {"type": "TXT", "name": name, "content": value, "ttl": 60})
        return
    recs = _cf(token, "GET", "/zones/%s/dns_records?%s" % (zid, urllib.parse.urlencode({"type": "TXT", "name": name})))
    for r in recs or []:
        if not value or r.get("content", "").strip('"') == value:
            _cf(token, "DELETE", "/zones/%s/dns_records/%s" % (zid, r["id"]))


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
    if s == "cloudflare":
        if not ip:
            return False, "no ip"
        return True, cf_set(d["cloudflare_token"], cfg.get("fqdn", ""), "AAAA" if kind == "ipv6" else "A", ip)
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
    elif d["service"] == "cloudflare":
        name = "_acme-challenge." + (os.environ.get("CERTBOT_DOMAIN") or cfg.get("fqdn", ""))
        cf_txt(d["cloudflare_token"], name, val, add=(cmd == "REGIST"))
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
