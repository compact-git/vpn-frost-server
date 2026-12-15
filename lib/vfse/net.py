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


def ike_lan(cfg):
    """IKEv2 の端末を LAN と同じネットワークに置くか(strongSwan の farp が、端末の代わりに ARP に答える)。"""
    return bool(cfg.get("ike_lan")) and bool(cfg.get("pool_start")) and bool(cfg.get("pool_end"))


def ike_set(cfg):
    """nftables で IKEv2 の端末を表す書き方(LAN に置くときは、振る範囲だけ)。"""
    if ike_lan(cfg):
        return "%s-%s" % (cfg["pool_start"], cfg["pool_end"])
    return cfg["pool"]


MSS_DEFAULT, MSS_MIN, MSS_MAX = 1300, 1200, 1460


def mss_value(cfg):
    try:
        v = int(cfg.get("mss") or MSS_DEFAULT)
    except (TypeError, ValueError):
        v = MSS_DEFAULT
    return v if MSS_MIN <= v <= MSS_MAX else MSS_DEFAULT


def render_nft(cfg):
    mss = mss_value(cfg)
    pool = ike_set(cfg)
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
        "        # IPsec の中で大きなパケットが分割されないよう、TCP の MSS を上限までに抑える",
        "        # (PPPoE などの回線でも収まる値。もともと小さいときは大きくしない)",
        "        ip saddr %s tcp flags syn / syn,rst tcp option maxseg size > %d tcp option maxseg size set %d" % (nets_s, mss, mss),
        "        ip daddr %s tcp flags syn / syn,rst tcp option maxseg size > %d tcp option maxseg size set %d" % (nets_s, mss, mss),
        "        ip saddr %s accept" % nets_s,
        "        ip daddr %s ct state established,related accept" % nets_s,
        "    }",
        "    # このサーバー自身(管理画面・同じ機械のほかのサービス)とのやり取りも、同じ上限にする",
        "    chain input {",
        "        type filter hook input priority -10; policy accept;",
        "        ip saddr %s tcp flags syn / syn,rst tcp option maxseg size > %d tcp option maxseg size set %d" % (nets_s, mss, mss),
        "    }",
        "    chain output {",
        "        type filter hook output priority -10; policy accept;",
        "        ip daddr %s tcp flags syn / syn,rst tcp option maxseg size > %d tcp option maxseg size set %d" % (nets_s, mss, mss),
        "    }",
        "    chain postrouting {",
        "        type nat hook postrouting priority 100; policy accept;",
    ]
    if tap:
        # pool <-> SoftEther の端末 はそのまま(変換しない)
        lines.append('        oifname "%s" ip saddr %s return' % (tap, nets_s))
    if ike_lan(cfg):
        # LAN に置いた IKEv2 の端末と LAN の機器は、アドレスを変えずにそのままやり取りする
        lines.append("        ip saddr %s ip daddr %s return" % (pool, cfg["pool"]))
    lines += [
        "        ip saddr %s ip daddr %s return" % (pool, pool),
        "        ip saddr %s masquerade" % nets_s,
        "    }",
        "}",
        "",
    ]
    return "\n".join(lines)


def dhcp_on(cfg):
    """仮想 DHCP(SoftEther の方式の端末にアドレスを配る)を動かすか。"""
    return cfg["mode"] == "new" and bool(cfg.get("tap")) and cfg.get("dhcp_enabled", True)


def dhcp_range(cfg):
    """配る範囲(始まり・終わり)。決めていなければ、ネットワークの 10 番目から最後まで。"""
    net = ipaddress.ip_network(cfg["tap_subnet"])
    hosts = list(net.hosts())
    start = cfg.get("dhcp_start") or str(hosts[min(9, len(hosts) - 1)])
    end = cfg.get("dhcp_end") or str(hosts[-1])
    return start, end


