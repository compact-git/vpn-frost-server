"""vfse コマンド(Web UI が使えないときの予備の入口と、systemd から呼ばれる処理)。"""
import argparse
import getpass
import json
import logging
import os
import re
import secrets
import subprocess
import sys
import time

from . import __version__
from . import certs
from . import config as C
from . import ddns
from . import envread
from . import dhcpdns
from . import dyndns
from . import mfs
from . import net
from . import profiles
from . import softether as S
from . import strongswan as W
from . import sync
from . import users
from . import vpnmode
from . import watchdog


# 答えファイル(Pi キットの初回起動など、端末がないとき)。キーがあれば質問せずにその値を使う
ANSWERS = {}


def _ans(key):
    v = ANSWERS.get(key)
    return None if v is None else (v if isinstance(v, (bool, list)) else str(v))


def _ask(key, prompt, default=""):
    v = _ans(key)
    if v is not None:
        return v if not isinstance(v, list) else ",".join(v)
    if ANSWERS:
        return default      # 答えファイルで動いているとき、書かれていない項目は初期値にする
    return _tty_input(prompt, default)


def _ask_yes(key, prompt, default=True):
    v = _ans(key)
    if v is not None:
        return v if isinstance(v, bool) else str(v).lower() in ("1", "y", "yes", "true")
    if ANSWERS:
        return default
    return _yes(prompt, default)


def _ask_new_password(key, prompt):
    v = _ans(key)
    if v is not None:
        if len(v) < 8:
            sys.exit("%s は 8 文字以上にしてください / %s: use 8 or more characters" % (key, key))
        return v
    return _new_password(prompt)


def _tty_input(prompt, default=""):
    """端末から1行読む。curl | bash で動かすと標準入力はスクリプトなので、必ず /dev/tty を使う。"""
    text = prompt + (" [%s]" % default if default else "") + ": "
    try:
        with open("/dev/tty", "w", encoding="utf-8") as w, open("/dev/tty", "r", encoding="utf-8") as r:
            w.write(text)
            w.flush()
            v = r.readline()
            if not v:
                raise EOFError
            v = v.strip()
    except OSError:
        if not sys.stdin.isatty():
            sys.exit("端末から入力できません / No terminal for input.")
        v = input(text).strip()
    return v or default


def _tty_pass(prompt):
    # getpass は自分で /dev/tty を開く(開けないときだけ標準入力)
    return getpass.getpass(prompt + ": ")


def _yes(prompt, default=True):
    v = _tty_input(prompt + (" (Y/n)" if default else " (y/N)")).lower()
    return default if not v else v.startswith("y")


def _new_password(prompt):
    while True:
        a = _tty_pass(prompt)
        if len(a) < 8:
            print("  8文字以上にしてください / Use 8 or more characters")
            continue
        if a != _tty_pass("もう一度 / Again"):
            print("  一致しません / Did not match")
            continue
        return a


def _se(cfg):
    return S.SoftEther(cfg["admin_password"], cfg["rpc_port"])


def apply(cfg, reload=True):
    """設定ファイル一式を書き直して反映する。"""
    net.up(cfg, wait=10)
    W.write_conn(cfg)
    if reload:
        r = W.reload_all()
        if r.returncode != 0:
            print(r.stderr or r.stdout, file=sys.stderr)
    sync.run(cfg, force=True)


def enable_units(cfg):
    """常に動かしておく仕組み(見張り・ユーザーの反映・MyDNS の通知など)をオンにする。
    初期設定の最後と、取り外したあとに入れ直したとき(設定が残っているとき)に使う。"""
    units = ["vfse-net.service"]
    if net.dhcp_on(cfg):
        units.append("vfse-dnsmasq.service")
    units += ["vfse-web.service", "vfse-sync.timer", "vfse-mydns.timer", "vfse-watchdog.timer"]
    for unit in units:
        subprocess.run(["systemctl", "enable", "--now", unit], capture_output=True)


