"""ネットワーク(転送・NAT・tap・DHCP)。

- IKEv2 の端末(pool)と SoftEther の端末(tap_vfse の先)は、このサーバーが経路をつなぐ
- インターネットや LAN へ出るときは、このサーバーのアドレスに変換(NAT)する
"""
import ipaddress
import os
import subprocess
import time

from . import config as C

NFT_FILE = os.path.join(C.ETC_DIR, "nftables.conf")
DNSMASQ_FILE = os.path.join(C.ETC_DIR, "dnsmasq.conf")
SYSCTL_FILE = "/etc/sysctl.d/90-vpn-frost-se.conf"


def tap_if(cfg):
    return ("tap_" + cfg["tap"]) if cfg.get("tap") else ""


def wan_if(cfg):
    if cfg.get("wan_if"):
        return cfg["wan_if"]
    r = subprocess.run(["ip", "-o", "route", "show", "default"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        parts = line.split()
        if "dev" in parts:
            return parts[parts.index("dev") + 1]
    return ""


def tap_gateway(cfg):
    net = ipaddress.ip_network(cfg["tap_subnet"])
    return str(next(net.hosts())), net.prefixlen


def render_nft(cfg):
    pool = cfg["pool"]
    tap = tap_if(cfg)
    nets = [pool] + ([cfg["tap_subnet"]] if tap and cfg["mode"] == "new" else [])
    nets_s = "{ %s }" % ", ".join(nets)
    lines = [
        "# VPN Frost SE(自動で作られるファイルです)",
        "table inet vfse",
        "delete table inet vfse",
        "table inet vfse {",
        "    chain forward {",
        "        type filter hook forward priority -10; policy accept;",
        "        # IPsec の中で大きなパケットが詰まらないよう、TCP の MSS を小さくする",
        "        ip saddr %s tcp flags syn / syn,rst tcp option maxseg size set 1360" % nets_s,
        "        ip daddr %s tcp flags syn / syn,rst tcp option maxseg size set 1360" % nets_s,
        "        ip saddr %s accept" % nets_s,
        "        ip daddr %s ct state established,related accept" % nets_s,
        "    }",
        "    chain postrouting {",
        "        type nat hook postrouting priority 100; policy accept;",
    ]
    if tap:
        # pool <-> SoftEther の端末 はそのまま(変換しない)
        lines.append('        oifname "%s" ip saddr %s return' % (tap, nets_s))
    lines += [
        "        ip saddr %s ip daddr %s return" % (pool, pool),
        "        ip saddr %s masquerade" % nets_s,
        "    }",
        "}",
        "",
    ]
    return "\n".join(lines)


def render_dnsmasq(cfg):
    gw, _ = tap_gateway(cfg)
    net = ipaddress.ip_network(cfg["tap_subnet"])
    hosts = list(net.hosts())
    start, end = hosts[min(9, len(hosts) - 1)], hosts[-1]
    dns = ",".join(cfg.get("dns") or [gw])
    return "\n".join([
        "# VPN Frost SE(SoftEther の端末に配るアドレス)",
        "port=0",                         # DNS サーバーとしては動かさない(ほかの DNS と重ならないように)
        "interface=%s" % tap_if(cfg),
        "bind-interfaces",
        "dhcp-authoritative",
        "dhcp-range=%s,%s,%s,12h" % (start, end, net.netmask),
        "dhcp-option=option:router,%s" % gw,
        "dhcp-option=option:dns-server,%s" % dns,
        "dhcp-leasefile=%s" % os.path.join(C.STATE_DIR, "dnsmasq.leases"),
        "",
    ])


def write_all(cfg):
    C.write_if_changed(SYSCTL_FILE, "# VPN Frost SE\nnet.ipv4.ip_forward = 1\n", 0o644)
    C.write_if_changed(NFT_FILE, render_nft(cfg), 0o600)
    if cfg["mode"] == "new" and cfg.get("tap"):
        C.write_if_changed(DNSMASQ_FILE, render_dnsmasq(cfg), 0o644)


def tap_ready(cfg):
    tap = tap_if(cfg)
    return bool(tap) and os.path.exists("/sys/class/net/" + tap)


def up(cfg, wait=30):
    """転送と NAT を有効にし、tap にアドレスを付ける。起動時と、監視で外れていたときに呼ぶ。"""
    write_all(cfg)
    subprocess.run(["sysctl", "-q", "-w", "net.ipv4.ip_forward=1"], capture_output=True)
    subprocess.run(["nft", "-f", NFT_FILE], capture_output=True)
    if not (cfg["mode"] == "new" and cfg.get("tap")):
        return True
    tap = tap_if(cfg)
    for _ in range(wait):
        if tap_ready(cfg):
            break
        time.sleep(1)
    else:
        return False
    gw, plen = tap_gateway(cfg)
    have = subprocess.run(["ip", "-o", "-4", "addr", "show", "dev", tap], capture_output=True, text=True).stdout
    if "%s/%d" % (gw, plen) not in have:
        subprocess.run(["ip", "addr", "add", "%s/%d" % (gw, plen), "dev", tap], capture_output=True)
    subprocess.run(["ip", "link", "set", tap, "up"], capture_output=True)
    return True


def tap_ok(cfg):
    if not (cfg["mode"] == "new" and cfg.get("tap")):
        return True
    if not tap_ready(cfg):
        return False
    gw, plen = tap_gateway(cfg)
    have = subprocess.run(["ip", "-o", "-4", "addr", "show", "dev", tap_if(cfg)], capture_output=True, text=True).stdout
    return "%s/%d" % (gw, plen) in have
