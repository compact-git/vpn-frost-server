"""Web UI(管理画面)のサーバー。Python の標準ライブラリだけで動く。

- HTTPS(VPN と同じ証明書)
- ログインは Web 管理画面のパスワード(SoftEther VPN のサーバー管理パスワードと同じもの)
- 既定では LAN と VPN の中からだけ開ける
"""
import base64
import hashlib
import hmac
import ipaddress
import json
import logging
import mimetypes
import os
import re
import secrets
import socket
import ssl
import subprocess
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import __version__
from . import certs
from . import ddns
from . import envread
from . import upnp
from . import config as C
from . import dhcpdns
from . import dyndns
from . import net
from . import netui
from . import mfs
from . import users
from . import term
from . import profiles
from . import softether as S
from . import strongswan as W
from . import sync
from . import vpnmode
from . import watchdog

log = logging.getLogger("vfse.web")

WEB_DIR = os.environ.get("VFSE_WEB_DIR", os.path.join(C.APP_DIR, "web"))
SESSION_TTL = 12 * 3600
REPO = "compact-git/vpn-frost-server"

_sessions = {}            # token -> {"exp": 期限}
_fails = {}               # ip -> [回数, 最後の時刻]
_lock = threading.Lock()
_update_cache = {"time": 0, "latest": None}


def _allowed(ip, cfg):
    if cfg.get("web_allow") == "any":
        return True
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    if getattr(a, "ipv4_mapped", None):
        a = a.ipv4_mapped
    nets = [cfg["pool"]] + ([cfg["tap_subnet"]] if cfg.get("tap") else [])
    if any(a in ipaddress.ip_network(n) for n in nets):
        return True
    return a.is_private or a.is_loopback or a.is_link_local