def reapply(cfg):
    """更新・入れ直しのとき: 取り外しで消えたファイル(strongSwan の証明書など)を置き直し、仕組みをオンに戻す。"""
    if not os.path.exists(os.path.join(C.SWANCTL_DIR, "x509", W.SERVER_CERT)):
        try:
            certs.deploy(cfg)
        except Exception as e:  # noqa
            print("証明書を置けませんでした / Could not place certificates: %s" % e, file=sys.stderr)
    apply(cfg)
    enable_units(cfg)
    try:
        certs.le_renewal_sync(cfg)
    except Exception:  # noqa
        pass
    if not cfg.get("vpn"):
        return      # 方式がまだ決まっていない(初期設定の前)ときは触らない
    try:
        se = S.SoftEther(cfg["admin_password"], cfg["rpc_port"])
        if vpnmode.repair_l2tp_hub(cfg, se):
            print("L2TP でつなぐ仮想 HUB を %s に直しました / L2TP default hub set to %s" % (cfg["hub"], cfg["hub"]))
        vpnmode.apply(cfg, se)
    except Exception as e:  # noqa
        print("VPN の方式を反映できませんでした / Could not apply VPN mode: %s" % e, file=sys.stderr)


# ---------------- セットアップ(install.sh から呼ばれる) ----------------
def find_rpc_port(cfg):
    ports = [cfg.get("rpc_port") or 5555]
    path = os.path.join(cfg["softether_dir"], "vpn_server.config")
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            ports += [int(p) for p in re.findall(r"uint Port (\d+)", f.read())]
    except OSError:
        pass
    for p in dict.fromkeys(ports + [443, 992, 1194]):
        try:
            S.SoftEther("", p, timeout=5).test()
            return p
        except S.SoftEtherError as e:
            if "auth" in str(e):
                return p
    return None


def _setup_ddns(cfg, fixed_ip):
    """ダイナミック DNS を選ぶ(MyDNS.jp がおすすめ)。答えファイルの前の版のキー(mydns など)も読む。"""
    d, m = dyndns.settings(cfg), cfg["mydns"]
    if fixed_ip:
        print("固定の IP アドレスなので、ダイナミック DNS は使いません。証明書は自前CA で作ります。")
        d["service"] = "none"
        dyndns.apply_settings(cfg, d)
        return
    svc = _ans("ddns_service")
    if svc is None and _ans("mydns") is not None:            # 前の版の答え(MyDNS を使う/使わない)
        svc = "mydns" if _ask_yes("mydns", "") else "none"
    if svc is None:
        guess, _p = dyndns.guess(cfg["fqdn"])
        cur = d["service"] if d["service"] != "none" or cfg.get("ddns") else (guess or "none")
        if ANSWERS:
            svc = cur
        else:
            print("\nダイナミック DNS / Dynamic DNS(このサーバーのグローバル IP を、名前のサービスに知らせます):")
            nums = {"1": "mydns", "2": "duckdns", "3": "cloudflare", "4": "dyndns2", "5": "url", "6": "none"}
            for k, v in nums.items():
                print("  %s) %s" % (k, dyndns.LABELS_LONG[v]))
            back = {v: k for k, v in nums.items()}
            a = _tty_input("番号 / Number", back.get(cur, "1"))
            svc = nums.get(a, a)
    if svc not in dyndns.SERVICES:
        sys.exit("ダイナミック DNS の種類が正しくありません / Invalid DDNS service: %s" % svc)
    d["service"] = svc

    def secret(key, prompt, cur):
        v = _ans(key)
        if v is not None or ANSWERS:
            return v or cur
        return _tty_pass(prompt) or cur

    if svc == "mydns":
        m["master_id"] = _ask("mydns_id", "MyDNS のマスターID / MyDNS master ID", m.get("master_id", ""))
        m["password"] = secret("mydns_password", "MyDNS のパスワード / MyDNS password", m.get("password", ""))
    elif svc == "duckdns":
        if not dyndns.duck_domain(cfg):
            sys.exit("DuckDNS のときは、サーバーのアドレスを 〇〇.duckdns.org にしてください / Use a *.duckdns.org name")
        d["duckdns_token"] = secret("duckdns_token", "DuckDNS のトークン / DuckDNS token", d["duckdns_token"])
    elif svc == "cloudflare":
        if certs.is_ip(cfg["fqdn"]):
            sys.exit("Cloudflare のときは、サーバーのアドレスを自分のドメインの名前にしてください / Use your domain name")
        print("Cloudflare の API トークン(権限: Zone - DNS - 編集、Zone - Zone - 読み取り)を入れてください。")
        d["cloudflare_token"] = secret("cloudflare_token", "Cloudflare の API トークン / Cloudflare API token", d["cloudflare_token"])
    elif svc == "dyndns2":
        _g, preset = dyndns.guess(cfg["fqdn"])
        default = dyndns.DYNDNS2_PRESETS.get(preset) or d["dyndns2_server"]
        srv = _ask("dyndns2_server", "更新サーバー(例: dynupdate.no-ip.com / api.dynu.com)/ Update server", default)
        d["dyndns2_server"] = dyndns.DYNDNS2_PRESETS.get(srv, srv).strip()
        d["dyndns2_user"] = _ask("dyndns2_user", "ユーザー名 / User name", d["dyndns2_user"])
        d["dyndns2_password"] = secret("dyndns2_password", "パスワード(サービスによっては更新用のキー)/ Password", d["dyndns2_password"])
    elif svc == "url":
        if not ANSWERS:
            print("サービスが案内している「更新用の URL」を貼り付けてください。{ip} を書くと、そこにグローバル IP が入ります。")
        d["url4"] = _ask("ddns_url", "更新用の URL / Update URL", d["url4"]).strip()
        d["url6"] = _ask("ddns_url6", "IPv6 用の更新 URL(任意)/ IPv6 update URL (optional)", d["url6"]).strip()
    if svc in ("mydns", "duckdns", "cloudflare", "url"):
        d["ipv6"] = _ask_yes("ddns_ipv6", "IPv6 も通知しますか / Also notify IPv6?", bool(d.get("ipv6"))) if svc != "url" else bool(d["url6"])
    dyndns.apply_settings(cfg, d)
    if svc != "none" and not dyndns.configured(cfg):
        print("※ ダイナミック DNS の設定が足りません。あとで管理画面の「設定」で入れてください。")


