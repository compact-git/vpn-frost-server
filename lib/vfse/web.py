"""Web UI(管理画面)のサーバー。Python の標準ライブラリだけで動く。

- HTTPS(VPN と同じ証明書)
- ログインは SoftEther のサーバー管理パスワード
- 既定では LAN と VPN の中からだけ開ける
"""
import hmac
import ipaddress
import json
import logging
import mimetypes
import os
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
from . import config as C
from . import mydns
from . import net
from . import netui
from . import term
from . import profiles
from . import softether as S
from . import strongswan as W
from . import sync
from . import watchdog

log = logging.getLogger("vfse.web")

WEB_DIR = os.environ.get("VFSE_WEB_DIR", os.path.join(C.APP_DIR, "web"))
SESSION_TTL = 12 * 3600
REPO = "compact-git/vpn-frost-server"

_sessions = {}            # token -> {"exp": 期限, "term": ターミナルの解錠, "cwd": 作業フォルダー}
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


def _latest_version():
    """GitHub の最新リリースを 6 時間に 1 回だけ確認する。"""
    now = time.time()
    if now - _update_cache["time"] < 6 * 3600:
        return _update_cache["latest"]
    _update_cache["time"] = now
    try:
        req = urllib.request.Request("https://api.github.com/repos/%s/releases/latest" % REPO,
                                     headers={"User-Agent": "vpn-frost-se"})
        with urllib.request.urlopen(req, timeout=8) as r:
            _update_cache["latest"] = json.loads(r.read()).get("tag_name", "").lstrip("v") or None
    except Exception:
        pass
    return _update_cache["latest"]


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
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'")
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

    def _json(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 64 * 1024:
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
        path = urllib.parse.urlparse(self.path).path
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
                                        "net_pending_left": netui.pending_left()})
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
            _sessions[tok] = {"exp": time.time() + SESSION_TTL, "term": False, "cwd": "/root"}
        self._send(200, {"ok": True}, headers={
            "Set-Cookie": "vfse=%s; Path=/; HttpOnly; Secure; SameSite=Strict" % tok})

    def api_post_logout(self, cfg, parts):
        with _lock:
            _sessions.pop(self._token(), None)
        self._send(200, {"ok": True}, headers={"Set-Cookie": "vfse=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict"})

    # ---- 状態 ----
    def api_get_state(self, cfg, parts):
        st = C.load_status()
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        services = {u: watchdog.active(u) for u in watchdog.services(cfg)}
        try:
            ipsec = se.ipsec()
            info = se.server_info()
            se_ok = True
        except S.SoftEtherError:
            ipsec, info, se_ok = {}, {}, False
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
            "services": services,
            "softether": {"ok": se_ok, "version": info.get("ServerProductVer_u32"),
                          "build": info.get("ServerBuildInt_u32"),
                          "l2tp": bool(ipsec.get("L2TP_IPsec_bool")), "etherip": bool(ipsec.get("EtherIP_IPsec_bool")),
                          "l2tp_raw": bool(ipsec.get("L2TP_Raw_bool"))},
            "cert": certs.info(cfg),
            "mydns": {"enabled": cfg["mydns"]["enabled"], "master_id": cfg["mydns"]["master_id"],
                      "ipv6": cfg["mydns"].get("ipv6", False), "status": st.get("mydns")},
            "sync": st.get("sync"),
            "watchdog": st.get("watchdog"),
            "events": st.get("events", [])[:20],
            "ikev2": W.list_sas(),
            "wifi": watchdog.wifi_status(),
            "web_allow": cfg.get("web_allow", "private"),
            "term_enabled": bool(cfg.get("term_enabled")),
            "net_pending": netui.pending(),
            "le_challenge": cfg.get("le_challenge"),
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
            se.create_user(cfg["hub"], name, pw, str(body.get("realname", "")), str(body.get("note", "")))
        else:
            name, action = parts[0], (parts[1] if len(parts) > 1 else "")
            if action == "password":
                pw = str(body.get("password", ""))
                if len(pw) < 8:
                    raise ApiError(400, "short_password")
                se.set_user(cfg["hub"], name, password=pw)
            elif action == "update":
                se.set_user(cfg["hub"], name, realname=str(body.get("realname", "")), note=str(body.get("note", "")))
            elif action == "delete":
                se.delete_user(cfg["hub"], name)
            else:
                raise ApiError(404, "not_found", 404)
        sync.run(cfg)
        return {"ok": True}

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
            cfg["dns"] = dns
        if "web_allow" in body and body["web_allow"] in ("private", "any"):
            cfg["web_allow"] = body["web_allow"]
        if "term_enabled" in body:
            cfg["term_enabled"] = bool(body["term_enabled"])
            if not cfg["term_enabled"]:
                with _lock:
                    for st in _sessions.values():
                        st["term"] = False
        if "mydns" in body and isinstance(body["mydns"], dict):
            m = body["mydns"]
            cfg["mydns"]["enabled"] = bool(m.get("enabled"))
            cfg["mydns"]["ipv6"] = bool(m.get("ipv6"))
            if m.get("master_id") is not None:
                cfg["mydns"]["master_id"] = str(m["master_id"]).strip()
            if m.get("password"):
                cfg["mydns"]["password"] = str(m["password"])
        C.save(cfg)
        W.write_conn(cfg)
        W.reload_all()
        if cfg["mode"] == "new" and cfg.get("tap"):
            net.write_all(cfg)
            subprocess.run(["systemctl", "try-restart", "vfse-dnsmasq.service"], capture_output=True)
        return {"ok": True}

    def api_post_mydns(self, cfg, parts):
        return {"ok": True, "status": mydns.notify(cfg, force=True)}

    def api_post_cert(self, cfg, parts):
        body = self._json()
        action = parts[0] if parts else ""
        if action == "mode":
            mode = body.get("mode")
            if mode not in ("ownca", "letsencrypt"):
                raise ApiError(400, "bad_mode")
            if body.get("challenge") in ("mydns", "http"):
                cfg["le_challenge"] = body["challenge"]
            if "email" in body:
                cfg["le_email"] = str(body["email"]).strip()
            try:
                certs.setup(cfg, mode)
            except Exception as e:
                raise ApiError(500, "cert_failed: %s" % e, 500)
        elif action == "renew":
            if cfg["cert_mode"] == "ownca":
                certs.issue_own(cfg["fqdn"])
                certs.deploy(cfg)
            else:
                r = subprocess.run(["certbot", "renew", "--cert-name", certs.LE_NAME, "--force-renewal"],
                                   capture_output=True, text=True, timeout=600)
                if r.returncode != 0:
                    raise ApiError(500, "cert_failed: %s" % r.stderr[-300:], 500)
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

    def api_post_service(self, cfg, parts):
        unit = parts[0] if parts else ""
        if unit not in watchdog.services(cfg):
            raise ApiError(400, "bad_service")
        subprocess.run(["systemctl", "restart", unit], capture_output=True, timeout=60)
        return {"ok": True, "active": watchdog.active(unit)}

    def api_post_l2tp(self, cfg, parts):
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        se.set_ipsec(l2tp_ipsec=False, etherip=False)
        subprocess.run(["systemctl", "restart", W.service_name()], capture_output=True, timeout=60)
        return {"ok": True}

    def api_post_sync(self, cfg, parts):
        users, skipped, changed = sync.run(cfg, force=True)
        return {"ok": True, "users": len({n.lower() for n, _ in users}), "skipped": len(skipped)}

    # ---- ネットワーク ----
    def api_get_net(self, cfg, parts):
        if not netui.available():
            return {"available": False}
        return {"available": True, "devices": netui.devices(), "pending": netui.pending(), "pending_left": netui.pending_left(),
                "client_device": netui.device_of_client(self.client_address[0].replace("::ffff:", "")),
                "rollback_sec": netui.ROLLBACK_SEC}

    def api_post_net(self, cfg, parts):
        body = self._json()
        action = parts[0] if parts else ""
        try:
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
        body = self._json()
        action = parts[0] if parts else ""
        st = self._sess()
        if action == "unlock":
            pw = str(body.get("password", ""))
            if not hmac.compare_digest(pw.encode(), str(cfg.get("admin_password", "")).encode()):
                time.sleep(1)
                raise ApiError(403, "wrong_password", 403)   # 401 にすると画面がログアウト扱いになる
            with _lock:
                st["term"] = True
            term.log(self.client_address[0], "-", "(unlock)")
            return {"ok": True, "cwd": st.get("cwd", "/root")}
        if not st.get("term"):
            raise ApiError(403, "term_locked", 403)
        if action == "run":
            cmd = str(body.get("cmd", ""))
            if len(cmd) > 4000:
                raise ApiError(400, "too_long")
            out, rc, cwd = term.run(cmd, st.get("cwd", "/root"), self.client_address[0])
            with _lock:
                st["cwd"] = cwd
            return {"ok": True, "output": out, "rc": rc, "cwd": cwd}
        if action == "lock":
            with _lock:
                st["term"] = False
            return {"ok": True}
        raise ApiError(404, "not_found", 404)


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
    log.info("listening on :%d", port)
    httpd.serve_forever()