def lease_file():
    """DHCP の貸し出しの記録の置き場所。SELinux が有効な OS(Fedora など)では、dnsmasq が書ける場所にする。"""
    try:
        with open("/sys/fs/selinux/enforce", encoding="ascii") as f:
            enforcing = f.read().strip() == "1"
    except OSError:
        enforcing = False
    if enforcing and os.path.isdir("/var/lib/dnsmasq"):
        return "/var/lib/dnsmasq/vfse.leases"
    return os.path.join(C.STATE_DIR, "dnsmasq.leases")


def render_dnsmasq(cfg):
    gw, _ = tap_gateway(cfg)
    net = ipaddress.ip_network(cfg["tap_subnet"])
    start, end = dhcp_range(cfg)
    lease = int(cfg.get("dhcp_lease_hours") or 12)
    dns = ",".join(cfg.get("dns") or [gw])
    return "\n".join([
        "# VPN Frost SE(SoftEther の端末に配るアドレス)",
        "port=0",                         # DNS サーバーとしては動かさない(ほかの DNS と重ならないように)
        "interface=%s" % tap_if(cfg),
        "bind-interfaces",
        "dhcp-authoritative",
        "dhcp-range=%s,%s,%s,%dh" % (start, end, net.netmask, lease),
        "dhcp-option=option:router,%s" % gw,
        "dhcp-option=option:dns-server,%s" % dns,
        "dhcp-leasefile=%s" % lease_file(),
        "",
    ])


def write_all(cfg):
    sysctl = "# VPN Frost SE\nnet.ipv4.ip_forward = 1\n"
    if ike_lan(cfg):
        # LAN の中で折り返して届けるので、「直接送って」という知らせ(ICMP リダイレクト)は出さない
        sysctl += "net.ipv4.conf.all.send_redirects = 0\nnet.ipv4.conf.default.send_redirects = 0\n"
    C.write_if_changed(SYSCTL_FILE, sysctl, 0o644)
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
    if ike_lan(cfg):
        subprocess.run(["sysctl", "-q", "-w", "net.ipv4.conf.all.send_redirects=0"], capture_output=True)
        dev = wan_if(cfg)
        if dev:
            subprocess.run(["sysctl", "-q", "-w", "net.ipv4.conf.%s.send_redirects=0" % dev], capture_output=True)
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
        # 範囲を変えたときは、前のアドレスを外してから付け直す
        subprocess.run(["ip", "-4", "addr", "flush", "dev", tap], capture_output=True)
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


# ---------- VPN の端末のアドレスの範囲(重なりの確認と提案) ----------
CANDIDATES = ["10.210.0.0/24", "10.211.0.0/24", "10.212.0.0/24", "10.213.0.0/24", "10.214.0.0/24",
              "10.215.0.0/24", "172.30.210.0/24", "172.30.211.0/24", "192.168.210.0/24", "192.168.211.0/24"]


