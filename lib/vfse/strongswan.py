"""strongSwan(swanctl)の設定を作る部分。"""
import os
import re
import subprocess

from . import config as C

CONN_FILE = "conf.d/vfse.conf"
SECRETS_FILE = "conf.d/vfse-secrets.conf"
CHARON_FILE = "/etc/strongswan.d/charon/vfse.conf"
SERVER_CERT = "vfse-server.pem"
SERVER_KEY = "vfse-server.key"
CA_CERT = "vfse-ca.pem"

# Windows の標準設定(AES-CBC / SHA1 / DH2)から Android・iPhone の新しい組み合わせまで受けられるようにする
IKE_PROPOSALS = [
    "aes256gcm16-prfsha384-ecp384", "aes256gcm16-prfsha256-ecp256", "aes256gcm16-prfsha256-modp2048",
    "aes256-sha384-ecp384", "aes256-sha256-modp2048", "aes256-sha256-ecp256", "aes128-sha256-modp2048",
    "aes256-sha1-modp2048", "aes256-sha1-modp1024", "aes128-sha1-modp1024", "3des-sha1-modp1024",
    "default",
]
ESP_PROPOSALS = [
    # PFS(鍵の更新時に DH を使う)を求める端末(Windows のスクリプト設定、iPhone など)用
    "aes256gcm16-modp2048", "aes256gcm16-ecp256", "aes256-sha256-modp2048", "aes256-sha256-ecp256",
    "aes256gcm16", "aes128gcm16", "aes256-sha256", "aes128-sha256", "aes256-sha1", "aes128-sha1",
    "3des-sha1", "default",
]

USERNAME_RE = re.compile(r"^[A-Za-z0-9._@\-]{1,63}$")


def service_name():
    """Debian / Ubuntu / Raspberry Pi OS での strongSwan のサービス名。"""
    for name in ("strongswan", "strongswan-swanctl"):
        r = subprocess.run(["systemctl", "cat", name + ".service"], capture_output=True)
        if r.returncode == 0 and b"charon-systemd" in r.stdout:
            return name
    return "strongswan"


def server_names(cfg):
    """IKEv2 で受け付ける名前(先頭がメインの名前)。"""
    out = []
    for n in [cfg.get("fqdn", "")] + list(cfg.get("alt_names") or []):
        n = (n or "").strip().lower()
        if n and n not in out:
            out.append(n)
    return out


def conn_name(i):
    return "vfse-ikev2" if i == 0 else "vfse-ikev2-%d" % (i + 1)


def _conn_block(name, server_id):
    return [
        "    %s {" % name,
        "        version = 2",
        "        local_addrs = %any",
        "        pools = vfse-pool",
        "        send_cert = always",
        "        send_certreq = no",
        "        unique = never",
        "        fragmentation = yes",
        "        mobike = yes",
        "        dpd_delay = 30s",
        "        rekey_time = 0s",
        "        proposals = " + ", ".join(IKE_PROPOSALS),
        "        local {",
        "            auth = pubkey",
        "            certs = " + SERVER_CERT,
        '            id = "%s"' % server_id,
        "        }",
        "        remote {",
        "            auth = eap-mschapv2",
        "            eap_id = %any",
        "        }",
        "        children {",
        "            vfse-ikev2 {",
        "                local_ts = 0.0.0.0/0",
        "                esp_proposals = " + ", ".join(ESP_PROPOSALS),
        "                dpd_action = clear",
        # 届く順番が少し入れ替わっただけで捨てないよう、受け取りの範囲を広げる(初期値は 32)
        "                replay_window = 1024",
        "                rekey_time = 0s",
        "            }",
        "        }",
        "    }",
    ]


def pool_addrs(cfg):
    """IKEv2 の端末に渡す範囲(始まりと終わりを決めていれば、その間だけ)。"""
    if cfg.get("pool_start") and cfg.get("pool_end"):
        return "%s-%s" % (cfg["pool_start"], cfg["pool_end"])
    return cfg["pool"]


def render_conn(cfg):
    dns = ", ".join(cfg.get("dns") or [])
    lines = [
        "# VPN Frost SE が作ったファイルです。直接書き換えず、Web UI か vfse コマンドで変更してください。",
        "# 名前ごとに接続の設定を分けている(端末が求めた名前で、サーバーが名乗るため)。",
        "connections {",
    ]
    for i, n in enumerate(server_names(cfg)):
        lines += _conn_block(conn_name(i), n)
    lines += [
        "}",
        "",
        "pools {",
        "    vfse-pool {",
        "        addrs = " + pool_addrs(cfg),
    ]
    if dns:
        lines.append("        dns = " + dns)
    lines += ["    }", "}", ""]
    return "\n".join(lines)


def render_secrets(users):
    """users: [(name, nt_hash_hex)]"""
    out = ["# VPN Frost SE が SoftEther のユーザーから自動で作ったファイルです(手で書き換えないでください)。", "secrets {"]
    for i, (name, nthash) in enumerate(sorted(users)):
        out += ["    ntlm-%d {" % i, '        id = "%s"' % name, "        secret = 0x%s" % nthash, "    }"]
    out += ["}", ""]
    return "\n".join(out)


CHARON_CONF = """# VPN Frost SE
charon {
    plugins {
        # EAP-MSCHAPv2 で使う MD4 を OpenSSL 3 で使えるようにする
        openssl {
            load_legacy = yes
        }
    }
}
"""


def write_conn(cfg):
    changed = C.write_if_changed(os.path.join(C.SWANCTL_DIR, CONN_FILE), render_conn(cfg), 0o644)
    try:
        changed |= C.write_if_changed(CHARON_FILE, CHARON_CONF, 0o644)
    except OSError:
        pass
    return changed


def write_secrets(users):
    return C.write_if_changed(os.path.join(C.SWANCTL_DIR, SECRETS_FILE), render_secrets(users), 0o600)


def swanctl(*args, timeout=30):
    return subprocess.run(["swanctl", *args], capture_output=True, text=True, timeout=timeout)


def reload_all():
    return swanctl("--load-all", "--noprompt")


def reload_creds():
    return swanctl("--load-creds", "--clear", "--noprompt")


def list_sas():
    """接続中の IKEv2 端末の一覧(ユーザー名と割り当てアドレス)。"""
    r = swanctl("--list-sas")
    out, cur = [], None
    for line in r.stdout.splitlines():
        m = re.match(r"^vfse-ikev2(?:-\d+)?: #(\d+), (\w+), IKEv2", line)
        if m:
            cur = {"id": m.group(1), "state": m.group(2), "user": "", "remote": "", "vip": "", "established": ""}
            out.append(cur)
            continue
        if line and not line[0].isspace():
            cur = None          # ほかの接続の行
            continue
        if cur is None:
            continue
        m = re.search(r"remote '([^']*)' @ (\S+)", line)
        if m:
            cur["remote"] = m.group(2)
        m = re.search(r"remote EAP identity: (\S+)", line)
        if m:
            cur["user"] = m.group(1)
        m = re.search(r"established (\d+)s ago", line)
        if m:
            cur["established"] = m.group(1)
        m = re.search(r"remote-vips: (\S+)", line)
        if m:
            cur["vip"] = m.group(1)
    return out
