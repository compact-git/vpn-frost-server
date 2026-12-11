"""LAN の DHCP サーバー(ふつうはルーター)が配っている DNS を調べる。

VPN の端末に配る DNS の初期値に使う。
1. このサーバーが DHCP でアドレスをもらっていれば、そのとき受け取った DNS を使う
2. 固定 IP のときは、DHCP サーバーに「設定だけ教えて」と問い合わせる(DHCPINFORM。アドレスはもらわない)
3. どちらも分からなければ、ルーター(ゲートウェイ)のアドレスを使う
"""
import ipaddress
import os
import random
import re
import select
import socket
import struct
import subprocess
import time

_cache = {"time": 0, "value": None}


def _ok(ip):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return a.version == 4 and not (a.is_loopback or a.is_unspecified or a.is_multicast)


def default_route():
    """(アダプター, ゲートウェイ, このサーバーのアドレス)"""
    r = subprocess.run(["ip", "-4", "route", "get", "1.1.1.1"], capture_output=True, text=True)
    dev = re.search(r"\bdev (\S+)", r.stdout)
    via = re.search(r"\bvia (\S+)", r.stdout)
    src = re.search(r"\bsrc (\S+)", r.stdout)
    return (dev.group(1) if dev else "", via.group(1) if via else "", src.group(1) if src else "")


def _mac(dev):
    try:
        with open("/sys/class/net/%s/address" % dev, encoding="ascii") as f:
            return bytes.fromhex(f.read().strip().replace(":", ""))
    except (OSError, ValueError):
        return b"\0" * 6


def from_lease(dev):
    """NetworkManager が DHCP で受け取った DNS(DHCP で動いていなければ空)。"""
    try:
        r = subprocess.run(["nmcli", "-t", "-g", "DHCP4.OPTION", "dev", "show", dev],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return []
    for item in re.split(r"\s*\|\s*|\n", r.stdout):
        k, _, v = item.partition("=")
        if k.strip() == "domain_name_servers":
            return [x for x in v.split() if _ok(x)]
    return []


def _inform_packet(xid, mac, ciaddr):
    pkt = struct.pack("!BBBBIHH4s4s4s4s16s64s128s",
                      1, 1, 6, 0, xid, 0, 0x8000, socket.inet_aton(ciaddr), b"\0" * 4, b"\0" * 4, b"\0" * 4,
                      mac + b"\0" * 10, b"\0" * 64, b"\0" * 128)
    pkt += b"\x63\x82\x53\x63"           # magic cookie
    pkt += b"\x35\x01\x08"               # DHCPINFORM
    pkt += b"\x37\x02\x06\x03"           # 欲しいもの: DNS, ルーター
    pkt += b"\xff"
    return pkt


def _parse_dns(data, xid):
    if len(data) < 240 or struct.unpack("!I", data[4:8])[0] != xid or data[236:240] != b"\x63\x82\x53\x63":
        return None
    i = 240
    while i < len(data):
        code = data[i]
        if code == 255:
            break
        if code == 0:
            i += 1
            continue
        ln = data[i + 1]
        val = data[i + 2:i + 2 + ln]
        if code == 6:
            return [socket.inet_ntoa(val[j:j + 4]) for j in range(0, len(val) - 3, 4)]
        i += 2 + ln
    return []


def inform(dev, src, timeout=3.0):
    """DHCPINFORM で DHCP サーバーに DNS を問い合わせる(固定 IP のとき)。"""
    if not dev or not src:
        return []
    xid = random.getrandbits(32)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        try:
            s.setsockopt(socket.SOL_SOCKET, 25, dev.encode() + b"\0")  # SO_BINDTODEVICE
        except OSError:
            pass
        s.bind(("", 68))
        s.sendto(_inform_packet(xid, _mac(dev), src), ("255.255.255.255", 67))
        end = time.time() + timeout
        while time.time() < end:
            r, _, _ = select.select([s], [], [], max(0.0, end - time.time()))
            if not r:
                break
            data, _addr = s.recvfrom(2048)
            got = _parse_dns(data, xid)
            if got is not None:
                return [x for x in got if _ok(x)]
    except OSError:
        return []
    finally:
        s.close()
    return []


def lookup(use_cache=True):
    """DHCP サーバーが配っている DNS のリスト。分からなければゲートウェイ。"""
    if use_cache and _cache["value"] is not None and time.time() - _cache["time"] < 600:
        return _cache["value"]
    dev, gw, src = default_route()
    dns = from_lease(dev) if dev else []
    if not dns and os.geteuid() == 0:
        dns = inform(dev, src)
    if not dns and _ok(gw):
        dns = [gw]
    _cache.update(time=time.time(), value=dns)
    return dns
