"""VPN の方式(IKEv2 / L2TP/IPsec など(SoftEther)/ OpenVPN / MS-SSTP)と、その設定を守る見張り。

- IKEv2(strongSwan)と L2TP/IPsec・L2TPv3/IPsec・EtherIP/IPsec(SoftEther)は、どちらも IPsec で
  同じポート(UDP 500 / 4500)を使うので、どちらか一方だけを動かす。
- OpenVPN と MS-SSTP は、どちらの場合でも一緒に使える。
- Web UI で選んだ設定を「守る設定」として覚えておき、Server Manager やコマンドなど
  Web UI 以外から変えられたら元に戻して、どこが変えられたかを知らせる。
"""
import datetime
import re
import secrets
import subprocess
import time

from . import config as C
from . import softether as S
from . import strongswan as W

# 画面に出す項目の名前(キーは知らせの中でも使う)
ITEMS = ("ikev2", "l2tp_ipsec", "etherip", "l2tp_raw", "psk", "l2tp_hub", "openvpn", "openvpn_ports", "sstp")


def defaults():
    return {"mode": "ikev2", "l2tp": True, "etherip": False, "l2tp_raw": False, "psk": "",
            "l2tp_hub": "", "openvpn": True, "openvpn_ports": "1194", "sstp": True}


def get(cfg):
    v = defaults()
    v.update(cfg.get("vpn") or {})
    return v


def _se(cfg):
    return S.SoftEther(cfg["admin_password"], cfg["rpc_port"])


def read_softether(se):
    ip = se.ipsec()
    ov = se.openvpn_sstp()
    return {
        "l2tp_ipsec": bool(ip.get("L2TP_IPsec_bool")),
        "etherip": bool(ip.get("EtherIP_IPsec_bool")),
        "l2tp_raw": bool(ip.get("L2TP_Raw_bool")),
        "psk": ip.get("IPsec_Secret_str", ""),
        "l2tp_hub": ip.get("L2TP_DefaultHub_str", ""),
        "openvpn": bool(ov.get("EnableOpenVPN_bool")),
        "openvpn_ports": _ports(ov.get("OpenVPNPortList_str", "")),
        "sstp": bool(ov.get("EnableSSTP_bool")),
    }


def _ports(s):
    return ",".join(p for p in re.split(r"[\s,]+", str(s or "")) if p)


def wanted(cfg):
    """守る設定(SoftEther 側の値と、strongSwan を動かすか)。"""
    v = get(cfg)
    ipsec = v["mode"] == "ipsec"
    return {
        "ikev2": not ipsec,
        "l2tp_ipsec": ipsec and bool(v["l2tp"]),
        "etherip": ipsec and bool(v["etherip"]),
        "l2tp_raw": bool(v["l2tp_raw"]),
        "psk": v["psk"],
        "l2tp_hub": v["l2tp_hub"] or cfg.get("hub", ""),
        "openvpn": bool(v["openvpn"]),
        "openvpn_ports": _ports(v["openvpn_ports"]) or "1194",
        "sstp": bool(v["sstp"]),
    }


