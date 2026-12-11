"""上級者向け: Web UI の中のターミナル(SSH と同じように使える)。

- 初期はオフ。設定でオンにしたときだけ使える
- 使い始めに管理パスワードをもう一度入れる
- LAN と VPN の中からだけ(Web UI をどこからでも開ける設定でも、ここは使えない)
- 本物の端末(PTY)で root のシェルを動かし、ブラウザとは WebSocket でつなぐ。
  入力を待つコマンド(パスワードの確認、Y/n、nano、top など)も使える
- 始めた時刻・終わった時刻と接続元を /var/log/vpn-frost-se/terminal.log に残す(打った内容は残さない)
"""
import base64
import datetime
import fcntl
import hashlib
import json
import os
import pty
import select
import signal
import struct
import termios
import threading

LOG = "/var/log/vpn-frost-se/terminal.log"
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_FRAME = 1024 * 1024

_active = {}            # ログインのトークン -> {Session, ...}
_active_lock = threading.Lock()


def log(ip, what):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s %s\n" % (datetime.datetime.now().isoformat(timespec="seconds"), ip, what))
        os.chmod(LOG, 0o600)
    except OSError:
        pass


def ws_accept(key):
    return base64.b64encode(hashlib.sha1((key + WS_GUID).encode()).digest()).decode()


def _locale():
    lang = os.environ.get("LANG", "")
    try:
        with open("/etc/default/locale", encoding="utf-8") as f:
            for line in f:
                if line.startswith("LANG="):
                    lang = line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return lang or "C.UTF-8"


class Session:
    """ブラウザ 1 枚分のターミナル。"""

    def __init__(self, rfile, sock, ip, token):
        self.rfile, self.sock, self.ip, self.token = rfile, sock, ip, token
        self.send_lock = threading.Lock()
        self.pid = None
        self.fd = None
        self.closed = False

    # ---- WebSocket ----
    def _send(self, opcode, payload=b""):
        n = len(payload)
        if n < 126:
            head = struct.pack("!BB", 0x80 | opcode, n)
        elif n < 65536:
            head = struct.pack("!BBH", 0x80 | opcode, 126, n)
        else:
            head = struct.pack("!BBQ", 0x80 | opcode, 127, n)
        with self.send_lock:
            if self.closed and opcode != 8:
                return
            try:
                self.sock.sendall(head + payload)
            except OSError:
                self.closed = True

    def _read_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.rfile.read(n - len(buf))
            if not chunk:
                raise EOFError
            buf += chunk
        return buf

    def _recv(self):
        """1 つのメッセージを受け取る。(opcode, payload)"""
        data, first_op = b"", None
        while True:
            b1, b2 = self._read_exact(2)
            fin, op = b1 & 0x80, b1 & 0x0F
            masked, n = b2 & 0x80, b2 & 0x7F
            if n == 126:
                n = struct.unpack("!H", self._read_exact(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._read_exact(8))[0]
            if n > MAX_FRAME or not masked:
                raise EOFError
            mask = self._read_exact(4)
            raw = self._read_exact(n)
            payload = bytes(b ^ mask[i % 4] for i, b in enumerate(raw))
            if op >= 8:                      # 制御フレームは途中でも来る
                return op, payload
            if first_op is None:
                first_op = op
            data += payload
            if fin:
                return first_op, data

    # ---- 端末 ----
    def _spawn(self, cols, rows):
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir("/root")
            env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root",
                   "USER": "root", "LOGNAME": "root", "SHELL": "/bin/bash", "TERM": "xterm-256color",
                   "COLORTERM": "truecolor", "LANG": _locale()}
            try:
                os.execve("/bin/bash", ["-bash", "-l"], env)
            finally:
                os._exit(127)
        self.pid, self.fd = pid, fd
        self._resize(cols, rows)

    def _resize(self, cols, rows):
        try:
            cols = max(20, min(int(cols), 500))
            rows = max(5, min(int(rows), 200))
            fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        except (OSError, ValueError, TypeError):
            pass

    def _pump_out(self):
        """端末の出力をブラウザへ送る。"""
        try:
            while not self.closed:
                r, _, _ = select.select([self.fd], [], [], 1.0)
                if not r:
                    continue
                try:
                    data = os.read(self.fd, 65536)
                except OSError:
                    break
                if not data:
                    break
                self._send(2, data)
        finally:
            # シェルが終わった(exit など)ら、ブラウザ側も閉じる
            self._send(8, struct.pack("!H", 1000))
            self.closed = True

    def close(self):
        self.closed = True
        if self.pid:
            try:
                os.killpg(os.getpgid(self.pid), signal.SIGHUP)
            except OSError:
                pass
            try:
                os.kill(self.pid, signal.SIGHUP)
            except OSError:
                pass
            try:
                os.waitpid(self.pid, 0)
            except ChildProcessError:
                pass
            self.pid = None
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = None

    def run(self, cols=80, rows=24):
        self._spawn(cols, rows)
        with _active_lock:
            _active.setdefault(self.token, set()).add(self)
        log(self.ip, "(start)")
        t = threading.Thread(target=self._pump_out, daemon=True)
        t.start()
        try:
            while not self.closed:
                op, payload = self._recv()
                if op == 8:                       # 閉じる
                    break
                if op == 9:                       # ping
                    self._send(10, payload)
                    continue
                if op == 2:                       # キー入力(そのまま)
                    os.write(self.fd, payload)
                elif op == 1:                     # 文字: 制御用の JSON
                    try:
                        msg = json.loads(payload.decode("utf-8"))
                    except ValueError:
                        continue
                    if "i" in msg:
                        os.write(self.fd, str(msg["i"]).encode("utf-8"))
                    if "r" in msg:
                        self._resize(*msg["r"][:2])
        except (EOFError, OSError, ValueError):
            pass
        finally:
            self.close()
            with _active_lock:
                s = _active.get(self.token)
                if s:
                    s.discard(self)
            log(self.ip, "(end)")


def close_for(token):
    """ロックしたとき・ログアウトしたとき: そのログインで開いているターミナルを閉じる。"""
    with _active_lock:
        sessions = list(_active.pop(token, set()))
    for s in sessions:
        s._send(8, struct.pack("!H", 1000))
        s.close()