def setup(args):
    cfg = C.load()
    cfg["mode"] = args.mode
    if args.softether_dir:
        cfg["softether_dir"] = args.softether_dir
    if args.service is not None:
        cfg["softether_service"] = args.service
    print("\n=== VPN Frost SE セットアップ / setup (%s) ===\n" % cfg["mode"])

    port = find_rpc_port(cfg)
    if not port:
        sys.exit("SoftEther の管理用ポートに接続できません / Cannot reach SoftEther (JSON-RPC).")
    cfg["rpc_port"] = port

    # Web 管理画面のパスワード(= SoftEther VPN のサーバー管理パスワード)
    if cfg["mode"] == "new":
        try:
            S.SoftEther("", port).test()
            fresh = True
        except S.SoftEtherError:
            fresh = False
        if fresh:
            pw = _ask_new_password("admin_password", "Web 管理画面のパスワードを決めてください(SoftEther VPN の管理パスワードにもなります)/ New web console password")
            S.SoftEther("", port).call("SetServerPassword", {"PlainTextPassword_str": pw})
            cfg["admin_password"] = pw
    if _ans("admin_password") and not cfg.get("admin_password"):
        cfg["admin_password"] = _ans("admin_password")
    while not cfg.get("admin_password") or not _check_admin(cfg):
        if ANSWERS:
            sys.exit("Web 管理画面のパスワードが違います / Wrong web console password (answers file)")
        cfg["admin_password"] = _tty_pass("Web 管理画面のパスワード(いまの SoftEther VPN の管理パスワード)/ Web console password (current SoftEther VPN admin password)")
        if _check_admin(cfg):
            break
        print("  パスワードが違います / Wrong password")
    se = _se(cfg)

    # 仮想 HUB
    hubs = se.hubs()
    if cfg["mode"] == "new":
        hub = _ask("hub", "仮想 HUB の名前 / Virtual HUB name", cfg.get("hub") or "VPN")
        if hub not in hubs:
            se.create_hub(hub, secrets.token_urlsafe(18))
    else:
        print("仮想 HUB / Virtual HUBs: " + ", ".join(hubs))
        default = cfg.get("hub") if cfg.get("hub") in hubs else (hubs[0] if hubs else "")
        hub = _ask("hub", "IKEv2 をつなぐ仮想 HUB / HUB for IKEv2", default)
        if hub not in hubs:
            sys.exit("その仮想 HUB はありません / No such HUB: " + hub)
    cfg["hub"] = hub
    report = envread.read(se) if cfg["mode"] == "add" else {}
    if report:
        print("\n--- いまの SoftEther VPN の様子 / Current SoftEther VPN ---")
        for line in envread.explain(report, hub):
            print("・" + line)
        print("")

    # ネットワーク
    if cfg["mode"] == "new":
        try:
            se.disable_securenat(hub)
        except S.SoftEtherError:
            pass
        tapdev = cfg.get("tap") or "vfse"
        if not any(b.get("DeviceName_str") == tapdev for b in se.bridges()):
            se.add_tap_bridge(hub, tapdev)
        cfg["tap"] = tapdev
    else:
        cfg["tap"] = ""

    # VPN の端末のアドレスの範囲: LAN などと重ならない値を提案し、ユーザーが決める
    used = net.used_networks(cfg)
    sug = net.suggest(cfg)
    if cfg["mode"] == "new":
        print("\nVPN の端末に配るアドレスの範囲を決めます(LAN と重ならないものを提案しています)。")
        cfg["tap_subnet"] = _ask("tap_subnet", "SoftEther の方式(L2TP/IPsec・OpenVPN・SSTP)の端末 / Range for SoftEther clients",
                                 sug[0] if len(sug) > 0 else cfg["tap_subnet"]).strip()
        cfg["pool"] = _ask("pool", "IKEv2 の端末 / Range for IKEv2 clients",
                           sug[1] if len(sug) > 1 else cfg["pool"]).strip()
    else:
        lan, me = net.lan_network()
        bridged = envread.lan_bridged(report, hub)
        if lan and _ask_yes("ike_lan", "IKEv2 の端末を LAN(%s)と同じネットワークに置きますか / Put IKEv2 clients on the LAN?" % lan, bridged):
            a, b = net.suggest_lan_range(lan, me)
            print("ルーターの DHCP が配る範囲と重ならない範囲にしてください / Use a range outside the router's DHCP range.")
            cfg["pool"] = lan
            cfg["pool_start"] = _ask("pool_start", "IKEv2 の端末に振る範囲の始まり / Start", a).strip()
            cfg["pool_end"] = _ask("pool_end", "IKEv2 の端末に振る範囲の終わり / End", b).strip()
            cfg["ike_lan"] = True
            err = net.check_lan_range(lan, cfg["pool_start"], cfg["pool_end"], me)
            if err:
                sys.exit("振る範囲が正しくありません / Invalid range: " + err)
        else:
            cfg["ike_lan"] = False
            free = [x for x in sug if not net.overlaps(x, [cfg.get("tap_subnet", "")])] or sug
            cfg["pool"] = _ask("pool", "\nIKEv2 の端末に配るアドレスの範囲 / Range for IKEv2 clients",
                               free[0] if free else cfg["pool"]).strip()
    err = None if cfg.get("ike_lan") else \
        net.check_ranges(cfg["pool"], cfg["tap_subnet"] if cfg["mode"] == "new" else "", "", "", used)
    if err:
        sys.exit("アドレスの範囲が正しくないか、LAN と重なっています / Invalid or overlapping range: " + err)

    # VPN の方式: 新しく入れたときは IKEv2。既存の SoftEther に追加したときは、いまの方式を引き継ぐ
    v = vpnmode.capture(cfg, se, cfg["mode"])
    if v["mode"] == "ipsec":
        print("\nSoftEther の L2TP/IPsec(または L2TPv3/IPsec・EtherIP/IPsec)を使っているので、その方式のまま引き継ぎます。")
        print("IKEv2 は、Web 画面の「VPN の方式」で切り替えると使えます(同じポートを使うため、どちらか一方)。")
        print("SoftEther L2TP/IPsec (or L2TPv3/IPsec, EtherIP/IPsec) is in use and is kept. Switch to IKEv2 in the Web UI when needed.")

    # 名前と MyDNS
    # SoftEther のダイナミック DNS(既存の SoftEther に追加したとき、使っていればその名前も受け付ける)
    se_ddns = ""
    if cfg["mode"] == "add":
        try:
            d = ddns.status(cfg)
            se_ddns = (d.get("fqdn") or "").lower() if not d.get("disabled") else ""
        except Exception:  # noqa
            se_ddns = ""
        if se_ddns:
            print("\nSoftEther のダイナミック DNS の名前 / SoftEther DDNS: " + se_ddns)
            print("この名前でも IKEv2 でつながるようにします(いまの端末はそのまま使えます)。")
    print("\nサーバーのアドレスを入れてください。端末が外からつなぐときのアドレスです。")
    print("ふつうはダイナミック DNS の名前(例: myvpn.mydns.jp)を入れます。固定のグローバル IP アドレスがあるときは、")
    print("その IP アドレスか、それを指す自分のドメインでもかまいません。")
    cfg["fqdn"] = _ask("fqdn", "サーバーのアドレス(例: myvpn.mydns.jp)/ Server address",
                       cfg.get("fqdn", "") or se_ddns).strip().lower()
    fixed_ip = certs.is_ip(cfg["fqdn"])
    if not fixed_ip and not re.match(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$", cfg["fqdn"]):
        sys.exit("名前が正しくありません / Invalid host name")
    cfg["alt_names"] = [se_ddns] if se_ddns and se_ddns != cfg["fqdn"] else []
    _setup_ddns(cfg, fixed_ip)
    d = dyndns.settings(cfg)

    # 証明書
    if fixed_ip:
        cfg["cert_mode"] = "ownca"
    else:
        print("\n証明書 / Certificate:")
        print("  1) 自前CA(おすすめ。端末に CA 証明書を一度入れる)/ Own CA (recommended)")
        print("  2) Let's Encrypt(端末側の作業なし。発行数の制限あり)/ Let's Encrypt")
        c = _ask("cert", "番号 / Number", "2" if cfg["cert_mode"] == "letsencrypt" else "1")
        cfg["cert_mode"] = "letsencrypt" if c in ("2", "letsencrypt") else "ownca"
    if cfg["cert_mode"] == "letsencrypt":
        if d["service"] in dyndns.DNS01:
            le_dns = _ans("le_dns")
            name = dyndns.LABELS[d["service"]]
            use = _ask_yes("le_dns" if le_dns is not None else "le_mydns",
                           "%s の DNS 認証を使いますか(80番ポート不要)/ Use %s DNS-01?" % (name, name))
            cfg["le_challenge"] = "dns" if use else "http"
        else:
            cfg["le_challenge"] = "http"
            if mfs.present():
                print("Multi Frost Server と同じ機械では 80 番ポートが使えないので、自前CA にします"
                      "(Let's Encrypt は、ダイナミック DNS を MyDNS.jp・DuckDNS・Cloudflare にすると使えます)。")
                cfg["cert_mode"] = "ownca"
            else:
                print("Let's Encrypt は 80 番ポートで認証します(ルーターで TCP 80 をこのサーバーへ転送してください)。")
        cfg["le_email"] = _ask("le_email", "メールアドレス(任意)/ E-mail (optional)", cfg.get("le_email", ""))

    # 端末に配る DNS: 初期値は LAN の DHCP サーバー(ふつうはルーター)が配っている DNS
    default_dns = ",".join(cfg.get("dns") or dhcpdns.lookup(use_cache=False))
    dns = _ask("dns", "端末に配る DNS / DNS for clients", default_dns)
    cfg["dns"] = [d.strip() for d in dns.split(",") if d.strip()] or dhcpdns.lookup(use_cache=False)
    C.save(cfg)

    if d["service"] != "none" and dyndns.configured(cfg):
        st = dyndns.notify(cfg, force=True)
        print("%s: %s" % (dyndns.LABELS[d["service"]],
                          "OK" if st and st.get("ok") else "失敗 / failed %s" % (st or {}).get("results")))

    print("\n証明書を用意しています / Preparing certificates ...")
    try:
        certs.setup(cfg)
    except Exception as e:
        print("証明書の用意に失敗しました / Certificate failed: %s" % e)
        CERT_NOTE["le_failed"] = certs.short_error(e)[-300:]
        if cfg["cert_mode"] == "letsencrypt" and _ask_yes("cert_fallback", "自前CA に切り替えて続けますか / Fall back to own CA?"):
            certs.setup(cfg, "ownca")
        else:
            sys.exit(1)
    cfg = C.load()

    if ANSWERS:
        if _ans("first_user") and not any(u.get("Name_str", "").lower() == _ans("first_user").lower() for u in se.users(hub)):
            se.create_user(hub, _ans("first_user"), _ask_new_password("first_password", ""))
    elif not se.users(hub) and _yes("\n最初のユーザーを作りますか / Create the first user?"):
        name = _tty_input("ユーザー名 / User name")
        se.create_user(hub, name, _new_password("パスワード / Password"))

    apply(cfg)
    enable_units(cfg)
    # 選んだ方式で動かす(IKEv2 なら strongSwan を、L2TP/IPsec など なら SoftEther 側を)
    vpnmode.apply(cfg, se)
    sync.run(cfg, force=True)
    try:
        os.unlink(SETUP_FILE)          # ブラウザでの初期設定を待っていた印を消す
    except FileNotFoundError:
        pass
    print_summary(cfg)


SETUP_FILE = os.path.join(C.STATE_DIR, "setup.json")


def setup_wait(args):
    """ブラウザで初期設定するための準備: 設定コードを決めて表示する(コードそのものは保存しない)。"""
    import hashlib
    code = "%04d-%04d" % (secrets.randbelow(10000), secrets.randbelow(10000))
    data = {"mode": args.mode, "softether_dir": args.softether_dir, "service": args.service or "",
            "code_sha256": hashlib.sha256(code.encode()).hexdigest(), "created": time.time()}
    C.write_private(SETUP_FILE, json.dumps(data))
    lan, vpn = _web_addrs()
    B, Y, C_, R = "\033[1m", "\033[1;33m", "\033[1;36m", "\033[0m"
    if not sys.stdout.isatty():
        B = Y = C_ = R = ""
    print("")
    print("=" * 64)
    print("  ここからはブラウザで設定します / Continue in your browser")
    print("")
    print("  1. 同じ LAN のパソコンかスマホのブラウザで、次のアドレスを開きます")
    for ip in lan[:3]:
        print("       " + C_ + "https://%s:9443/" % ip + R)
    for ip in vpn[:1]:
        print("       https://%s:9443/  (VPN 接続中の端末から開くとき)" % ip)
    print("     証明書の警告が出たら、そのまま進んでください。")
    print("     The browser warns about the certificate; continue anyway.")
    print("")
    print("  2. 次の「設定コード」をブラウザに入れます / Enter this setup code:")
    print("")
    print("       " + Y + "+-----------------+" + R)
    print("       " + Y + "|                 |" + R)
    print("       " + Y + "|    " + B + code + R + Y + "    |" + R)
    print("       " + Y + "|                 |" + R)
    print("       " + Y + "+-----------------+" + R)
    print("")
    print("     この画面は閉じずに、コードを控えておいてください。")
    print("     コードを忘れたら、同じ 1 行の導入をもう一度実行すると新しいコードが出ます。")
    print("=" * 64)


def _web_addrs():
    """Web 画面を開くアドレス(LAN 側と、VPN 接続中の端末から開く側)。"""
    lan, vpn = [], []
    r = subprocess.run(["ip", "-o", "-4", "addr", "show"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) < 4 or parts[1] == "lo":
            continue
        ip = parts[3].split("/")[0]
        (vpn if parts[1].startswith("tap_") else lan).append(ip)
    if not lan and not vpn:
        lan = _local_ips()
    return lan, vpn


def _check_admin(cfg):
    try:
        _se(cfg).test()
        return True
    except S.SoftEtherError:
        return False


def _local_ips():
    r = subprocess.run(["hostname", "-I"], capture_output=True, text=True)
    return [ip for ip in r.stdout.split() if ":" not in ip]


CERT_NOTE = {}


def print_summary(cfg):
    lan, _vpn = _web_addrs()
    print("\n=== 完了 / Done ===")
    print("Web UI: " + "  ".join("https://%s:%d/" % (ip, cfg["web_port"]) for ip in lan[:3]))
    if cfg.get("cert_mode") == "letsencrypt":
        print("証明書: 「Let's Encrypt」を取得しました / Certificate: Let's Encrypt")
    elif CERT_NOTE.get("le_failed"):
        print("証明書: Let's Encrypt を取得できなかったので、「自前CA」にしました / Certificate: own CA (Let's Encrypt failed)")
        print("  理由 / Reason: %s" % CERT_NOTE["le_failed"])
    else:
        print("証明書: 「自前CA」を作りました / Certificate: own CA")
    print("ログインは Web 管理画面のパスワードです(SoftEther VPN の管理パスワードと同じ)/ Log in with the web console password.")
    print("ルーターで次のポートをこのサーバーへ転送してください / Forward these ports to this server:")
    print("  UDP 500, UDP 4500(IKEv2 / L2TP/IPsec など)")
    print("  TCP 443 / 992 / 5555, UDP 1194(SoftEther / SSTP / OpenVPN を使う場合)")


# ---------------- その他のコマンド ----------------
def cmd_status(args):
    cfg = C.load()
    out = {"version": __version__, "mode": cfg["mode"], "hub": cfg["hub"], "fqdn": cfg["fqdn"],
           "ddns": dyndns.public_view(cfg),
           "cert": certs.info(cfg), "status": C.load_status(), "ikev2_sessions": W.list_sas()}
    print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_user(args):
    cfg = C.load()
    se = _se(cfg)
    if args.action == "list":
        for u in se.users(cfg["hub"]):
            print("%-24s %s" % (u["Name_str"], u.get("Realname_utf", "")))
    elif args.action == "add":
        exp, err = users.parse_expires(args.expires or "")
        if err:
            sys.exit(users.REASONS[err].replace("登録をスキップしました", "登録できません"))
        se.create_user(cfg["hub"], args.name, args.password or _new_password("パスワード / Password"), expires=exp)
        sync.run(cfg)
    elif args.action == "import":
        # まとめて登録: vfse user import ファイル.csv(列: ユーザー名, パスワード, 表示名, メモ, 有効期限)
        if not args.name:
            sys.exit("CSV ファイルを指定してください / Give a CSV file")
        with open(args.name, "rb") as f:
            rows = users.parse_csv(users.decode(f.read()))
        res = users.import_rows(se, cfg["hub"], rows)
        if res["added"]:
            sync.run(cfg)
        print("登録しました: %d 人 / Added: %d" % (len(res["added"]), len(res["added"])))
        for s_ in res["skipped"]:
            print(s_["message"])
    elif args.action == "passwd":
        se.set_user(cfg["hub"], args.name, password=args.password or _new_password("パスワード / Password"))
        sync.run(cfg)
    elif args.action == "del":
        se.delete_user(cfg["hub"], args.name)
        sync.run(cfg)


def cmd_profile(args):
    cfg = C.load()
    name, _mime, data = profiles.build(cfg, args.user, args.os, args.lang)
    out = args.output or name
    with open(out, "wb") as f:
        f.write(data)
    print(out)


def _cert_renew(cfg):
    if cfg["cert_mode"] == "ownca":
        certs.issue_own(W.server_names(cfg))
        certs.deploy(cfg)
    else:
        r = subprocess.run(["certbot", "renew", "--cert-name", certs.LE_NAME, "--force-renewal"],
                           capture_output=True, text=True, timeout=900)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout or "certbot").strip()[-600:])


