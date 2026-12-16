"""ルーターに自動で頼む(UPnP のポート転送)と、回線の種類の判別、IPv6 での受け入れ。

- UPnP: LAN の中でルーター(インターネット ゲートウェイ)を探し、決まったポートをこのサーバーへ転送するよう頼む。
  ボタンを押したときだけ動く(勝手には頼まない)。頼んだものは記録し、「取り消す」で消せる
- 回線の判別: インターネットから見えるこの家の IPv4 と、ルーターが持っている IPv4 を比べて、
  そのまま受け付けられる回線か、DS-Lite・CGNAT などで受け付けられない回線かを見分ける
- IPv6: この家に IPv6 があれば、IPv6 でも受け付けられる(MyDNS に IPv6 も通知する)
"""
import ipaddress
import re
import socket
import subprocess
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from . import config as C
from . import net
from . import softether as S
from . import vpnmode

SSDP = ("239.255.255.250", 1900)
TARGETS = ("urn:schemas-upnp-org:device:InternetGatewayDevice:2", "urn:schemas-upnp-org:device:InternetGatewayDevice:1")
SERVICES = ("urn:schemas-upnp-org:service:WANIPConnection:2", "urn:schemas-upnp-org:service:WANIPConnection:1",
            "urn:schemas-upnp-org:service:WANPPPConnection:1")
DESC = "VPN Frost SE"


class UPnPError(Exception):
    pass


