"""MyDNS(mydns.jp)。

- IP 通知:定期的にログインするだけで、登録が維持され、IP も更新される
- Let's Encrypt の DNS 認証:TXT レコードを MyDNS の DirectEdit で登録・削除する
"""
import base64
import datetime
import logging
import os
import time
import urllib.parse
import urllib.request

from . import config as C

log = logging.getLogger("vfse.mydns")

NOTIFY_URLS = {"ipv4": "https://ipv4.mydns.jp/login.html", "ipv6": "https://ipv6.mydns.jp/login.html"}
DIRECTEDIT_URL = "https://www.mydns.jp/directedit.html"
IP_CHECK_URLS = ["https://api.ipify.org", "https://ipv4.icanhazip.com", "https://checkip.amazonaws.com"]
NOTIFY_INTERVAL = 3600       # IP が変わらなくても 1 時間ごとに通知する


def _auth(cfg):
    m = cfg["mydns"]
    tok = base64.b64encode(("%s:%s" % (m["master_id"], m["password"])).encode()).decode()
    return {"Authorization": "Basic " + tok, "User-Agent": "vpn-frost-se"}


def _get(url, headers=None, data=None, timeout=20):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "vpn-frost-se"}, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")


def public_ip():
    for u in IP_CHECK_URLS:
        try:
            st, body = _get(u, timeout=10)
            ip = body.strip()
            if st == 200 and ip.count(".") == 3:
                return ip
        except Exception:
            continue
    return ""


def notify(cfg, force=False):
    """必要なときだけ通知する(IP が変わった、または前回から 1 時間たった)。"""
    m = cfg["mydns"]
    if not m.get("enabled") or not m.get("master_id"):
        return None
    st = C.load_status().get("mydns", {})
    ip = public_ip()
    now = time.time()
    due = force or not st.get("ok") or ip != st.get("ip") or now - st.get("last", 0) >= NOTIFY_INTERVAL
    if not due:
        return st
    results = {}
    kinds = ["ipv4"] + (["ipv6"] if m.get("ipv6") else [])
    ok = True
    for k in kinds:
        try:
            code, body = _get(NOTIFY_URLS[k], headers=_auth(cfg))
            good = code == 200 and "login failed" not in body.lower()
            results[k] = "ok" if good else "failed"
            ok &= good
        except Exception as e:  # 401 など
            results[k] = "error: %s" % e
            ok = False
    st = {"ok": ok, "ip": ip, "last": now if ok else st.get("last", 0),
          "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
          "results": results}
    C.update_status(mydns=st)
    return st


def acme(cmd):
    """certbot の --manual-auth-hook / --manual-cleanup-hook から呼ばれる。cmd は REGIST か DELETE。"""
    cfg = C.load()
    fields = {k: os.environ.get(k, "") for k in ("CERTBOT_DOMAIN", "CERTBOT_VALIDATION", "CERTBOT_TOKEN")}
    fields["EDIT_CMD"] = cmd
    data = urllib.parse.urlencode(fields).encode()
    headers = _auth(cfg)
    headers["Content-Type"] = "application/x-www-form-urlencoded"
    code, body = _get(DIRECTEDIT_URL, headers=headers, data=data, timeout=60)
    if code != 200:
        raise RuntimeError("MyDNS DirectEdit: HTTP %d" % code)
    if cmd == "REGIST":
        time.sleep(int(os.environ.get("VFSE_ACME_WAIT", "60")))   # DNS に反映されるまで待つ
