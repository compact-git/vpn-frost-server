"""Web UI の「ネットワーク」画面(NetworkManager / nmcli)。

- LAN と Wi-Fi の状態、使う/使わない、Wi-Fi の接続先
- アダプターごとの DHCP / 固定 IP
- IP を変えるとブラウザとのつながりが切れるので、変更の前の設定を保存し、
  2 分以内に新しい画面で「確定」しなければ自動で元に戻す
"""
import ipaddress
import json
import os
import re
import subprocess

from . import config as C

BACKUP = os.path.join(C.STATE_DIR, "net-rollback.json")
ROLLBACK_UNIT = "vfse-net-rollback"
ROLLBACK_SEC = 120


def _nm(*args, timeout=30):
    return subprocess.run(["nmcli", *args], capture_output=True, text=True, timeout=timeout)


def _split(line):
    """nmcli -t の1行を分ける(値の中の : は \\: になっている)。"""
    parts, cur, esc = [], "", False
    for ch in line:
        if esc:
            cur += ch
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == ":":
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def available():
    return subprocess.run(["which", "nmcli"], capture_output=True).returncode == 0


def con_for(dev):
    """そのアダプターで使う接続の名前(使用中のもの、なければ最後に使ったもの)。"""
    r = _nm("-t", "-f", "NAME,DEVICE,TYPE", "con", "show")
    rows = [_split(x) for x in r.stdout.splitlines() if x]
    for name, d, _t in rows:
        if d == dev:
            return name
    want = "802-11-wireless" if dev.startswith("wl") else "802-3-ethernet"
    for name, d, t in rows:
        if t == want:
            r2 = _nm("-t", "-g", "connection.interface-name", "con", "show", name)
            if r2.stdout.strip() in ("", dev):
                return name
    return ""


def con_ipv4(name):
    if not name:
        return {}
    r = _nm("-t", "-f", "ipv4.method,ipv4.addresses,ipv4.gateway,ipv4.dns,connection.autoconnect,802-11-wireless.ssid",
            "con", "show", name)
    out = {}
    for line in r.stdout.splitlines():
        k, _, v = line.partition(":")
        out[k] = v.replace("\\:", ":")
    return {"method": out.get("ipv4.method", ""), "addresses": out.get("ipv4.addresses", ""),
            "gateway": out.get("ipv4.gateway", ""), "dns": out.get("ipv4.dns", ""),
            "autoconnect": out.get("connection.autoconnect", "") == "yes",
            "ssid": out.get("802-11-wireless.ssid", "")}


def physical(dev):
    """実物の部品につながっているアダプターか(USB の LAN・仮想マシンの NIC を含む)。
    Docker の veth・ブリッジ・VPN 用の tap など、ソフトだけで作られたものは device を持たない。"""
    root = os.environ.get("VFSE_SYS_NET", "/sys/class/net")
    return os.path.exists(os.path.join(root, dev, "device"))


def devices():
    r = _nm("-t", "-f", "DEVICE,TYPE,STATE,CONNECTION", "dev")
    out = []
    for line in r.stdout.splitlines():
        dev, typ, state, con = (_split(line) + ["", "", "", ""])[:4]
        if typ not in ("ethernet", "wifi"):
            continue
        if not physical(dev):
            continue      # Docker の veth やブリッジなどの仮想のもの。出しても意味がなく、止めると困る
        d = _nm("-t", "-f", "GENERAL.HWADDR,IP4.ADDRESS,IP4.GATEWAY,IP4.DNS", "dev", "show", dev)
        info = {"addr": [], "dns": []}
        for x in d.stdout.splitlines():
            k, _, v = x.partition(":")
            v = v.replace("\\:", ":")
            if k.startswith("IP4.ADDRESS"):
                info["addr"].append(v)
            elif k.startswith("IP4.DNS"):
                info["dns"].append(v)
            elif k == "IP4.GATEWAY":
                info["gateway"] = v
            elif k == "GENERAL.HWADDR":
                info["mac"] = v
        name = con if con and con != "--" else con_for(dev)
        out.append({"device": dev, "type": typ, "state": state.split(" ")[0], "connection": name,
                    "mac": info.get("mac", ""), "addresses": info["addr"], "gateway": info.get("gateway", ""),
                    "dns_now": info["dns"], "config": con_ipv4(name),
                    "managed_auto": subprocess.run(["nmcli", "-t", "-g", "GENERAL.AUTOCONNECT", "dev", "show", dev],
                                                   capture_output=True, text=True).stdout.strip() != "no"})
    return out