def capture(cfg, se, install_mode):
    """セットアップのとき: いまの SoftEther の設定を読み、守る設定の最初の値にする。

    新しく入れたとき: IKEv2 を基本にする。
    既存の SoftEther に追加したとき: いまの方式を引き継ぐ(L2TP / EtherIP を使っていれば IPsec のまま)。
    """
    cur = read_softether(se)
    v = get(cfg)
    # L2TP でつなぐ仮想 HUB: 新しく入れたときは、キットが作った仮想 HUB にする(SoftEther の初期値 DEFAULT は使わない)。
    # 既存の SoftEther に追加したときは、いまの値を引き継ぐ。ただし、その仮想 HUB が実際にないときはキットの仮想 HUB
    hub = cfg.get("hub", "")
    if install_mode == "add" and cur["l2tp_hub"] and cur["l2tp_hub"] in se.hubs():
        hub = cur["l2tp_hub"]
    v.update({"l2tp_raw": cur["l2tp_raw"], "l2tp_hub": hub,
              "openvpn": cur["openvpn"], "openvpn_ports": cur["openvpn_ports"] or "1194", "sstp": cur["sstp"]})
    if install_mode == "add" and (cur["l2tp_ipsec"] or cur["etherip"]):
        v.update({"mode": "ipsec", "l2tp": cur["l2tp_ipsec"], "etherip": cur["etherip"], "psk": cur["psk"]})
    else:
        v["mode"] = "ikev2"
        if install_mode == "add":
            v.update({"l2tp": True, "etherip": False, "psk": cur["psk"]})
        else:
            # 新しく入れたとき: SoftEther の初期値(vpn)は弱いので、あとで L2TP に切り替えたとき用に作っておく
            v.update({"l2tp": True, "etherip": False,
                      "psk": cur["psk"] if cur["psk"] not in ("", "vpn") else secrets.token_urlsafe(12)})
    cfg["vpn"] = v
    return v


def repair_l2tp_hub(cfg, se=None):
    """前の版で新しく入れた環境の直し: L2TP でつなぐ仮想 HUB が SoftEther の初期値 DEFAULT のままなら、
    キットの仮想 HUB に直す。DEFAULT の仮想 HUB があり、ユーザーもいる(自分で使っている)ときは変えない。直したら True。"""
    v = cfg.get("vpn")
    hub = cfg.get("hub", "")
    if not v or cfg.get("mode") != "new" or v.get("l2tp_hub") != "DEFAULT" or not hub or hub == "DEFAULT":
        return False
    se = se or _se(cfg)
    if se.hub_users().get("DEFAULT", 0) > 0:
        return False
    v["l2tp_hub"] = hub
    C.save(cfg)
    return True


def ensure(cfg, se=None):
    """守る設定がまだなければ(前の版から更新したとき)、いまの設定から作る。作ったら True。"""
    if cfg.get("vpn"):
        return False
    se = se or _se(cfg)
    capture(cfg, se, cfg.get("mode", "new"))
    C.save(cfg)
    _write_softether(se, wanted(cfg))   # 作った値(事前共有キーなど)をそのまま反映。知らせは出さない
    return True


def strongswan_active():
    return subprocess.run(["systemctl", "is-active", "--quiet", W.service_name()]).returncode == 0


def _strongswan(on):
    unit = W.service_name()
    if on:
        subprocess.run(["systemctl", "enable", unit], capture_output=True)
        subprocess.run(["systemctl", "start", unit], capture_output=True)
        for _ in range(10):
            if strongswan_active():
                break
            time.sleep(1)
        W.reload_all()
    else:
        subprocess.run(["systemctl", "disable", "--now", unit], capture_output=True)


def _write_softether(se, w):
    se.set_ipsec_all(w["l2tp_ipsec"], w["l2tp_raw"], w["etherip"], w["psk"], w["l2tp_hub"])
    se.set_openvpn_sstp(w["openvpn"], w["openvpn_ports"], w["sstp"])