# ---------- ルーターを探す ----------
def discover(timeout=3.0):
    """ルーターの説明書(XML)の場所を探す。"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    s.settimeout(timeout)
    try:
        for st in TARGETS:
            msg = ("M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\n"
                   "MX: 2\r\nST: %s\r\n\r\n" % st).encode()
            s.sendto(msg, SSDP)
        end = time.time() + timeout
        while time.time() < end:
            try:
                data, _ = s.recvfrom(4096)
            except socket.timeout:
                break
            m = re.search(rb"(?im)^location:\s*(\S+)", data)
            if m:
                return m.group(1).decode()
    finally:
        s.close()
    return ""


def _service(location):
    with urllib.request.urlopen(location, timeout=5) as r:
        xml = r.read()
    root = ET.fromstring(xml)
    ns = {"d": "urn:schemas-upnp-org:device-1-0"}
    base = root.findtext("d:URLBase", default="", namespaces=ns) or location
    for svc in root.iter("{urn:schemas-upnp-org:device-1-0}service"):
        st = svc.findtext("d:serviceType", default="", namespaces=ns)
        if st in SERVICES:
            ctl = svc.findtext("d:controlURL", default="", namespaces=ns)
            return st, urllib.parse.urljoin(base, ctl)
    raise UPnPError("no_wan_service")


def _soap(st, url, action, args=None):
    body = "".join("<%s>%s</%s>" % (k, v, k) for k, v in (args or {}).items())
    env = ('<?xml version="1.0"?><s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
           's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body>'
           '<u:%s xmlns:u="%s">%s</u:%s></s:Body></s:Envelope>' % (action, st, body, action)).encode()
    req = urllib.request.Request(url, data=env, headers={
        "Content-Type": 'text/xml; charset="utf-8"', "SOAPAction": '"%s#%s"' % (st, action)})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", "replace")
        code = re.search(r"<errorCode>(\d+)</errorCode>", txt)
        desc = re.search(r"<errorDescription>([^<]*)</errorDescription>", txt)
        raise UPnPError("%s %s" % (code.group(1) if code else e.code, desc.group(1) if desc else ""))
    except (urllib.error.URLError, OSError) as e:
        raise UPnPError("connect: %s" % e)


def gateway():
    loc = discover()
    if not loc:
        raise UPnPError("not_found")
    st, url = _service(loc)
    return {"location": loc, "service": st, "control": url,
            "router": urllib.parse.urlparse(loc).hostname or ""}


def external_ip(gw):
    txt = _soap(gw["service"], gw["control"], "GetExternalIPAddress")
    m = re.search(r"<NewExternalIPAddress>([^<]*)</NewExternalIPAddress>", txt)
    return m.group(1) if m else ""


# ---------- 転送するポート ----------
def needed_ports(cfg):
    """ルーターに頼むポート(使っている方式に合わせて)。SoftEther の管理の入口にもなる 992・5555 などは頼まない。"""
    v = vpnmode.get(cfg)
    out = []
    if v["mode"] == "ikev2" or v.get("l2tp") or v.get("etherip"):
        out += [("UDP", 500, "IKE"), ("UDP", 4500, "IPsec NAT-T")]
    if v.get("openvpn"):
        for p in (v.get("openvpn_ports") or "1194").split(","):
            if p.strip().isdigit():
                out.append(("UDP", int(p), "OpenVPN"))
    if v.get("sstp"):
        try:
            if 443 in S.SoftEther(cfg["admin_password"], cfg["rpc_port"]).listeners():
                out.append(("TCP", 443, "MS-SSTP"))
        except S.SoftEtherError:
            pass
    if cfg.get("cert_mode") == "letsencrypt" and _le_http(cfg):
        out.append(("TCP", 80, "Let's Encrypt"))
    return out


def add_all(cfg):
    gw = gateway()
    _lan, me = net.lan_network()
    results = []
    for proto, port, label in needed_ports(cfg):
        try:
            _soap(gw["service"], gw["control"], "AddPortMapping", {
                "NewRemoteHost": "", "NewExternalPort": port, "NewProtocol": proto, "NewInternalPort": port,
                "NewInternalClient": me, "NewEnabled": 1, "NewPortMappingDescription": "%s %s" % (DESC, label),
                "NewLeaseDuration": 0})
            results.append({"proto": proto, "port": port, "label": label, "ok": True})
        except UPnPError as e:
            results.append({"proto": proto, "port": port, "label": label, "ok": False, "error": str(e)})
    C.update_status(upnp={"time": time.time(), "router": gw["router"], "to": me,
                          "mappings": [r for r in results if r["ok"]], "results": results})
    return {"router": gw["router"], "to": me, "results": results}


def remove_all():
    st = C.load_status().get("upnp") or {}
    maps = st.get("mappings") or []
    if not maps:
        return {"removed": 0}
    gw = gateway()
    n = 0
    for m in maps:
        try:
            _soap(gw["service"], gw["control"], "DeletePortMapping",
                  {"NewRemoteHost": "", "NewExternalPort": m["port"], "NewProtocol": m["proto"]})
            n += 1
        except UPnPError:
            pass
    C.update_status(upnp=None)
    return {"removed": n}


# ---------- 回線の判別 ----------
def _fetch(url, timeout=6):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.read().decode().strip()
    except Exception:  # noqa
        return ""


def server_ipv6():
    """このサーバーのグローバル IPv6(一時アドレスは除く)。"""
    r = subprocess.run(["ip", "-6", "-o", "addr", "show", "scope", "global"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if "temporary" in line or "deprecated" in line or "tentative" in line:
            continue
        m = re.search(r"inet6 ([0-9a-f:]+)/", line)
        if m:
            a = ipaddress.ip_address(m.group(1))
            if a.is_global:
                return str(a)
    return ""


def line_check():
    """回線の種類を見分ける。"""
    out = {"public_v4": _fetch("https://api.ipify.org"), "public_v6": _fetch("https://api6.ipify.org"),
           "server_v6": server_ipv6(), "router_v4": "", "upnp": False, "kind": "unknown"}
    try:
        gw = gateway()
        out["upnp"] = True
        out["router"] = gw["router"]
        out["router_v4"] = external_ip(gw)
    except (UPnPError, OSError, ET.ParseError):
        pass
    r = out["router_v4"]
    try:
        ra = ipaddress.ip_address(r) if r else None
    except ValueError:
        ra = None
    if not out["public_v4"]:
        out["kind"] = "no_v4"
    elif ra is None:
        out["kind"] = "unknown_router"          # ルーターに聞けない(UPnP なし)。外から見た IPv4 だけ分かる
    elif ra in ipaddress.ip_network("192.0.0.0/29"):
        out["kind"] = "dslite"                  # DS-Lite(transix など): IPv4 で受け付けられない
    elif ra in ipaddress.ip_network("100.64.0.0/10"):
        out["kind"] = "cgnat"                   # 回線事業者の NAT の内側: IPv4 で受け付けられない
    elif ra.is_private:
        out["kind"] = "double_nat"              # ルーターの外にもう 1 台ルーターがある
    elif str(ra) == out["public_v4"]:
        out["kind"] = "global"                  # そのまま受け付けられる(v6プラスなどではポートが限られることがある)
    else:
        out["kind"] = "mismatch"
    C.update_status(linecheck=dict(out, time=time.time()))
    return out


def _le_http(cfg):
    from . import dyndns
    return dyndns.le_challenge(cfg) == "http"


def set_ipv6(cfg, on):
    """IPv6 でも受け付ける: MyDNS に IPv6 も通知し、このサーバーの IPv6 アドレスが日々変わらないようにする。"""
    cfg["ipv6_in"] = bool(on)
    from . import dyndns
    d = dyndns.settings(cfg)
    if on and d["service"] in ("mydns", "duckdns", "cloudflare"):
        d["ipv6"] = True
        dyndns.apply_settings(cfg, d)
    C.save(cfg)
    if on:
        # 一時アドレス(プライバシー拡張)を使わない。MyDNS に通知したアドレスが変わらないように
        dev = net.wan_if(cfg)
        r = subprocess.run(["nmcli", "-t", "-f", "NAME,DEVICE", "con", "show", "--active"], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            name, _, d = line.rpartition(":")
            if d == dev and name:
                subprocess.run(["nmcli", "con", "modify", name.replace("\\:", ":"), "ipv6.ip6-privacy", "0"], capture_output=True)
    return {"ipv6_in": cfg["ipv6_in"], "server_v6": server_ipv6()}