def wifi_scan():
    r = _nm("-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY,CHAN", "dev", "wifi", "list", "--rescan", "auto", timeout=40)
    seen = {}
    for line in r.stdout.splitlines():
        inuse, ssid, sig, sec, chan = (_split(line) + [""] * 5)[:5]
        if not ssid:
            continue
        cur = seen.get(ssid)
        s = int(sig or 0)
        if cur is None or s > cur["signal"]:
            seen[ssid] = {"ssid": ssid, "signal": s, "security": sec, "channel": chan, "in_use": inuse == "*"}
    return sorted(seen.values(), key=lambda x: -x["signal"])


def device_of_client(ip):
    """ブラウザからの通信がどのアダプターを通っているか。"""
    r = subprocess.run(["ip", "route", "get", ip], capture_output=True, text=True)
    m = re.search(r"\bdev (\S+)", r.stdout)
    return m.group(1) if m else ""


# ---------- 変更(元に戻す仕組みつき) ----------
def _save_backup(entries):
    """元に戻す先を保存する。確定前に続けて変更したときは、最初の状態を残す(足りない分だけ足す)。"""
    old = []
    if os.path.exists(BACKUP):
        try:
            with open(BACKUP, encoding="utf-8") as f:
                old = json.load(f)
        except (OSError, ValueError):
            old = []
    have = {(e.get("connection"), e.get("delete")) for e in old}
    merged = old + [e for e in entries if (e.get("connection"), e.get("delete")) not in have]
    C.write_private(BACKUP, json.dumps(merged, ensure_ascii=False))


def _schedule_rollback():
    subprocess.run(["systemctl", "stop", ROLLBACK_UNIT + ".timer"], capture_output=True)
    subprocess.run(["systemctl", "reset-failed", ROLLBACK_UNIT + ".service"], capture_output=True)
    subprocess.run(["systemd-run", "--unit=" + ROLLBACK_UNIT, "--on-active=%ds" % ROLLBACK_SEC,
                    "/usr/local/sbin/vfse", "net-rollback"], capture_output=True)


def _later(*cmd, sec=2):
    """返事をブラウザに返してから実行する(つながりが切れても返事は届くように)。"""
    subprocess.run(["systemd-run", "--on-active=%ds" % sec, "--collect", *cmd], capture_output=True)


def pending():
    return os.path.exists(BACKUP)


def pending_left():
    """確定待ちなら、元に戻るまでの残り秒数(待っていなければ 0)。"""
    try:
        import time
        left = int(ROLLBACK_SEC - (time.time() - os.path.getmtime(BACKUP)))
    except OSError:
        return 0
    return max(left, 1)


def confirm():
    subprocess.run(["systemctl", "stop", ROLLBACK_UNIT + ".timer"], capture_output=True)
    try:
        os.unlink(BACKUP)
    except FileNotFoundError:
        pass


def rollback():
    """保存しておいた設定に戻す(vfse net-rollback。タイマーから呼ばれる)。"""
    try:
        with open(BACKUP, encoding="utf-8") as f:
            entries = json.load(f)
    except (OSError, ValueError):
        return False
    for e in entries:
        if e.get("delete"):
            _nm("con", "delete", e["delete"])
            continue
        name = e["connection"]
        if e.get("ipv4"):
            v = e["ipv4"]
            if v.get("method") == "manual":
                _nm("con", "modify", name, "ipv4.method", "manual", "ipv4.addresses", v.get("addresses", ""),
                    "ipv4.gateway", v.get("gateway", ""), "ipv4.dns", v.get("dns", ""))
            else:
                _nm("con", "modify", name, "ipv4.method", "auto", "ipv4.addresses", "", "ipv4.gateway", "",
                    "ipv4.dns", v.get("dns", ""))
        if "autoconnect" in e:
            _nm("con", "modify", name, "connection.autoconnect", "yes" if e["autoconnect"] else "no")
        if e.get("was_active", True):
            _nm("con", "up", name, timeout=60)
    try:
        os.unlink(BACKUP)
    except FileNotFoundError:
        pass
    C.update_status(net_rollback=True)
    return True


