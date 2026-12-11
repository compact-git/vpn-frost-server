"""SoftEther のダイナミック DNS(○○.softether.net)。

- 状態(名前・いまの IP・エラー)を読む
- 名前を変える(JSON-RPC)
- 使う / 使わないを切り替える(JSON-RPC ではできないので、SoftEther を止めて設定ファイルを書き換える)
"""
import os
import re
import subprocess
import time

from . import config as C
from . import softether as S


def _se(cfg):
    return S.SoftEther(cfg["admin_password"], cfg["rpc_port"])


def config_path(cfg):
    return os.path.join(cfg["softether_dir"], "vpn_server.config")


def disabled(cfg):
    """設定ファイルで止められていれば True(読めなければ None)。"""
    try:
        with open(config_path(cfg), encoding="utf-8-sig", errors="replace") as f:
            txt = f.read()
    except OSError:
        return None
    m = re.search(r"declare DDnsClient\s*\{(.*?)\}", txt, re.S)
    if not m:
        return None
    d = re.search(r"bool Disabled (true|false)", m.group(1))
    return bool(d and d.group(1) == "true")


def status(cfg):
    out = {"disabled": disabled(cfg), "fqdn": "", "hostname": "", "suffix": "", "ipv4": "", "ipv6": "",
           "error": "", "can_toggle": bool(cfg.get("softether_service"))}
    if out["disabled"]:
        return out
    try:
        r = _se(cfg).ddns()
    except S.SoftEtherError as e:
        out["error"] = str(e)
        return out
    out.update({"fqdn": r.get("CurrentFqdn_str", ""), "hostname": r.get("CurrentHostName_str", ""),
                "suffix": r.get("DnsSuffix_str", ""), "ipv4": r.get("CurrentIPv4_str", ""),
                "ipv6": r.get("CurrentIPv6_str", ""),
                "error": "" if not r.get("Err_IPv4_u32") else r.get("ErrStr_IPv4_utf", "")})
    return out


def change(cfg, hostname):
    hostname = hostname.strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,30}[a-z0-9]", hostname):
        raise ValueError("bad_ddns_name")
    _se(cfg).ddns_change(hostname)


def _wait_rpc(cfg, sec=60):
    end = time.time() + sec
    while time.time() < end:
        try:
            _se(cfg).test()
            return True
        except S.SoftEtherError:
            time.sleep(2)
    return False


def set_disabled(cfg, off):
    """SoftEther を止めて設定ファイルの DDnsClient / Disabled を書き換え、起こし直す。つながっている端末は一度切れる。"""
    unit = cfg.get("softether_service")
    if not unit:
        raise RuntimeError("no_service")
    path = config_path(cfg)
    subprocess.run(["systemctl", "stop", unit], capture_output=True, timeout=120)
    try:
        with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
            txt = f.read()
        bom = txt != "" and open(path, "rb").read(3) == b"\xef\xbb\xbf"

        def fix(m):
            block = m.group(0)
            if re.search(r"bool Disabled (true|false)", block):
                return re.sub(r"bool Disabled (true|false)", "bool Disabled %s" % ("true" if off else "false"), block)
            nl = "\r\n" if "\r\n" in block else "\n"
            return block.replace("{", "{" + nl + "\t\tbool Disabled %s" % ("true" if off else "false"), 1)

        new = re.sub(r"declare DDnsClient\s*\{.*?\}", fix, txt, count=1, flags=re.S)
        with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
            f.write(new)
    finally:
        subprocess.run(["systemctl", "start", unit], capture_output=True, timeout=120)
    _wait_rpc(cfg)
    C.update_status(ddns_changed=time.time())
