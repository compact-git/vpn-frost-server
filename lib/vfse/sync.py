"""SoftEther の仮想 HUB のユーザーを strongSwan に反映する(同期エンジン)。

SoftEther が正本。Web UI でも Server Manager でも、SoftEther 側で増やしたユーザーが
IKEv2(MSCHAPv2)でもそのまま使えるようになる。パスワードそのものは扱わず、
SoftEther が持っている NT ハッシュを使う。
"""
import datetime
import logging

from . import config as C
from . import softether as S
from . import strongswan as W

log = logging.getLogger("vfse.sync")


def eligible_users(se, hub):
    """IKEv2 で使えるユーザー [(name, nthash)] と、使えない理由の一覧。"""
    ok, skipped = [], []
    for u in se.users(hub):
        name = u.get("Name_str", "")
        if not W.USERNAME_RE.match(name):
            skipped.append((name, "name"))
            continue
        if u.get("AuthType_u32") != 1:          # パスワード認証以外(証明書・RADIUS など)
            skipped.append((name, "auth"))
            continue
        if u.get("DenyAccess_bool"):
            skipped.append((name, "deny"))
            continue
        if S.is_expired(u):
            skipped.append((name, "expired"))
            continue
        info = se.user(hub, name)
        h = S.nt_hash_hex(info)
        if not h:
            skipped.append((name, "nohash"))       # 古い版で作られ、まだ一度もパスワードを設定していないユーザー
            continue
        if h == S.EMPTY_NT_HASH:
            skipped.append((name, "empty"))
            continue
        # SoftEther のユーザー名は大文字小文字を区別しないので、両方の書き方で受けられるようにする
        for n in {name, name.lower()}:
            ok.append((n, h))
    return ok, skipped


def run(cfg=None, force=False):
    cfg = cfg or C.load()
    se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
    users, skipped = eligible_users(se, cfg["hub"])
    changed = W.write_secrets(users)
    if changed or force:
        r = W.reload_creds()
        if r.returncode != 0:
            log.warning("swanctl --load-creds: %s", r.stderr.strip() or r.stdout.strip())
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    C.update_status(sync={"time": now, "users": len({n.lower() for n, _ in users}), "skipped": [list(s) for s in skipped],
                          "changed": bool(changed)})
    return users, skipped, changed
