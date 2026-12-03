"""死活監視。1 分ごとに動き、止まっているものを起こし、状態を記録する。"""
import datetime
import logging
import subprocess

from . import certs
from . import config as C
from . import net
from . import softether as S
from . import strongswan as W

log = logging.getLogger("vfse.watchdog")


def active(unit):
    return subprocess.run(["systemctl", "is-active", "--quiet", unit]).returncode == 0


def restart(unit):
    subprocess.run(["systemctl", "restart", unit], capture_output=True)


def services(cfg):
    units = [u for u in (cfg.get("softether_service"), W.service_name(), "vfse-web") if u]
    if cfg["mode"] == "new" and cfg.get("tap"):
        units.append("vfse-dnsmasq")
    return units


def run(cfg=None):
    cfg = cfg or C.load()
    events = []
    st = {}
    for u in services(cfg):
        ok = active(u)
        if not ok:
            restart(u)
            ok = active(u)
            events.append("restart:%s:%s" % (u, "ok" if ok else "failed"))
        st[u] = ok
    if not net.tap_ok(cfg):
        net.up(cfg, wait=5)
        events.append("net-up")
    # SoftEther の L2TP/IPsec がオンだと、UDP 500/4500 の取り合いになり IKEv2 が使えなくなる
    conflict = None
    try:
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        if se.ipsec_conflict():
            if cfg.get("auto_disable_l2tp", True):
                se.set_ipsec(l2tp_ipsec=False, etherip=False)
                subprocess.run(["systemctl", "restart", W.service_name()], capture_output=True)
                events.append("l2tp-disabled")
                conflict = "disabled"
            else:
                conflict = "on"
    except S.SoftEtherError as e:
        events.append("softether:%s" % e)
    try:
        if certs.renew_if_needed(cfg):
            events.append("cert-renewed")
    except Exception as e:  # noqa
        events.append("cert:%s" % e)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    prev = C.load_status().get("events", [])
    for e in events:
        log.warning(e)
    C.update_status(watchdog={"time": now, "services": st, "l2tp": conflict},
                    events=([{"time": now, "event": e} for e in events] + prev)[:50])
    return st, events