def cmd_cert(args):
    cfg = C.load()
    if args.action == "status":
        print(json.dumps(certs.info(cfg), ensure_ascii=False, indent=2))
    elif args.action in ("switch", "renew") and args.job:
        # Web UI から頼まれた操作。進み具合と結果をファイルに残す
        mode = args.mode or cfg["cert_mode"]
        os.environ["VFSE_NO_WEB_RESTART"] = "1"
        certs.job_write(action=args.action, mode=mode, state="running", error="",
                        step="le" if mode == "letsencrypt" else "own")
        try:
            if args.challenge:
                cfg["le_challenge"] = args.challenge
            if args.action == "switch":
                certs.setup(cfg, mode)
            else:
                _cert_renew(cfg)
        except Exception as e:  # noqa
            certs.job_write(state="failed", error=certs.short_error(e))
            sys.exit(1)
        # 結果を画面に届けてから、Web 画面を入れ直す(証明書が入れ替わるため。画面は自動で読み込み直す)
        certs.job_write(state="ok", mode=C.load()["cert_mode"], reload=True)
        time.sleep(6)
        subprocess.run(["systemctl", "try-restart", "vfse-web.service"], capture_output=True)
    elif args.action == "switch":
        if args.challenge:
            cfg["le_challenge"] = args.challenge
        certs.setup(cfg, args.mode)
    elif args.action == "renew":
        _cert_renew(cfg)
    elif args.action == "deploy":
        certs.deploy(cfg)
    elif args.action == "export-ca-key":
        with open(certs.CA_KEY, encoding="utf-8") as f:
            sys.stdout.write(f.read())
    elif args.action == "remove-ca-key":
        os.unlink(certs.CA_KEY)
        print("CA の秘密鍵を削除しました / CA private key removed")
    elif args.action == "import-ca-key":
        data = sys.stdin.read()
        C.write_private(certs.CA_KEY, data)