def apply(cfg, se=None):
    """守る設定を反映する(Web UI で変えたとき・セットアップのとき)。ポートの取り合いにならない順で切り替える。"""
    se = se or _se(cfg)
    w = wanted(cfg)
    if w["ikev2"]:
        _write_softether(se, w)      # 先に SoftEther の L2TP/IPsec などを止めてから
        time.sleep(1)
        _strongswan(True)            # strongSwan を動かす
    else:
        _strongswan(False)           # 先に strongSwan を止めてから
        time.sleep(1)
        _write_softether(se, w)      # SoftEther の L2TP/IPsec などを動かす


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def guard(cfg):
    """見張り(1 分ごと): いまの設定を守る設定と比べ、違えば元に戻して知らせを残す。

    戻り値: 変えられていた項目のリスト(なければ [])。SoftEther の設定が読めないときは None。
    """
    try:
        ensure(cfg)
    except S.SoftEtherError:
        pass
    w = wanted(cfg)
    changes = []
    # strongSwan(IKEv2)を動かすか
    if not w["ikev2"] and strongswan_active():
        changes.append({"item": "ikev2", "found": True, "restored": False})
        _strongswan(False)
    try:
        se = _se(cfg)
        cur = read_softether(se)
    except S.SoftEtherError as e:
        state = "auth" if "auth" in str(e) else "connect"
        C.update_status(guard_error={"time": _now(), "reason": state})
        return None
    for k in ITEMS:
        if k == "ikev2":
            continue
        if cur[k] != w[k]:
            if k == "psk":
                changes.append({"item": k, "found": None, "restored": None})   # キーそのものは残さない
            else:
                changes.append({"item": k, "found": cur[k], "restored": w[k]})
    soft = [c for c in changes if c["item"] != "ikev2"]
    if soft:
        # IKEv2 を使う設定なのに SoftEther の L2TP/IPsec などがオンにされていた: 先に止めてから strongSwan を起こし直す
        _write_softether(se, w)
        if w["ikev2"] and any(c["item"] in ("l2tp_ipsec", "etherip") for c in soft):
            subprocess.run(["systemctl", "restart", W.service_name()], capture_output=True)
            time.sleep(2)
            W.reload_all()
    st = C.load_status()
    upd = {"guard_error": None, "guard": {"time": _now(), "ok": True}}
    if changes:
        note = st.get("guard_notice") or {"items": []}
        note["time"] = _now()
        # 同じ項目は新しいほうで置き換える
        keep = [x for x in note.get("items", []) if x["item"] not in {c["item"] for c in changes}]
        note["items"] = keep + [dict(c, time=_now()) for c in changes]
        upd["guard_notice"] = note
    C.update_status(**upd)
    return changes


def ack():
    C.update_status(guard_notice=None)


def status(cfg):
    """画面用: 守る設定と、いまの様子(事前共有キーそのものは返さない)。"""
    v = get(cfg)
    st = C.load_status()
    return {
        "mode": v["mode"], "l2tp": v["l2tp"], "etherip": v["etherip"], "l2tp_raw": v["l2tp_raw"],
        "has_psk": bool(v["psk"]), "l2tp_hub": v["l2tp_hub"] or cfg.get("hub", ""),
        "openvpn": v["openvpn"], "openvpn_ports": v["openvpn_ports"], "sstp": v["sstp"],
        "ikev2_running": strongswan_active(),
        "notice": st.get("guard_notice"), "error": st.get("guard_error"),
    }


def update(cfg, body):
    """Web UI からの変更。"""
    v = get(cfg)
    if body.get("mode") in ("ikev2", "ipsec"):
        v["mode"] = body["mode"]
    for k in ("l2tp", "etherip", "openvpn", "sstp"):
        if k in body:
            v[k] = bool(body[k])
    if "l2tp_hub" in body:
        v["l2tp_hub"] = str(body["l2tp_hub"]).strip()
    if body.get("psk"):
        psk = str(body["psk"])
        # 短いキー(SoftEther の初期値「vpn」など)も受け付ける。前の環境の端末をそのまま使えるようにするため
        if len(psk) > 255 or not psk.isprintable():
            raise ValueError("bad_psk")
        v["psk"] = psk
    if "openvpn_ports" in body:
        ports = _ports(body["openvpn_ports"])
        for p in ports.split(","):
            if not p.isdigit() or not 1 <= int(p) <= 65535:
                raise ValueError("bad_ports")
        v["openvpn_ports"] = ports or "1194"
    if v["mode"] == "ipsec" and not v["psk"]:
        raise ValueError("need_psk")
    cfg["vpn"] = v
    C.save(cfg)
    apply(cfg)
    # 変えたのは Web UI なので、それまでの「外から変えられた」知らせは消す
    C.update_status(guard_notice=None)