def used_networks(cfg=None):
    """このサーバーが知っているネットワーク(LAN・Wi-Fi・ほかの経路)。VPN の端末用の範囲は除く。"""
    mine = set()
    if cfg:
        mine.add(cfg.get("pool", ""))
        if cfg.get("tap_subnet"):
            mine.add(cfg["tap_subnet"])
    tap = tap_if(cfg) if cfg else ""
    out = []
    r = subprocess.run(["ip", "-4", "-o", "addr", "show"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) < 4 or parts[1] in ("lo", tap):
            continue
        try:
            n = ipaddress.ip_interface(parts[3]).network
        except ValueError:
            continue
        if str(n) not in mine and not n.is_loopback:
            out.append(str(n))
    r = subprocess.run(["ip", "-4", "route", "show"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        dst = line.split()[0] if line.split() else ""
        if dst in ("default", "") or (tap and (" dev %s " % tap) in line + " "):
            continue
        try:
            n = ipaddress.ip_network(dst if "/" in dst else dst + "/32", strict=False)
        except ValueError:
            continue
        if str(n) not in mine and str(n) not in out and n.prefixlen < 32:
            out.append(str(n))
    return out


def overlaps(net, others):
    a = ipaddress.ip_network(net, strict=False)
    return [o for o in others if a.overlaps(ipaddress.ip_network(o, strict=False))]


def suggest(cfg=None, count=2):
    """重ならない範囲を提案する(SoftEther の方式用、IKEv2 用の順)。"""
    used = used_networks(cfg)
    out = []
    for c in CANDIDATES:
        if not overlaps(c, used + out):
            out.append(c)
        if len(out) == count:
            break
    return out


def check_pool_range(pool, start, end):
    """IKEv2 の端末に渡す範囲の始まり・終わり(どちらも空なら範囲全部)。"""
    if not start and not end:
        return None
    try:
        p = ipaddress.ip_network(pool, strict=True)
        a, b = ipaddress.ip_address(start), ipaddress.ip_address(end)
    except ValueError:
        return "bad_pool_range"
    if a not in p or b not in p or a > b or a == p.network_address or b == p.broadcast_address:
        return "bad_pool_range"
    return None


def lan_network():
    """このサーバーが外へ出るときに使う LAN のネットワーク(例: 192.168.16.0/24)と、このサーバーのアドレス。"""
    dev = wan_if({})
    r = subprocess.run(["ip", "-4", "-o", "addr", "show", "dev", dev], capture_output=True, text=True) if dev else None
    for line in (r.stdout.splitlines() if r else []):
        parts = line.split()
        if len(parts) >= 4:
            try:
                i = ipaddress.ip_interface(parts[3])
                return str(i.network), str(i.ip)
            except ValueError:
                continue
    return "", ""


def suggest_lan_range(lan, me=""):
    """LAN に置くとき、IKEv2 の端末に振る範囲の提案(LAN の後ろのほうの 40 個。このサーバー自身は外す)。"""
    try:
        n = ipaddress.ip_network(lan)
    except ValueError:
        return "", ""
    hosts = list(n.hosts())
    if len(hosts) < 60:
        return "", ""
    end = len(hosts) - 15          # 最後のほう(ルーターなどがよく使う .254 付近)を少し空ける
    start = end - 39
    rng = hosts[start:end + 1]
    if me and ipaddress.ip_address(me) in rng:
        start, end = start - 50, end - 50
        rng = hosts[start:end + 1]
    return str(rng[0]), str(rng[-1])


def check_lan_range(lan, start, end, me=""):
    try:
        n = ipaddress.ip_network(lan)
        a, b = ipaddress.ip_address(start), ipaddress.ip_address(end)
    except ValueError:
        return "bad_pool_range"
    if a not in n or b not in n or a > b or a == n.network_address or b == n.broadcast_address:
        return "bad_pool_range"
    if me and a <= ipaddress.ip_address(me) <= b:
        return "pool_has_server"
    return None


def check_ranges(pool, tap_subnet, dhcp_start, dhcp_end, used, pool_on_lan=False):
    """範囲が正しいか確かめる。問題があれば理由の文字列、なければ None。

    pool_on_lan: IKEv2 の端末を LAN に置くとき(pool は LAN そのものなので、LAN との重なりは確かめない)。
    """
    try:
        p = ipaddress.ip_network(pool, strict=True)
        t = ipaddress.ip_network(tap_subnet, strict=True) if tap_subnet else None
    except ValueError:
        return "bad_range"
    for n in ([] if pool_on_lan else [p]) + ([t] if t else []):
        if n.version != 4 or not n.is_private or n.prefixlen > 29 or n.prefixlen < 16:
            return "bad_range"
    if t and p.overlaps(t):
        return "range_overlap_self"
    for n in ([] if pool_on_lan else [p]) + ([t] if t else []):
        if overlaps(str(n), used):
            return "range_overlap_lan:" + ",".join(overlaps(str(n), used))
    if t and (dhcp_start or dhcp_end):
        try:
            a, b = ipaddress.ip_address(dhcp_start), ipaddress.ip_address(dhcp_end)
        except ValueError:
            return "bad_dhcp_range"
        gw = next(t.hosts())
        if a not in t or b not in t or a > b or a == gw or b == gw or (a <= gw <= b) \
                or a == t.network_address or b == t.broadcast_address:
            return "bad_dhcp_range"
    return None