def cmd_mydns(args):
    cfg = C.load()
    if args.action == "notify":
        st = dyndns.notify(cfg, force=args.force)
        print(json.dumps(st, ensure_ascii=False))
    elif args.action == "acme-auth":
        dyndns.acme("REGIST")
    elif args.action == "acme-cleanup":
        dyndns.acme("DELETE")


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    p = argparse.ArgumentParser(prog="vfse", description="VPN Frost SE")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("--mode", choices=["new", "add"], default="new")
    s.add_argument("--softether-dir")
    s.add_argument("--service")
    s.add_argument("--answers", help="答えファイル(JSON)。端末なしで最後まで進める")
    sw = sub.add_parser("setup-wait")
    sw.add_argument("--mode", choices=["new", "add"], required=True)
    sw.add_argument("--softether-dir", default="")
    sw.add_argument("--service", default=None)
    sub.add_parser("status")
    sub.add_parser("version")
    sub.add_parser("sync")
    sub.add_parser("watchdog")
    sub.add_parser("net-up")
    sub.add_parser("apply")
    sub.add_parser("net-rollback")
    w = sub.add_parser("web")
    w.add_argument("--port", type=int)
    u = sub.add_parser("user")
    u.add_argument("action", choices=["list", "add", "passwd", "del", "import"])
    u.add_argument("name", nargs="?", help="ユーザー名(import のときは CSV ファイル)")
    u.add_argument("--password")
    u.add_argument("--expires", help="有効期限 yyyymmdd(空なら無期限)")
    pr = sub.add_parser("profile")
    pr.add_argument("user")
    pr.add_argument("os", choices=["ios", "mac", "windows", "android", "linux"])
    pr.add_argument("--lang", default="ja", choices=["ja", "en"])
    pr.add_argument("-o", "--output")
    c = sub.add_parser("cert")
    c.add_argument("action", choices=["status", "switch", "renew", "deploy", "export-ca-key", "remove-ca-key",
                                      "import-ca-key"])
    c.add_argument("mode", nargs="?", choices=["ownca", "letsencrypt"])
    c.add_argument("--challenge", choices=["dns", "mydns", "http"])
    c.add_argument("--job", action="store_true", help=argparse.SUPPRESS)
    for name in ("mydns", "ddns"):        # mydns は前の版からの名前(タイマー・certbot の更新設定が使う)
        m = sub.add_parser(name)
        m.add_argument("action", choices=["notify", "acme-auth", "acme-cleanup"])
        m.add_argument("--force", action="store_true")
    up = sub.add_parser("upnp")
    up.add_argument("action", choices=["add", "remove", "check"])
    a = p.parse_args(argv)

    if a.cmd == "version":
        print(__version__)
    elif a.cmd == "setup":
        if a.answers:
            with open(a.answers, encoding="utf-8-sig") as f:
                ANSWERS.update(json.load(f))
        setup(a)
    elif a.cmd == "setup-wait":
        setup_wait(a)
    elif a.cmd == "status":
        cmd_status(a)
    elif a.cmd == "sync":
        users, skipped, changed = sync.run()
        print("users=%d skipped=%d changed=%s" % (len({n.lower() for n, _ in users}), len(skipped), changed))
    elif a.cmd == "watchdog":
        watchdog.run()
    elif a.cmd == "net-up":
        sys.exit(0 if net.up(C.load()) else 1)
    elif a.cmd == "apply":
        reapply(C.load())
    elif a.cmd == "net-rollback":
        from . import netui
        print("rolled back" if netui.rollback() else "nothing to roll back")
    elif a.cmd == "web":
        from . import web
        web.serve(a.port)
    elif a.cmd == "user":
        cmd_user(a)
    elif a.cmd == "profile":
        cmd_profile(a)
    elif a.cmd == "cert":
        cmd_cert(a)
    elif a.cmd in ("mydns", "ddns"):
        cmd_mydns(a)
    elif a.cmd == "upnp":
        from . import upnp
        try:
            r = {"add": lambda: upnp.add_all(C.load()), "remove": upnp.remove_all, "check": upnp.line_check}[a.action]()
            print(json.dumps(r, ensure_ascii=False, indent=2))
        except upnp.UPnPError as e:
            sys.exit("UPnP: %s" % e)


if __name__ == "__main__":
    main()
