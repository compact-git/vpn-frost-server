"""上級者向け: Web UI からサーバーにコマンドを送る(SSH なしで操作するため)。

- 初期はオフ。設定でオンにしたときだけ使える
- 使い始めに管理パスワードをもう一度入れる
- LAN と VPN の中からだけ(Web UI をどこからでも開ける設定でも、ここは使えない)
- 1回ずつコマンドを実行して結果を返す。画面を使い続けるコマンド(nano・top など)は使えない
- 実行したコマンドは /var/log/vpn-frost-se/terminal.log に残す(結果は残さない)
"""
import datetime
import os
import subprocess

LOG = "/var/log/vpn-frost-se/terminal.log"
MARK = "__VFSE_PWD__"
MAX_OUT = 256 * 1024
TIMEOUT = 600


def log(ip, cwd, cmd):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s %s $ %s\n" % (datetime.datetime.now().isoformat(timespec="seconds"), ip, cwd, cmd))
        os.chmod(LOG, 0o600)
    except OSError:
        pass


def run(cmd, cwd="/root", ip=""):
    """コマンドを1回実行する。戻り値: (出力, 終了コード, 実行後の作業フォルダー)"""
    cmd = cmd.rstrip()
    if not cmd:
        return "", 0, cwd
    log(ip, cwd, cmd)
    script = 'cd -- "$VFSE_CWD" 2>/dev/null || cd /root\n%s\n__rc=$?\nprintf "\\n%s%%s\\n" "$PWD"\nexit $__rc\n' % (cmd, MARK)
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root",
           "TERM": "dumb", "LANG": os.environ.get("LANG", "C.UTF-8"), "VFSE_CWD": cwd,
           "DEBIAN_FRONTEND": "noninteractive", "SYSTEMD_PAGER": "", "PAGER": "cat"}
    try:
        r = subprocess.run(["bash", "-c", script], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, env=env, timeout=TIMEOUT)
        out, rc = r.stdout, r.returncode
    except subprocess.TimeoutExpired as e:
        out, rc = (e.stdout or b"") + ("\n[%d 秒で打ち切りました / timed out]\n" % TIMEOUT).encode(), 124
    text = out.decode("utf-8", "replace")
    new_cwd = cwd
    i = text.rfind("\n" + MARK)
    if i >= 0:
        new_cwd = text[i + 1 + len(MARK):].strip() or cwd
        text = text[:i]
    if len(text) > MAX_OUT:
        text = "…(先頭を省略 / truncated)…\n" + text[-MAX_OUT:]
    return text, rc, new_cwd