def _latest_version(force=False):
    """GitHub にある最新の版(main の VERSION)を確認する。ふだんは 6 時間に 1 回だけ。"""
    now = time.time()
    if not force and now - _update_cache["time"] < 6 * 3600:
        return _update_cache["latest"]
    _update_cache["time"] = now
    try:
        req = urllib.request.Request("https://raw.githubusercontent.com/%s/main/VERSION?t=%d" % (REPO, now),
                                     headers={"User-Agent": "vpn-frost-se", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=8) as r:
            v = r.read().decode("utf-8", "replace").strip()
        if re.fullmatch(r"\d+(\.\d+){1,3}", v):
            _update_cache["latest"] = v
    except Exception:
        pass
    return _update_cache["latest"]


# ---------- 証明書の切り替え・作り直し(Web UI の外で動かす)----------
def _client_via(ip, cfg):
    """この画面を開いている端末が、VPN のどの方式でつないでいるか("ikev2" / "softether" / "")。"""
    try:
        a = ipaddress.ip_address(ip.replace("::ffff:", ""))
        if cfg.get("pool_start") and cfg.get("pool_end"):
            if ipaddress.ip_address(cfg["pool_start"]) <= a <= ipaddress.ip_address(cfg["pool_end"]):
                return "ikev2"
        elif cfg.get("pool") and a in ipaddress.ip_network(cfg["pool"], strict=False):
            return "ikev2"
        if cfg.get("tap") and cfg.get("tap_subnet") and a in ipaddress.ip_network(cfg["tap_subnet"], strict=False):
            return "softether"
    except ValueError:
        pass
    return ""


def _mask_url(u):
    """更新用 URL は、トークンが入っていることが多いので、? から後ろを伏せて画面に出す。"""
    if not u:
        return ""
    return u.split("?")[0] + ("?●●●●" if "?" in u else "")


def _save_dyndns(cfg, b):
    d = dyndns.settings(cfg)
    svc = b.get("service", d["service"])
    if svc not in dyndns.SERVICES:
        raise ApiError(400, "bad_service")
    if svc == "duckdns" and not (cfg.get("fqdn") or "").endswith(".duckdns.org"):
        raise ApiError(400, "duck_name")
    before = dyndns.le_challenge(cfg)
    if svc in dyndns.DNS01 and d["service"] not in dyndns.DNS01:
        cfg["le_challenge"] = "dns"         # DNS 認証が使えるサービスに戻したら、80 番ポートを使わない方に戻す
    d["service"] = svc
    d["ipv6"] = bool(b.get("ipv6"))
    m = cfg["mydns"]
    if b.get("mydns_id") is not None:
        m["master_id"] = str(b["mydns_id"]).strip()
    if b.get("mydns_password"):
        m["password"] = str(b["mydns_password"])
    if b.get("duckdns_token"):
        d["duckdns_token"] = str(b["duckdns_token"]).strip()
    if b.get("cloudflare_token"):
        d["cloudflare_token"] = str(b["cloudflare_token"]).strip()
    if svc == "cloudflare" and certs.is_ip(cfg.get("fqdn", "")):
        raise ApiError(400, "cf_name")
    if b.get("dyndns2_server"):
        srv = str(b["dyndns2_server"]).strip()
        d["dyndns2_server"] = dyndns.DYNDNS2_PRESETS.get(srv, srv)
    if b.get("dyndns2_user") is not None:
        d["dyndns2_user"] = str(b["dyndns2_user"]).strip()
    if b.get("dyndns2_password"):
        d["dyndns2_password"] = str(b["dyndns2_password"])
    for k in ("url4", "url6"):
        v = str(b.get(k) or "").strip()
        if v:
            if not v.startswith(("https://", "http://")):
                raise ApiError(400, "bad_url")
            d[k] = v
    dyndns.apply_settings(cfg, d)
    if cfg.get("cert_mode") == "letsencrypt" and dyndns.le_challenge(cfg) != before:
        try:
            certs.le_renewal_sync(cfg)
        except Exception as e:  # noqa
            log.warning("le renewal sync: %s", e)


def _start_cert_job(args):
    if certs.job_running():
        raise ApiError(409, "cert_running")
    try:
        os.unlink(certs.JOB_FILE)
    except FileNotFoundError:
        pass
    certs.job_write(action=args[0], mode=args[1] if len(args) > 1 else C.load()["cert_mode"],
                    state="running", error="", step="start", started=int(time.time()))
    _save_sessions_for_restart()
    subprocess.run(["systemctl", "reset-failed", certs.JOB_UNIT + ".service"], capture_output=True)
    r = subprocess.run(["systemd-run", "--unit=" + certs.JOB_UNIT, "--collect", "--setenv=HOME=/root",
                        certs.VFSE_BIN, "cert", *args, "--job"], capture_output=True, text=True)
    if r.returncode != 0:
        certs.job_write(state="failed", error=(r.stderr.strip() or "systemd-run")[-300:])
        raise ApiError(500, "cert_failed: " + (r.stderr.strip() or "systemd-run"))
    return {"ok": True, "started": True}


# ---------- Web UI からの更新 ----------
UPDATE_UNIT = "vfse-update"
LOG_DIR = "/var/log/vpn-frost-se"
UPDATE_LOG = os.path.join(LOG_DIR, "update.log")
UPDATE_RESULT = os.path.join(C.STATE_DIR, "update.result")
SESSION_HANDOFF = "/run/vpn-frost-se/sessions.json"


def _update_running():
    r = subprocess.run(["systemctl", "is-active", UPDATE_UNIT + ".service"], capture_output=True, text=True)
    return r.stdout.strip() in ("active", "activating")


def _save_sessions_for_restart():
    """更新で Web UI が入れ直されてもログインが切れないよう、ログイン状態を一時的に渡す(メモリ上の /run だけ)。"""
    os.makedirs(os.path.dirname(SESSION_HANDOFF), mode=0o700, exist_ok=True)
    with _lock:
        data = {k: {"exp": v["exp"]} for k, v in _sessions.items() if v.get("exp", 0) > time.time()}
    C.write_private(SESSION_HANDOFF, json.dumps(data))


def _load_sessions_after_restart():
    try:
        with open(SESSION_HANDOFF, encoding="utf-8") as f:
            data = json.load(f)
        os.unlink(SESSION_HANDOFF)
    except (OSError, ValueError):
        return
    now = time.time()
    for k, v in data.items():
        if isinstance(v, dict) and v.get("exp", 0) > now:
            # ターミナルの解錠は引き継がない
            _sessions[k] = {"exp": v["exp"], "term": False}


def _update_log_tail(n=60):
    try:
        with open(UPDATE_LOG, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return ""
    return "\n".join(re.sub(r"\x1b\[[0-9;]*m", "", x) for x in lines[-n:])


def _update_result():
    try:
        with open(UPDATE_RESULT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


# ---------- ブラウザでの初期設定(設定コードで入る) ----------
SETUP_FILE = os.path.join(C.STATE_DIR, "setup.json")
SETUP_ANSWERS = os.path.join(C.STATE_DIR, "setup-answers.json")
SETUP_RESULT = os.path.join(C.STATE_DIR, "setup.result")
SETUP_LOG = "/var/log/vpn-frost-se/setup.log"
_setup_sessions = {}      # token -> 期限


def setup_info():
    try:
        with open(SETUP_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def setup_pending():
    return os.path.exists(SETUP_FILE)


class ApiError(Exception):
    def __init__(self, code, key, status=400):
        super().__init__(key)
        self.code, self.key, self.status = code, key, status


class Handler(BaseHTTPRequestHandler):
    server_version = "vpn-frost-se"
    sys_version = ""

    def log_message(self, fmt, *args):
        log.info("%s %s", self.client_address[0], fmt % args)

    # ---- 共通 ----
    def _cfg(self):
        return C.load()

    def _send(self, status, body, ctype="application/json; charset=utf-8", headers=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        # ターミナル(xterm.js)は画面の中で style を作るので、style だけはインラインを許す(スクリプトは自分のものだけ)
        host = re.sub(r"[^A-Za-z0-9.:\[\]-]", "", self.headers.get("Host") or "")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                         "script-src 'self'; connect-src 'self' wss://%s" % host)
        self.send_header("Strict-Transport-Security", "max-age=31536000")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _token(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "vfse":
                return v
        return ""

    def _authed(self):
        t = self._token()
        with _lock:
            st = _sessions.get(t)
            if st and st["exp"] > time.time():
                st["exp"] = time.time() + SESSION_TTL
                return True
            _sessions.pop(t, None)
        return False

    def _sess(self):
        with _lock:
            return _sessions.get(self._token()) or {}

    def _json(self, limit=64 * 1024):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit:
            raise ApiError(413, "too_large", 413)
        raw = self.rfile.read(n) if n else b"{}"
        try:
            return json.loads(raw.decode("utf-8") or "{}")
        except ValueError:
            raise ApiError(400, "bad_json")

    def _guard(self, method):
        cfg = self._cfg()
        if not _allowed(self.client_address[0], cfg):
            self._send(403, {"error": "forbidden_network"})
            return None
        return cfg

    # ---- ルーティング ----
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        cfg = self._guard("GET")
        if cfg is None:
            return
        u = urllib.parse.urlparse(self.path)
        path = u.path
        if path == "/api/term/ws":
            return self._term_ws(cfg, urllib.parse.parse_qs(u.query))
        if not path.startswith("/api/"):
            return self._static(path)
        self._api("GET", path, cfg)

    def do_POST(self):
        cfg = self._guard("POST")
        if cfg is None:
            return
        # 別サイトからの送信を防ぐ(SameSite=Strict の Cookie に加えて独自ヘッダーを必須にする)
        if self.headers.get("X-VFSE") != "1":
            return self._send(403, {"error": "csrf"})
        path = urllib.parse.urlparse(self.path).path
        self._api("POST", path, cfg)

    def _static(self, path):
        if path in ("", "/"):
            path = "/index.html"
        full = os.path.realpath(os.path.join(WEB_DIR, path.lstrip("/")))
        if not full.startswith(os.path.realpath(WEB_DIR) + os.sep) or not os.path.isfile(full):
            return self._send(404, "not found", "text/plain; charset=utf-8")
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "image/svg+xml"):
            ctype += "; charset=utf-8"
        with open(full, "rb") as f:
            self._send(200, f.read(), ctype)

    def _api(self, method, path, cfg):
        try:
            if path == "/api/login" and method == "POST":
                return self._login(cfg)
            if path == "/api/session" and method == "GET":
                return self._send(200, {"authed": self._authed(), "version": __version__,
                                        "net_pending_left": netui.pending_left(),
                                        "setup": setup_pending(), "setup_mode": setup_info().get("mode", "")})
            if path.startswith("/api/setup/"):
                return self._setup_api(method, path.split("/")[3] if len(path.split("/")) > 3 else "")
            if not self._authed():
                return self._send(401, {"error": "login"})
            parts = [urllib.parse.unquote(p) for p in path.split("/")[2:]]
            fn = getattr(self, "api_%s_%s" % (method.lower(), parts[0].replace("-", "_")), None)
            if fn is None:
                return self._send(404, {"error": "not_found"})
            out = fn(cfg, parts[1:])
            if out is not None:
                self._send(200, out)
        except ApiError as e:
            self._send(e.status, {"error": e.key})
        except S.SoftEtherError as e:
            self._send(502, {"error": "softether", "detail": str(e)})
        except Exception as e:  # noqa
            log.exception("api")
            self._send(500, {"error": "internal", "detail": str(e)})

    # ---- ブラウザでの初期設定 ----
    def _setup_token(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "vfse_setup":
                return v
        return ""

    def _setup_authed(self):
        t = self._setup_token()
        with _lock:
            return bool(t) and _setup_sessions.get(t, 0) > time.time()

    def _setup_api(self, method, action):
        if method == "POST" and self.headers.get("X-VFSE") != "1":
            return self._send(403, {"error": "csrf"})
        # 進み具合: 設定のあいだ(Web 画面が入れ直されてログインが切れても)見られるように、ログインなしで返す
        if action == "status" and method == "GET":
            res = None
            try:
                with open(SETUP_RESULT, encoding="utf-8") as f:
                    res = json.load(f)
            except (OSError, ValueError):
                pass
            if not setup_pending() and not (res and time.time() - res.get("time", 0) < 3600):
                return self._send(404, {"error": "not_found"})
            running = subprocess.run(["systemctl", "is-active", "--quiet", "vfse-setup.service"]).returncode == 0
            log_txt = ""
            try:
                with open(SETUP_LOG, encoding="utf-8", errors="replace") as f:
                    log_txt = "\n".join(re.sub(r"\x1b\[[0-9;]*m", "", x) for x in f.read().splitlines()[-60:])
            except OSError:
                pass
            return self._send(200, {"running": running, "result": res, "log": log_txt})
        info = setup_info()
        if not info:
            return self._send(404, {"error": "no_setup"})
        if action == "code" and method == "POST":
            ip = self.client_address[0]
            with _lock:
                n, last = _fails.get(ip, (0, 0))
                if n >= 5 and time.time() - last < 60 * min(2 ** (n - 5), 30):
                    return self._send(429, {"error": "too_many"})
            code = re.sub(r"[^0-9]", "", str(self._json().get("code", "")))
            want = info.get("code_sha256", "")
            got = hashlib.sha256(("%s-%s" % (code[:4], code[4:8])).encode()).hexdigest()
            if len(code) != 8 or not hmac.compare_digest(got, want):
                with _lock:
                    _fails[ip] = (_fails.get(ip, (0, 0))[0] + 1, time.time())
                time.sleep(1)
                return self._send(403, {"error": "wrong_code"})
            tok = secrets.token_urlsafe(32)
            with _lock:
                _fails.pop(ip, None)
                _setup_sessions[tok] = time.time() + 7200
            return self._send(200, {"ok": True}, headers={
                "Set-Cookie": "vfse_setup=%s; Path=/; HttpOnly; Secure; SameSite=Strict" % tok})
        if not self._setup_authed():
            return self._send(401, {"error": "setup_code"})
        mode = info.get("mode", "new")

        def rpc_port():
            c = C.load()
            if info.get("softether_dir"):
                c["softether_dir"] = info["softether_dir"]
            from .cli import find_rpc_port
            return find_rpc_port(c) or c.get("rpc_port") or 5555

        def has_password():
            # 取り外し(設定も消す)のあとに入れ直したときなど、SoftEther VPN にすでに管理パスワードがある
            if mode != "new":
                return True
            try:
                S.SoftEther("", rpc_port(), timeout=5).test()
                return False
            except S.SoftEtherError:
                return True

        if action == "info" and method == "GET":
            cfg = C.load()
            lan, me = net.lan_network()
            return self._send(200, {"mode": mode, "has_password": has_password(), "mfs": mfs.present(), "suggest": net.suggest(cfg), "dhcp_dns": dhcpdns.lookup(use_cache=False),
                                    "lan": {"network": lan, "me": me}, "lan_suggest": list(net.suggest_lan_range(lan, me)),
                                    "hostname": socket.gethostname()})
        if action == "probe" and method == "POST":
            # 既存の SoftEther の管理パスワードを確かめ、いまの様子を読む
            pw = str(self._json().get("admin_password", ""))
            cfg = C.load()
            if info.get("softether_dir"):
                cfg["softether_dir"] = info["softether_dir"]
            from .cli import find_rpc_port
            port = find_rpc_port(cfg) or cfg.get("rpc_port") or 5555
            se = S.SoftEther(pw, port)
            try:
                se.test()
            except S.SoftEtherError as e:
                time.sleep(1)
                return self._send(403, {"error": "wrong_password" if "auth" in str(e) else "softether", "detail": str(e)})
            report = envread.read(se)
            hubs = [h["name"] for h in report.get("hubs", [])]
            return self._send(200, {"hubs": hubs, "report": report,
                                    "explain": {h: envread.explain(report, h) for h in hubs},
                                    "bridged": {h: envread.lan_bridged(report, h) for h in hubs}})
        if action == "run" and method == "POST":
            a = self._json().get("answers") or {}
            keys = ("admin_password", "hub", "tap_subnet", "pool", "ike_lan", "pool_start", "pool_end", "fqdn", "mydns",
                    "mydns_id", "mydns_password", "cert", "le_mydns", "le_email", "dns", "first_user", "first_password",
                    "ddns_service", "duckdns_token", "cloudflare_token", "dyndns2_server", "dyndns2_user", "dyndns2_password",
                    "ddns_url", "ddns_url6", "ddns_ipv6", "le_dns")
            ans = {k: a[k] for k in keys if k in a and a[k] not in (None, "")}
            if ans.get("ddns_service") == "duckdns" and not str(ans.get("fqdn", "")).lower().endswith(".duckdns.org"):
                return self._send(400, {"error": "duck_name"})
            if ans.get("ddns_service") == "cloudflare" and certs.is_ip(str(ans.get("fqdn", ""))):
                return self._send(400, {"error": "cf_name"})
            keep_pw = has_password()
            if len(str(ans.get("admin_password", ""))) < (1 if keep_pw else 8):
                return self._send(400, {"error": "short_password"})
            if keep_pw and mode == "new":
                try:
                    S.SoftEther(str(ans["admin_password"]), rpc_port()).test()
                except S.SoftEtherError as e:
                    time.sleep(1)
                    return self._send(403, {"error": "wrong_password" if "auth" in str(e) else "softether"})
            if not ans.get("fqdn"):
                return self._send(400, {"error": "bad_name"})
            ans["cert_fallback"] = True
            C.write_private(SETUP_ANSWERS, json.dumps(ans, ensure_ascii=False))
            try:
                os.unlink(SETUP_RESULT)
            except FileNotFoundError:
                pass
            os.makedirs(os.path.dirname(SETUP_LOG), exist_ok=True)
            runner = os.path.join(C.STATE_DIR, "setup-run.sh")
            C.write_private(runner, "\n".join([
                "#!/bin/bash",
                # 記録はすぐ書き出す(画面に進み具合を出すため)。Web 画面の証明書の入れ替えは、結果を書いたあとにする
                "export PYTHONUNBUFFERED=1 VFSE_NO_WEB_RESTART=1",
                "/usr/local/sbin/vfse setup --mode %s --softether-dir '%s' --service '%s' --answers '%s' > '%s' 2>&1" % (
                    mode, info.get("softether_dir", ""), info.get("service", ""), SETUP_ANSWERS, SETUP_LOG),
                "rc=$?",
                "shred -u '%s' 2>/dev/null || rm -f '%s'" % (SETUP_ANSWERS, SETUP_ANSWERS),
                "[ $rc -eq 0 ] && rm -f '%s'" % SETUP_FILE,
                "printf '{\"exit\": %%d, \"time\": %%d, \"reload\": true}' \"$rc\" \"$(date +%%s)\" > '%s'" % SETUP_RESULT,
                "sleep 8",
                "systemctl restart vfse-web.service",
                ""]))
            subprocess.run(["systemctl", "reset-failed", "vfse-setup.service"], capture_output=True)
            r = subprocess.run(["systemd-run", "--unit=vfse-setup", "--collect", "--setenv=HOME=/root",
                                "/bin/bash", runner], capture_output=True, text=True)
            if r.returncode != 0:
                return self._send(500, {"error": "setup_failed", "detail": r.stderr.strip()})
            return self._send(200, {"ok": True})
        return self._send(404, {"error": "not_found"})

    # ---- ログイン ----
    def _login(self, cfg):
        ip = self.client_address[0]
        with _lock:
            n, last = _fails.get(ip, (0, 0))
            if n >= 5 and time.time() - last < 60 * min(2 ** (n - 5), 30):
                return self._send(429, {"error": "too_many"})
        body = self._json()
        pw = str(body.get("password", ""))
        ok = bool(cfg.get("admin_password")) and hmac.compare_digest(pw.encode(), cfg["admin_password"].encode())
        if ok:
            # SoftEther 側で管理パスワードが変えられていたら、そちらを正とする
            try:
                S.SoftEther(pw, cfg["rpc_port"]).test()
            except S.SoftEtherError:
                ok = False
        elif pw:
            try:
                S.SoftEther(pw, cfg["rpc_port"]).test()
                cfg["admin_password"] = pw     # Server Manager で管理パスワードが変更されていた
                C.save(cfg)
                ok = True
            except S.SoftEtherError:
                ok = False
        if not ok:
            with _lock:
                n, _ = _fails.get(ip, (0, 0))
                _fails[ip] = (n + 1, time.time())
            time.sleep(1)
            return self._send(401, {"error": "wrong_password"})
        with _lock:
            _fails.pop(ip, None)
            tok = secrets.token_urlsafe(32)
            _sessions[tok] = {"exp": time.time() + SESSION_TTL, "term": False}
        self._send(200, {"ok": True}, headers={
            "Set-Cookie": "vfse=%s; Path=/; HttpOnly; Secure; SameSite=Strict" % tok})

    def api_post_logout(self, cfg, parts):
        term.close_for(self._token())
        with _lock:
            _sessions.pop(self._token(), None)
        self._send(200, {"ok": True}, headers={"Set-Cookie": "vfse=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict"})

    # ---- 状態 ----
    def api_get_state(self, cfg, parts):
        st = C.load_status()
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        services = {u: watchdog.active(u) for u in watchdog.services(cfg)}
        try:
            info = se.server_info()
            hub_users = se.hub_users()
            hubs = list(hub_users)
            listeners = se.listeners()
            se_sessions = len(se.sessions(cfg["hub"]))
            se_ok = True
        except S.SoftEtherError:
            info, hubs, hub_users, listeners, se_sessions, se_ok = {}, [], {}, [], 0, False
        uplink, _gw, lan_ip = dhcpdns.default_route()
        latest = _latest_version()
        return {
            "version": __version__,
            "latest": latest,
            "mode": cfg["mode"],
            "hub": cfg["hub"],
            "fqdn": cfg["fqdn"],
            "pool": cfg["pool"],
            "tap_subnet": cfg["tap_subnet"] if cfg.get("tap") else "",
            "dns": cfg.get("dns", []),
            "dhcp_dns": dhcpdns.lookup(),
            "services": services,
            "softether": {"ok": se_ok, "version": info.get("ServerVerInt_u32"),
                          "build": info.get("ServerBuildInt_u32"), "sessions": se_sessions},
            "softether_cert": certs.softether_uses(cfg),
            "dhcp": {"available": cfg["mode"] == "new" and bool(cfg.get("tap")), "enabled": net.dhcp_on(cfg),
                     "subnet": cfg.get("tap_subnet", ""), "range": list(net.dhcp_range(cfg)) if cfg.get("tap_subnet") else [],
                     "lease_hours": int(cfg.get("dhcp_lease_hours") or 12)},
            "used_networks": net.used_networks(cfg),
            "pool_range": [cfg.get("pool_start", ""), cfg.get("pool_end", "")],
            "ike_lan": net.ike_lan(cfg),
            "upnp": st.get("upnp"), "linecheck": st.get("linecheck"),
            "ipv6_in": bool(cfg.get("ipv6_in")), "server_v6": upnp.server_ipv6(),
            "lan": dict(zip(("network", "me"), net.lan_network())),
            "lan_suggest": list(net.suggest_lan_range(*net.lan_network())),
            "vpn": vpnmode.status(cfg),
            "hubs": hubs,
            "hub_users": hub_users,
            "client_via": _client_via(self.client_address[0], cfg),
            "mss": net.mss_value(cfg),
            "ddns": ddns.status(cfg) if se_ok else {},
            "alt_names": cfg.get("alt_names") or [],
            "cert": certs.info(cfg),
            "cert_job": certs.job_status(),
            "dyndns": dict(dyndns.public_view(cfg), url4_mask=_mask_url(dyndns.settings(cfg)["url4"]),
                           url6_mask=_mask_url(dyndns.settings(cfg)["url6"])),
            "sync": st.get("sync"),
            "watchdog": st.get("watchdog"),
            "events": st.get("events", [])[:20],
            "ikev2": W.list_sas(),
            "wifi": watchdog.wifi_status(),
            "web_allow": cfg.get("web_allow", "private"),
            "term_enabled": bool(cfg.get("term_enabled")),
            "term_user": cfg.get("term_user") or term.default_user(),
            "uplink": uplink,
            "lan_ip": lan_ip,
            "listeners": listeners,
            "net_pending": netui.pending(),
            "le_challenge": dyndns.le_challenge(cfg),
            "mfs_present": mfs.present(),
            "le_email": cfg.get("le_email", ""),
        }

    # ---- ユーザー ----
    def api_get_users(self, cfg, parts):
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        ok, skipped = sync.eligible_users(se, cfg["hub"])
        ok_names = {n.lower() for n, _ in ok}
        why = {n.lower(): r for n, r in skipped}
        out = []
        for u in se.users(cfg["hub"]):
            n = u["Name_str"]
            exp = S.parse_dt(u.get("Expires_dt"))
            out.append({"name": n, "realname": u.get("Realname_utf", ""), "note": u.get("Note_utf", ""),
                        "group": u.get("GroupName_str", ""), "logins": u.get("NumLogin_u32", 0),
                        "last_login": (S.parse_dt(u.get("LastLoginTime_dt")) or "") and u.get("LastLoginTime_dt"),
                        "expires": exp.isoformat() if exp else "",
                        "expires_day": users.show_expires(u.get("Expires_dt") or ""),
                        "deny": bool(u.get("DenyAccess_bool")),
                        "ikev2": n.lower() in ok_names, "reason": why.get(n.lower(), "")})
        return {"hub": cfg["hub"], "users": out}

    def api_post_users(self, cfg, parts):
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        body = self._json()
        if not parts:     # 追加
            name = str(body.get("name", "")).strip()
            pw = str(body.get("password", ""))
            if not W.USERNAME_RE.match(name):
                raise ApiError(400, "bad_name")
            if len(pw) < 8:
                raise ApiError(400, "short_password")
            exp, err = users.parse_expires(str(body.get("expires", "")))
            if err:
                raise ApiError(400, err)
            se.create_user(cfg["hub"], name, pw, str(body.get("realname", "")).strip(), str(body.get("note", "")).strip(),
                           expires=exp)
        else:
            name, action = parts[0], (parts[1] if len(parts) > 1 else "")
            if action == "password":
                pw = str(body.get("password", ""))
                if len(pw) < 8:
                    raise ApiError(400, "short_password")
                se.set_user(cfg["hub"], name, password=pw)
            elif action == "update":
                exp = None
                if "expires" in body:
                    exp, err = users.parse_expires(str(body.get("expires", "")))
                    if err:
                        raise ApiError(400, err)
                se.set_user(cfg["hub"], name, realname=str(body.get("realname", "")).strip(),
                            note=str(body.get("note", "")).strip(), expires=exp)
            elif action == "delete":
                se.delete_user(cfg["hub"], name)
            else:
                raise ApiError(404, "not_found", 404)
        sync.run(cfg)
        return {"ok": True}

    def api_post_userbulk(self, cfg, parts):
        """まとめて登録(import)と、選んだユーザーの削除(delete)。IKEv2 への反映は最後に 1 回だけ。"""
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        action = parts[0] if parts else ""
        body = self._json(limit=4 * 1024 * 1024 if action == "import" else 64 * 1024)
        if action == "import":
            # CSV ファイル(base64。文字コードはここで見分ける)か、貼り付けた表の文字。サーバーには保存しない
            if body.get("file"):
                try:
                    raw = base64.b64decode(str(body["file"]), validate=False)
                except (ValueError, TypeError):
                    raise ApiError(400, "bad_request")
                if len(raw) > 2 * 1024 * 1024:
                    raise ApiError(400, "bad_request")
                text = users.decode(raw)
            else:
                text = str(body.get("text", ""))[:2 * 1024 * 1024]
            rows = users.parse_csv(text)
            res = users.import_rows(se, cfg["hub"], rows)
            if res["added"]:
                sync.run(cfg)
            log.info("bulk import: %d added, %d skipped", len(res["added"]), len(res["skipped"]))
            return res
        if action == "delete":
            names = [str(n) for n in body.get("names", []) if isinstance(n, str)]
            done, failed = [], []
            for n in names[:1000]:
                try:
                    se.delete_user(cfg["hub"], n)
                    done.append(n)
                except S.SoftEtherError as e:
                    failed.append({"name": n, "error": str(e)[:120]})
            if done:
                sync.run(cfg)
            return {"deleted": done, "failed": failed}
        raise ApiError(404, "not_found", 404)

    # ---- 配布ファイル ----
    def api_get_profile(self, cfg, parts):
        if len(parts) < 2:
            raise ApiError(400, "bad_request")
        user, os_name = parts[0], parts[1]
        lang = "en" if "lang=en" in (urllib.parse.urlparse(self.path).query or "") else "ja"
        try:
            fname, mime, data = profiles.build(cfg, user, os_name, lang)
        except ValueError:
            raise ApiError(400, "bad_os")
        self._send(200, data, mime, {"Content-Disposition": 'attachment; filename="%s"' % fname})

    def api_get_ca(self, cfg, parts):
        fmt = parts[0] if parts else "crt"
        fname, mime, data = profiles.ca_file("pem" if fmt == "pem" else "crt")
        self._send(200, data, mime, {"Content-Disposition": 'attachment; filename="%s"' % fname})

    def api_get_cakey(self, cfg, parts):
        with open(certs.CA_KEY, "rb") as f:
            data = f.read()
        self._send(200, data, "application/x-pem-file",
                   {"Content-Disposition": 'attachment; filename="vfse-ca-%s.key"' % cfg["fqdn"]})

    # ---- 接続中 ----
    def api_get_sessions(self, cfg, parts):
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        try:
            se_sessions = [{"name": s.get("Name_str"), "user": s.get("Username_str"),
                            "host": s.get("Hostname_str") or s.get("RemoteHostname_str", ""),
                            "ip": s.get("ClientIP_ip", "")} for s in se.sessions(cfg["hub"])]
        except S.SoftEtherError:
            se_sessions = []
        return {"ikev2": W.list_sas(), "softether": se_sessions}

    # ---- 設定 ----
    def api_post_settings(self, cfg, parts):
        body = self._json()
        if "dns" in body:
            dns = [d.strip() for d in str(body["dns"]).split(",") if d.strip()]
            for d in dns:
                try:
                    ipaddress.ip_address(d)
                except ValueError:
                    raise ApiError(400, "bad_dns")
            # 空白で保存したら、LAN の DHCP サーバーが配っている DNS を読み直して入れる
            cfg["dns"] = dns or dhcpdns.lookup(use_cache=False)
        if "web_allow" in body and body["web_allow"] in ("private", "any"):
            cfg["web_allow"] = body["web_allow"]
        if "term_enabled" in body:
            cfg["term_enabled"] = bool(body["term_enabled"])
            if not cfg["term_enabled"]:
                with _lock:
                    tokens = list(_sessions.keys())
                for tk in tokens:
                    term.close_for(tk)
        if "term_user" in body:
            u = str(body["term_user"]).strip()
            if u and not term.valid_user(u):
                raise ApiError(400, "bad_term_user")
            cfg["term_user"] = u
        if isinstance(body.get("dyndns"), dict):
            _save_dyndns(cfg, body["dyndns"])
        mss_changed = False
        if "mss" in body:
            try:
                m = int(body["mss"])
            except (TypeError, ValueError):
                raise ApiError(400, "bad_mss")
            if not net.MSS_MIN <= m <= net.MSS_MAX:
                raise ApiError(400, "bad_mss")
            mss_changed = m != net.mss_value(cfg)
            cfg["mss"] = m
        C.save(cfg)
        if mss_changed:
            net.write_all(cfg)
            subprocess.run(["nft", "-f", net.NFT_FILE], capture_output=True)
        W.write_conn(cfg)
        W.reload_all()
        if cfg["mode"] == "new" and cfg.get("tap"):
            net.write_all(cfg)
            subprocess.run(["systemctl", "try-restart", "vfse-dnsmasq.service"], capture_output=True)
        return {"ok": True}

    def api_post_mydns(self, cfg, parts):
        if not dyndns.configured(cfg):
            raise ApiError(400, "ddns_incomplete")
        return {"ok": True, "status": dyndns.notify(cfg, force=True)}

    def api_post_cert(self, cfg, parts):
        body = self._json()
        action = parts[0] if parts else ""
        if action == "softether":
            cfg["softether_cert"] = bool(body.get("on"))
            C.save(cfg)
            if cfg["softether_cert"]:
                try:
                    certs.to_softether(cfg)
                except Exception as e:  # noqa
                    raise ApiError(500, "cert_failed: %s" % e, 500)
            return {"ok": True}
        if action == "mode":
            mode = body.get("mode")
            if mode not in ("ownca", "letsencrypt"):
                raise ApiError(400, "bad_mode")
            if body.get("challenge") in ("dns", "mydns", "http"):
                cfg["le_challenge"] = "http" if body["challenge"] == "http" else "dns"
            if "email" in body:
                cfg["le_email"] = str(body["email"]).strip()
            C.save(cfg)
            if mode == "letsencrypt" and certs.is_ip(cfg["fqdn"]):
                raise ApiError(400, "le_ip")
            if mode == "letsencrypt" and dyndns.le_challenge(cfg) == "http" and mfs.present():
                raise ApiError(400, "le_http_mfs")      # 80 番は Multi Frost Server の管理画面が使っている
            return _start_cert_job(["switch", mode])
        elif action == "renew":
            return _start_cert_job(["renew"])
        elif action == "remove-ca-key":
            os.unlink(certs.CA_KEY)
        elif action == "import-ca-key":
            key = str(body.get("key", ""))
            if "PRIVATE KEY" not in key:
                raise ApiError(400, "bad_key")
            C.write_private(certs.CA_KEY, key)
        else:
            raise ApiError(404, "not_found", 404)
        return {"ok": True, "cert": certs.info(C.load())}

    def api_get_licenses(self, cfg, parts):
        """設定の画面の「ライセンス」用: このサーバーで使っている版。"""
        pk = {}
        try:
            with open(os.path.join(C.STATE_DIR, "packages.txt"), encoding="utf-8") as f:
                for line in f:
                    m = re.match(r"(strongswan|dnsmasq)\S*[\s-]+([0-9][^\s]*)", line.strip())
                    if m and m.group(1) not in pk:
                        pk[m.group(1)] = m.group(2)
        except OSError:
            pass
        se_ver = ""
        try:
            i = S.SoftEther(cfg["admin_password"], cfg["rpc_port"]).server_info()
            v, b = int(i.get("ServerVerInt_u32") or 0), int(i.get("ServerBuildInt_u32") or 0)
            if v:
                se_ver = "%d.%02d Build %d" % (v // 100, v % 100, b)
        except Exception:  # noqa
            pass
        return {"vfse": __version__, "softether": se_ver, "strongswan": pk.get("strongswan", ""),
                "dnsmasq": pk.get("dnsmasq", "")}

    def api_get_certjob(self, cfg, parts):
        return {"job": certs.job_status(), "cert": certs.info(cfg)}

    def api_post_certjob(self, cfg, parts):
        # 結果を見終わったら消す
        if parts and parts[0] == "clear" and not certs.job_running():
            try:
                os.unlink(certs.JOB_FILE)
            except FileNotFoundError:
                pass
        # 自動で読み込み直したあとは、もう読み込み直さない(結果は閉じるまで残す)
        if parts and parts[0] == "seen" and certs.job_read():
            certs.job_write(reload=False)
        return {"ok": True}

    def api_post_service(self, cfg, parts):
        unit = parts[0] if parts else ""
        if unit not in watchdog.services(cfg):
            raise ApiError(400, "bad_service")
        subprocess.run(["systemctl", "restart", unit], capture_output=True, timeout=60)
        return {"ok": True, "active": watchdog.active(unit)}

    # ---- VPN の端末のアドレスの範囲と、仮想 DHCP ----
    def api_post_ranges(self, cfg, parts):
        body = self._json()
        if parts and parts[0] == "suggest":
            return {"suggest": net.suggest(cfg)}
        pool = str(body.get("pool", cfg["pool"])).strip()
        has_tap = cfg["mode"] == "new" and bool(cfg.get("tap"))
        tap_subnet = str(body.get("tap_subnet", cfg["tap_subnet"])).strip() if has_tap else ""
        start = str(body.get("dhcp_start", "")).strip()
        end = str(body.get("dhcp_end", "")).strip()
        try:
            lease = int(body.get("dhcp_lease_hours") or 12)
        except ValueError:
            raise ApiError(400, "bad_dhcp_range")
        if not 1 <= lease <= 720:
            raise ApiError(400, "bad_dhcp_range")
        pstart = str(body.get("pool_start", "")).strip()
        pend = str(body.get("pool_end", "")).strip()
        lan_mode = bool(body.get("ike_lan"))
        if lan_mode:
            # IKEv2 の端末を LAN に置く: 範囲は LAN そのもの。振る範囲(始まり・終わり)は必ず決める
            pool, me = net.lan_network()
            if not pool:
                raise ApiError(400, "no_lan")
            err = net.check_lan_range(pool, pstart, pend, me) or \
                net.check_ranges(pool, tap_subnet, start, end, net.used_networks(cfg), pool_on_lan=True)
        else:
            err = net.check_ranges(pool, tap_subnet, start, end, net.used_networks(cfg)) or \
                net.check_pool_range(pool, pstart, pend)
        if err:
            raise ApiError(400, err)
        cfg["pool"], cfg["pool_start"], cfg["pool_end"], cfg["ike_lan"] = pool, pstart, pend, lan_mode
        if has_tap:
            cfg["tap_subnet"], cfg["dhcp_start"], cfg["dhcp_end"] = tap_subnet, start, end
            cfg["dhcp_lease_hours"] = lease
        C.save(cfg)
        net.up(cfg, wait=5)
        if net.dhcp_on(cfg):
            subprocess.run(["systemctl", "restart", "vfse-dnsmasq.service"], capture_output=True)
        W.write_conn(cfg)
        if vpnmode.strongswan_active():
            W.reload_all()
        return {"ok": True}

    def api_post_dhcp(self, cfg, parts):
        on = bool(self._json().get("enabled"))
        cfg["dhcp_enabled"] = on
        C.save(cfg)
        if on:
            net.up(cfg, wait=5)
            subprocess.run(["systemctl", "enable", "--now", "vfse-dnsmasq.service"], capture_output=True)
            subprocess.run(["systemctl", "restart", "vfse-dnsmasq.service"], capture_output=True)
        else:
            subprocess.run(["systemctl", "disable", "--now", "vfse-dnsmasq.service"], capture_output=True)
        return {"ok": True}

    # ---- ルーターに頼む(UPnP)・回線の判別・IPv6 ----
    def api_post_upnp(self, cfg, parts):
        action = parts[0] if parts else ""
        try:
            if action == "add":
                return upnp.add_all(cfg)
            if action == "remove":
                return upnp.remove_all()
        except upnp.UPnPError as e:
            raise ApiError(400, "upnp: %s" % e)
        except OSError as e:
            raise ApiError(400, "upnp: %s" % e)
        raise ApiError(404, "not_found", 404)

    def api_post_linecheck(self, cfg, parts):
        return upnp.line_check()

    def api_post_ipv6(self, cfg, parts):
        return upnp.set_ipv6(cfg, bool(self._json().get("on")))

    def api_get_env(self, cfg, parts):
        """既存の SoftEther の様子と説明(既存の SoftEther に追加したとき)。"""
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        report = envread.read(se)
        return {"report": report, "explain": envread.explain(report, cfg["hub"])}

    # ---- VPN の方式 ----
    def api_get_notice(self, cfg, parts):
        """どの画面でも出す知らせ(Web UI 以外から設定が変えられたとき)。"""
        st = C.load_status()
        return {"vpn": {"notice": st.get("guard_notice"), "error": st.get("guard_error")}}

    def api_post_vpn(self, cfg, parts):
        if parts and parts[0] == "ack":
            vpnmode.ack()
            return {"ok": True}
        try:
            vpnmode.update(cfg, self._json())
        except ValueError as e:
            raise ApiError(400, str(e))
        except S.SoftEtherError as e:
            raise ApiError(500, "softether: %s" % e, 500)
        return {"ok": True, "vpn": vpnmode.status(cfg)}

    def api_post_psk(self, cfg, parts):
        """事前共有キーを見る(Web 管理画面のパスワードをもう一度入れたときだけ)。"""
        pw = str(self._json().get("password", ""))
        if not hmac.compare_digest(pw.encode(), str(cfg.get("admin_password", "")).encode()):
            time.sleep(1)
            raise ApiError(403, "wrong_password", 403)   # 401 にすると画面がログアウト扱いになる
        return {"psk": vpnmode.get(cfg)["psk"]}

    def api_post_password(self, cfg, parts):
        """Web 管理画面のパスワード(= SoftEther VPN のサーバー管理パスワード)を変える。"""
        body = self._json()
        cur, new = str(body.get("current", "")), str(body.get("new", ""))
        if not hmac.compare_digest(cur.encode(), str(cfg.get("admin_password", "")).encode()):
            time.sleep(1)
            raise ApiError(403, "wrong_password", 403)
        if len(new) < 8 or len(new) > 255:
            raise ApiError(400, "short_password")
        try:
            S.SoftEther(cfg["admin_password"], cfg["rpc_port"]).set_server_password(new)
        except S.SoftEtherError as e:
            raise ApiError(500, "softether: %s" % e, 500)
        cfg["admin_password"] = new
        C.save(cfg)
        return {"ok": True}

    def api_get_openvpn(self, cfg, parts):
        try:
            data = S.SoftEther(cfg["admin_password"], cfg["rpc_port"]).openvpn_config_zip()
        except S.SoftEtherError as e:
            raise ApiError(500, "softether: %s" % e, 500)
        name = "openvpn-config_%s.zip" % re.sub(r"[^a-z0-9.-]", "-", cfg.get("fqdn") or "server")
        self._send(200, data, "application/zip",
                   headers={"Content-Disposition": "attachment; filename=\"%s\"" % name})

    # ---- SoftEther のダイナミック DNS ----
    def api_post_ddns(self, cfg, parts):
        body = self._json()
        action = parts[0] if parts else ""
        try:
            if action == "rename":
                old = (ddns.status(cfg).get("fqdn") or "").lower()
                ddns.change(cfg, str(body.get("name", "")))
                new = (ddns.status(cfg).get("fqdn") or "").lower()
                # 証明書の名前に入れていたら、新しい名前に入れ替える
                alts = cfg.get("alt_names") or []
                if old and old in alts and new:
                    cfg["alt_names"] = [new if a == old else a for a in alts]
                    self._apply_names(cfg, bool(body.get("recreate_ca")))
            elif action in ("disable", "enable"):
                ddns.set_disabled(cfg, action == "disable")
            else:
                raise ApiError(404, "not_found", 404)
        except ValueError as e:
            raise ApiError(400, str(e))
        except S.SoftEtherError as e:
            raise ApiError(400, "softether: %s" % e)
        except RuntimeError as e:
            raise ApiError(500, str(e), 500)
        return {"ok": True, "ddns": ddns.status(cfg)}

    # ---- サーバーのアドレス(と、別のアドレス)----
    def _apply_names(self, cfg, recreate_ca=False):
        names = W.server_names(cfg)
        # 自前CA の証明書は、Let's Encrypt を使っているときも作っておく(切り替えたとき用)
        if not certs.ca_allows(names):
            if not recreate_ca:
                raise ApiError(409, "need_new_ca", 409)
            certs.recreate_ca(cfg)
        elif certs.cert_names(certs.OWN_CERT) != names:
            certs.issue_own(names)
        C.save(cfg)
        if cfg["cert_mode"] == "ownca":
            certs.deploy(cfg)
        W.write_conn(cfg)
        if vpnmode.strongswan_active():
            W.reload_all()

    def api_post_names(self, cfg, parts):
        body = self._json()
        main = str(body.get("main", cfg["fqdn"])).strip().lower()
        alts = [str(a).strip().lower() for a in (body.get("alt_names") or []) if str(a).strip()]
        for n in [main] + alts:
            if not (certs.is_ip(n) or re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+", n)):
                raise ApiError(400, "bad_name: " + n)
        if cfg["cert_mode"] == "letsencrypt" and certs.is_ip(main):
            raise ApiError(400, "le_ip")
        old_main = cfg["fqdn"]
        cfg["fqdn"] = main
        cfg["alt_names"] = [a for a in dict.fromkeys(alts) if a != main]
        self._apply_names(cfg, bool(body.get("recreate_ca")))
        if cfg["cert_mode"] == "letsencrypt" and main != old_main:
            # 新しい名前で Let's Encrypt の証明書を取り直す(数分かかるので Web UI の外で)
            return dict(_start_cert_job(["switch", "letsencrypt"]), cert_job=True)
        return {"ok": True}

    def api_post_sync(self, cfg, parts):
        users, skipped, changed = sync.run(cfg, force=True)
        return {"ok": True, "users": len({n.lower() for n, _ in users}), "skipped": len(skipped)}

    # ---- ネットワーク ----
    def api_get_update(self, cfg, parts):
        return {"version": __version__, "latest": _latest_version(force=bool(parts and parts[0] == "check")),
                "running": _update_running(), "result": _update_result(), "log": _update_log_tail()}

    def api_post_update(self, cfg, parts):
        if _update_running():
            raise ApiError(409, "update_running")
        os.makedirs(LOG_DIR, exist_ok=True)
        try:
            os.unlink(UPDATE_RESULT)
        except FileNotFoundError:
            pass
        url = "https://raw.githubusercontent.com/%s/main/install.sh" % REPO
        # systemd がコマンドの中の $ や % を置き換えないよう、手順はファイルにして渡す
        script = "\n".join([
            "#!/bin/bash",
            "set -o pipefail",
            'echo "== $(date "+%F %T") 更新を始めます / Update started (v__OLD__)"',
            'curl -fsSL "__URL__" | bash',
            "rc=$?",
            'v=$(cat /opt/vpn-frost-se/VERSION 2>/dev/null || echo "?")',
            'echo "== $(date "+%F %T") 終わりました / Finished (exit $rc)"',
            'printf \'{"exit": %d, "from": "__OLD__", "to": "%s", "time": %d}\' "$rc" "$v" "$(date +%s)" > "__RES__"',
            ""]).replace("__URL__", url).replace("__OLD__", __version__).replace("__RES__", UPDATE_RESULT)
        runner = os.path.join(C.STATE_DIR, "update.sh")
        C.write_private(runner, script)
        _save_sessions_for_restart()
        subprocess.run(["systemctl", "reset-failed", UPDATE_UNIT + ".service"], capture_output=True)
        r = subprocess.run(["systemd-run", "--unit=" + UPDATE_UNIT, "--collect",
                            "--setenv=HOME=/root", "--property=StandardOutput=append:" + UPDATE_LOG,
                            "--property=StandardError=append:" + UPDATE_LOG,
                            "/bin/bash", runner], capture_output=True, text=True)
        if r.returncode != 0:
            raise ApiError(500, "update_failed: " + (r.stderr.strip() or "systemd-run"))
        return {"ok": True}

    def api_get_net(self, cfg, parts):
        if not netui.available():
            return {"available": False}
        return {"available": True, "devices": netui.devices(), "pending": netui.pending(), "pending_left": netui.pending_left(),
                "mfs": mfs.info(),
                "client_device": netui.device_of_client(self.client_address[0].replace("::ffff:", "")),
                "rollback_sec": netui.ROLLBACK_SEC}

    def api_post_net(self, cfg, parts):
        body = self._json()
        action = parts[0] if parts else ""
        try:
            # Multi Frost Server が受け持つアダプターは、ここでは変えない(画面が古いままでも断る)
            dev = "wlan0" if action == "wifi" else str(body.get("device", ""))
            if action in ("ipv4", "enable", "wifi") and mfs.managed(dev):
                raise ApiError(409, "mfs_managed")
            if action == "scan":
                return {"ok": True, "networks": netui.wifi_scan()}
            if action == "ipv4":
                dns = [d.strip() for d in str(body.get("dns", "")).split(",") if d.strip()]
                new = netui.set_ipv4(str(body.get("device", "")), "manual" if body.get("method") == "manual" else "auto",
                                     str(body.get("address", "")).strip(), int(body.get("prefix") or 24),
                                     str(body.get("gateway", "")).strip(), dns)
                return {"ok": True, "new_address": new, "rollback_sec": netui.ROLLBACK_SEC}
            if action == "enable":
                netui.set_enabled(str(body.get("device", "")), bool(body.get("on")))
                return {"ok": True, "rollback_sec": netui.ROLLBACK_SEC}
            if action == "wifi":
                ok, msg = netui.wifi_connect(str(body.get("ssid", "")), str(body.get("password", "")))
                if not ok:
                    raise ApiError(400, "wifi_failed: " + msg)
                return {"ok": True, "rollback_sec": netui.ROLLBACK_SEC}
            if action == "confirm":
                netui.confirm()
                return {"ok": True}
            if action == "rollback":
                return {"ok": netui.rollback()}
        except ValueError as e:
            raise ApiError(400, str(e))
        raise ApiError(404, "not_found", 404)

    # ---- ターミナル(上級者向け) ----
    def _term_allowed(self, cfg):
        if not cfg.get("term_enabled"):
            raise ApiError(403, "term_disabled", 403)
        c = dict(cfg)
        c["web_allow"] = "private"        # どこからでも開ける設定でも、ターミナルは LAN と VPN の中だけ
        if not _allowed(self.client_address[0], c):
            raise ApiError(403, "forbidden_network", 403)

    def api_post_term(self, cfg, parts):
        self._term_allowed(cfg)
        action = parts[0] if parts else ""
        if action == "lock":
            term.close_for(self._token())
            return {"ok": True}
        raise ApiError(404, "not_found", 404)

    def _term_ws(self, cfg, query):
        """ターミナルの WebSocket。ログイン済み・ターミナルの解錠済み・同じサイトからの接続だけ受け付ける。"""
        try:
            if not self._authed():
                raise ApiError(401, "login", 401)
            self._term_allowed(cfg)
            user = cfg.get("term_user") or term.default_user()
            if not user or not term.valid_user(user):
                raise ApiError(400, "term_no_user")
            origin = self.headers.get("Origin") or ""
            if urllib.parse.urlparse(origin).netloc != (self.headers.get("Host") or ""):
                raise ApiError(403, "bad_origin", 403)
            key = self.headers.get("Sec-WebSocket-Key") or ""
            if (self.headers.get("Upgrade") or "").lower() != "websocket" or not key:
                raise ApiError(400, "not_websocket")
        except ApiError as e:
            return self._send(e.status, {"error": e.key})
        self.protocol_version = "HTTP/1.1"     # WebSocket の返事は HTTP/1.1 で返す決まり
        self.send_response(101)
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", term.ws_accept(key))
        self.end_headers()
        self.wfile.flush()
        self.close_connection = True
        self.connection.settimeout(None)        # 打たずに見ているだけの時間でも切らない
        try:
            cols = int((query.get("c") or ["80"])[0])
            rows = int((query.get("r") or ["24"])[0])
        except ValueError:
            cols, rows = 80, 24
        term.Session(self.rfile, self.connection, self.client_address[0], self._token(), user).run(cols, rows)


class TLSServer(ThreadingHTTPServer):
    daemon_threads = True
    ctx = None

    def finish_request(self, request, client_address):
        # TLS の握手は接続ごとのスレッドで行う(遅い相手がほかの接続を止めないように)
        request.settimeout(30)
        try:
            tls = self.ctx.wrap_socket(request, server_side=True)
        except (ssl.SSLError, OSError):
            return
        try:
            super().finish_request(tls, client_address)
        finally:
            try:
                tls.close()
            except OSError:
                pass


class TLSServer6(TLSServer):
    address_family = socket.AF_INET6

    def server_bind(self):
        try:
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        except OSError:
            pass
        super().server_bind()


def serve(port=None):
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    cfg = C.load()
    port = port or cfg.get("web_port", 9443)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(os.path.join(C.ETC_DIR, "web.pem"), os.path.join(C.ETC_DIR, "web.key"))
    try:
        httpd = TLSServer6(("::", port), Handler)
    except OSError:
        httpd = TLSServer(("0.0.0.0", port), Handler)
    httpd.ctx = ctx
    _load_sessions_after_restart()
    log.info("listening on :%d", port)
    httpd.serve_forever()
