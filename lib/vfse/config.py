"""VPN Frost SE の設定ファイルとパスの定義。"""
import json
import os
import tempfile

APP_DIR = os.environ.get("VFSE_APP_DIR", "/opt/vpn-frost-se")
ETC_DIR = os.environ.get("VFSE_ETC_DIR", "/etc/vpn-frost-se")
STATE_DIR = os.environ.get("VFSE_STATE_DIR", "/var/lib/vpn-frost-se")
SWANCTL_DIR = os.environ.get("VFSE_SWANCTL_DIR", "/etc/swanctl")
CONFIG_PATH = os.path.join(ETC_DIR, "config.json")
STATUS_PATH = os.path.join(STATE_DIR, "status.json")

DEFAULTS = {
    "mode": "new",                    # new = キットで SoftEther を新規導入 / add = 既存の SoftEther に追加
    "softether_dir": "/usr/local/vpnserver",
    "softether_service": "vpnserver",
    "admin_password": "",             # Web 管理画面のパスワード(= SoftEther VPN のサーバー管理パスワード)
    "rpc_port": 5555,
    "hub": "VPN",
    "fqdn": "",
    "cert_mode": "ownca",             # ownca = 自前CA / letsencrypt
    "le_challenge": "dns",            # dns = ダイナミック DNS(MyDNS・DuckDNS・Cloudflare)の DNS 認証 / http = 80番ポートで認証(前の版の "mydns" は dns と同じ)
    "le_email": "",
    "mydns": {"enabled": False, "master_id": "", "password": "", "ipv6": False},
    "pool": "10.211.0.0/24",          # IKEv2 の端末に配るアドレス
    "tap": "vfse",                    # SoftEther のローカルブリッジ(tap_vfse)。空なら使わない
    "tap_subnet": "10.210.0.0/24",    # 新規モードで SoftEther の端末に配るアドレス
    "dns": [],                        # 端末に配る DNS(セットアップで LAN の DHCP サーバーが配る DNS を入れる)
    "wan_if": "",                     # 空なら既定の経路から自動で決める
    "web_port": 9443,
    "web_allow": "private",           # private = LAN と VPN からのみ / any = どこからでも
    "term_enabled": False,            # 上級者向けのターミナル(初期はオフ)        # SoftEther の L2TP/IPsec がオンになったら自動で切る(ポートが重なるため)
}


def load():
    cfg = json.loads(json.dumps(DEFAULTS))
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            data = json.load(f)
        for k, v in data.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    except FileNotFoundError:
        pass
    return cfg


def save(cfg):
    os.makedirs(ETC_DIR, mode=0o700, exist_ok=True)
    write_private(CONFIG_PATH, json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")


def write_private(path, text, mode=0o600):
    """一時ファイルに書いてから置き換える(途中で止まっても壊れない)。"""
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".vfse-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def write_if_changed(path, text, mode=0o600):
    try:
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return False
    except FileNotFoundError:
        pass
    write_private(path, text, mode)
    return True


def load_status():
    try:
        with open(STATUS_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return {}


def update_status(**kw):
    st = load_status()
    st.update(kw)
    write_private(STATUS_PATH, json.dumps(st, ensure_ascii=False, indent=2), 0o600)
    return st