def _validate_ipv4(addr, prefix, gw, dns):
    try:
        ip = ipaddress.ip_address(addr)
        net = ipaddress.ip_network("%s/%s" % (addr, int(prefix)), strict=False)
        g = ipaddress.ip_address(gw)
    except (ValueError, TypeError):
        raise ValueError("bad_ip")
    if ip.version != 4 or g not in net or ip == g or ip in (net.network_address, net.broadcast_address):
        raise ValueError("bad_ip")
    for d in dns:
        ipaddress.ip_address(d)


def set_ipv4(dev, method, addr="", prefix=24, gw="", dns=None):
    """DHCP / 固定 IP にする。2 分以内に確定しなければ元に戻る。戻り値: 新しいアドレス(固定のとき)"""
    name = con_for(dev)
    if not name:
        raise ValueError("no_connection")
    dns = [d for d in (dns or []) if d]
    entry = {"connection": name, "ipv4": con_ipv4(name), "was_active": True}
    if method == "manual":
        _validate_ipv4(addr, prefix, gw, dns)
    _save_backup([entry])
    if method == "manual":
        _nm("con", "modify", name, "ipv4.method", "manual", "ipv4.addresses", "%s/%d" % (addr, int(prefix)),
            "ipv4.gateway", gw, "ipv4.dns", ",".join(dns) or gw, "ipv4.ignore-auto-dns", "yes")
    else:
        _nm("con", "modify", name, "ipv4.method", "auto", "ipv4.addresses", "", "ipv4.gateway", "",
            "ipv4.dns", ",".join(dns), "ipv4.ignore-auto-dns", "yes" if dns else "no")
    _schedule_rollback()
    _later("nmcli", "con", "up", name)
    return addr if method == "manual" else ""


def set_enabled(dev, on):
    """アダプターを使う/使わない。"""
    name = con_for(dev)
    if not name:
        raise ValueError("no_connection")
    _save_backup([{"connection": name, "autoconnect": con_ipv4(name).get("autoconnect", True),
                   "was_active": any(d["device"] == dev and d["state"] == "connected" for d in devices())}])
    _schedule_rollback()
    _nm("con", "modify", name, "connection.autoconnect", "yes" if on else "no")
    _later("nmcli", "con", "up" if on else "down", name)


def wifi_connect(ssid, password):
    """Wi-Fi の接続先を変える。2 分以内に確定しなければ、前の接続に戻して新しい設定を消す。"""
    if not ssid or len(ssid) > 32:
        raise ValueError("bad_ssid")
    if password and not (8 <= len(password) <= 63):
        raise ValueError("bad_wifi_password")
    prev = con_for("wlan0")
    name = "vfse-wifi"
    entries = [{"connection": prev, "ipv4": con_ipv4(prev), "was_active": True}] if prev and prev != name else []
    entries.append({"delete": name})
    _save_backup(entries)
    _schedule_rollback()
    _nm("con", "delete", name)
    args = ["con", "add", "type", "wifi", "ifname", "wlan0", "con-name", name, "ssid", ssid,
            "connection.autoconnect", "yes", "connection.autoconnect-priority", "10"]
    if password:
        args += ["wifi-sec.key-mgmt", "wpa-psk", "wifi-sec.psk", password]
    r = _nm(*args)
    if r.returncode != 0:
        return False, (r.stderr or r.stdout).strip()[-300:]
    _later("nmcli", "con", "up", name)
    return True, ""
