"""既存の SoftEther VPN の環境を読み取る(既存の SoftEther に追加するとき、何がどうなるかを説明するため)。"""
from . import net
from . import softether as S
from . import strongswan as W


def read(se):
    """SoftEther の様子をまとめる。読めないところは空のまま。"""
    out = {"hubs": [], "ipsec": {}, "openvpn": {}, "listeners": [], "ddns": "", "bridges": []}
    try:
        out["bridges"] = [{"hub": b.get("HubNameLB_str", ""), "device": b.get("DeviceName_str", ""),
                           "tap": bool(b.get("TapMode_bool"))} for b in se.bridges()]
    except S.SoftEtherError:
        pass
    try:
        hubs = se.hubs()
    except S.SoftEtherError:
        hubs = []
    for h in hubs:
        info = {"name": h, "users": 0, "password_users": 0, "other_auth": 0, "securenat": False,
                "bridges": [b["device"] for b in out["bridges"] if b["hub"] == h]}
        try:
            users = se.users(h)
            info["users"] = len(users)
            info["password_users"] = sum(1 for u in users if u.get("AuthType_u32") == 1 and W.USERNAME_RE.match(u.get("Name_str", "")))
            info["other_auth"] = sum(1 for u in users if u.get("AuthType_u32") != 1)
        except S.SoftEtherError:
            pass
        info["securenat"] = se.securenat(h)
        out["hubs"].append(info)
    try:
        ip = se.ipsec()
        out["ipsec"] = {"l2tp": bool(ip.get("L2TP_IPsec_bool")), "etherip": bool(ip.get("EtherIP_IPsec_bool")),
                        "l2tp_raw": bool(ip.get("L2TP_Raw_bool")), "default_hub": ip.get("L2TP_DefaultHub_str", ""),
                        "psk_default": ip.get("IPsec_Secret_str", "") == "vpn"}
    except S.SoftEtherError:
        pass
    try:
        ov = se.openvpn_sstp()
        out["openvpn"] = {"openvpn": bool(ov.get("EnableOpenVPN_bool")), "sstp": bool(ov.get("EnableSSTP_bool")),
                          "ports": ov.get("OpenVPNPortList_str", "")}
    except S.SoftEtherError:
        pass
    try:
        out["listeners"] = se.listeners()
    except S.SoftEtherError:
        pass
    try:
        out["ddns"] = (se.ddns().get("CurrentFqdn_str") or "").lower()
    except S.SoftEtherError:
        pass
    lan, me = net.lan_network()
    out["lan"] = {"network": lan, "me": me, "device": net.wan_if({})}
    return out


def lan_bridged(report, hub):
    """その仮想 HUB が、このサーバーの LAN のアダプターにブリッジされているか(L2TP の端末が LAN にいる形)。"""
    dev = report.get("lan", {}).get("device", "")
    for h in report.get("hubs", []):
        if h["name"] == hub:
            return bool(dev) and dev in h.get("bridges", [])
    return False


def explain(report, hub):
    """読み取った内容から、導入する人に伝えることを文章にする(日本語)。"""
    lines = []
    ip = report.get("ipsec", {})
    for h in report.get("hubs", []):
        tags = []
        if h["securenat"]:
            tags.append("SecureNAT")
        if h["bridges"]:
            tags.append("ブリッジ: " + ", ".join(h["bridges"]))
        lines.append("仮想 HUB「%s」: ユーザー %d 人%s" % (h["name"], h["users"], ("(" + " / ".join(tags) + ")") if tags else ""))
    cur = [n for n, on in (("L2TP/IPsec", ip.get("l2tp")), ("EtherIP / L2TPv3", ip.get("etherip")),
                          ("OpenVPN", report.get("openvpn", {}).get("openvpn")),
                          ("MS-SSTP", report.get("openvpn", {}).get("sstp"))) if on]
    lines.append("いま使っている方式: " + (", ".join(cur) if cur else "SoftEther のクライアントだけ"))
    if ip.get("l2tp") or ip.get("etherip"):
        lines.append("L2TP/IPsec(EtherIP)と IKEv2 は同じポート(UDP 500 / 4500)を使うので、同時には使えません。"
                     "いまの方式のまま引き継ぎ、IKEv2 は Web 画面の「VPN の方式」で切り替えると使えます。")
    else:
        lines.append("IPsec の方式を使っていないので、IKEv2 をそのまま追加します。いまの方式もそのまま使えます。")
    for h in report.get("hubs", []):
        if h["name"] == hub:
            lines.append("IKEv2 でも使えるユーザー: %d 人(パスワード認証のユーザー)。" % h["password_users"] +
                         (" 証明書や RADIUS で認証するユーザー %d 人は、IKEv2 では使えません。" % h["other_auth"] if h["other_auth"] else ""))
    if lan_bridged(report, hub):
        lines.append("仮想 HUB「%s」は LAN(%s)にブリッジされています。IKEv2 の端末も LAN と同じネットワークに置けます。" %
                     (hub, report["lan"]["device"]))
    if ip.get("psk_default") and (ip.get("l2tp") or ip.get("etherip")):
        lines.append("事前共有キーが SoftEther の初期値「vpn」のままです。推測されやすいので、使っている端末と相談のうえで変えることをおすすめします。")
    lines.append("この管理画面は、SoftEther の JSON-RPC(管理用の入口)を使って SoftEther を操作します。"
                 "JSON-RPC は Server Manager と同じ管理パスワードで守られ、SoftEther の待ち受けポート(%s)から使えます。"
                 "外から管理されたくない場合は、そのポートをルーターで転送しないか、SoftEther の adminip.txt で管理できる場所を絞ってください。" %
                 ", ".join("TCP %d" % p for p in report.get("listeners", [])[:4]))
    return lines
