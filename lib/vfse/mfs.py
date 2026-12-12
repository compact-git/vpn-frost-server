"""同じ機械に Multi Frost Server が入っているときの受け持ち。

決まり(Multi Frost Server と取り決め):
- ネットワーク(有線 LAN・Wi-Fi・IP アドレス)と Wi-Fi の見張りは Multi Frost Server が受け持つ。
  VPN Frost SE は、Multi Frost Server が扱うアダプター(eth0 と wlan0)を見せるだけで、変えない。
  それ以外の実物のアダプター(USB の LAN など)は、Multi Frost Server が扱わないので VPN Frost SE で変えられる。
- MyDNS は VPN Frost SE が受け持つ(Multi Frost Server 側が見せるだけにする)。
"""
import os

MFS_DIR = os.environ.get("VFSE_MFS_DIR", "/opt/multi-frost-server")
MANAGED = ("eth0", "wlan0")


def present():
    return os.path.isdir(MFS_DIR)


def managed(dev):
    """そのアダプターを Multi Frost Server が受け持っているか。"""
    return present() and dev in MANAGED


def info():
    return {"present": present(), "managed": list(MANAGED) if present() else [], "port": 80}
