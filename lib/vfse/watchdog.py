"""死活監視。1 分ごとに動き、止まっているものを起こし、状態を記録する。"""
import datetime
import json
import logging
import os
import subprocess

from . import certs
from . import config as C
from . import net
from . import strongswan as W
from . import vpnmode

log = logging.getLogger("vfse.watchdog")
WIFI_WATCH = "/usr/local/sbin/vfse-wifi-watch"


def active(unit):
    return subprocess.run(["systemctl", "is-active", "--quiet", unit]).returncode == 0


def restart(unit):
    subprocess.run(["systemctl", "restart", unit], capture_output=True)


def services(cfg):
    # SoftEther の IPsec を選んでいるときは、strongSwan は止めておくもの(起こさない)
    sw = W.service_name() if vpnmode.get(cfg)["mode"] == "ikev2" else None
    units = [u for u in (cfg.get("softether_service"), sw, "vfse-web") if u]
    if cfg["mode"] == "new" and cfg.get("tap"):
        units.append("vfse-dnsmasq")
    if os.path.exists("/etc/systemd/system/vfse-wifi-watch.service"):
        units.append("vfse-wifi-watch")
    return units


def wifi_status():
    """Raspberry Pi の Wi-Fi の見張りの状態(入っていなければ None)。"""
    if not os.path.exists(WIFI_WATCH):
        return None
    try:
        r = subprocess.run([WIFI_WATCH, "status", "--json"], capture_output=True, text=True, timeout=15)
        return json.loads(r.stdout or "null")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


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
    # 選んでいる VPN の方式を守る(Web UI 以外から変えられたら元に戻して知らせる)
    try:
        changes = vpnmode.guard(cfg)
        if changes is None:
            events.append("guard-unreadable")
        elif changes:
            events.append("guard-restored:" + ",".join(c["item"] for c in changes))
    except Exception as e:  # noqa
        events.append("guard:%s" % e)
    try:
        if certs.renew_if_needed(cfg):
            events.append("cert-renewed")
    except Exception as e:  # noqa
        events.append("cert:%s" % e)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    prev = C.load_status().get("events", [])
    for e in events:
        log.warning(e)
    C.update_status(watchdog={"time": now, "services": st},
                    events=([{"time": now, "event": e} for e in events] + prev)[:50])
    return st, events
