"""実機がなくても確認できる部分のテスト: python3 -m unittest discover -s tests"""
import os
import plistlib
import sys
import tempfile
import unittest
import zipfile
import io

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
os.environ.setdefault("VFSE_ETC_DIR", tempfile.mkdtemp())
os.environ.setdefault("VFSE_STATE_DIR", tempfile.mkdtemp())

from vfse import config as C, guides, net, profiles, softether as S, strongswan as W  # noqa: E402


def cfg(**kw):
    c = C.load()
    c.update({"fqdn": "vpn.example.jp", "cert_mode": "letsencrypt"})
    c.update(kw)
    return c


class T(unittest.TestCase):
    def test_nt_hash(self):
        # SoftEther の GetUser が返す NtLmSecureHash_bin("Secret123")
        self.assertEqual(S.nt_hash_hex({"NtLmSecureHash_bin": "Y2R5ZfE1RMZVHV/bf/0T4A=="}),
                         "63647965f13544c6551d5fdb7ffd13e0")
        self.assertEqual(S.nt_hash_hex({}), "")

    def test_expire(self):
        self.assertFalse(S.is_expired({"Expires_dt": "1970-01-01T09:00:00.000Z"}))
        self.assertTrue(S.is_expired({"Expires_dt": "2019-12-31T15:00:00.000Z"}))
        self.assertFalse(S.is_expired({"Expires_dt": "2999-01-01T00:00:00.000Z"}))

    def test_swanctl(self):
        conn = W.render_conn(cfg())
        self.assertIn('id = "vpn.example.jp"', conn)
        self.assertIn("eap-mschapv2", conn)
        sec = W.render_secrets([("alice", "00" * 16)])
        self.assertIn('id = "alice"', sec)
        self.assertIn("secret = 0x" + "00" * 16, sec)
        self.assertTrue(W.USERNAME_RE.match("taro.yamada"))
        self.assertFalse(W.USERNAME_RE.match('a"b'))

    def test_profiles(self):
        c = cfg()
        p = plistlib.loads(profiles.mobileconfig(c, "alice"))
        vpn = p["PayloadContent"][0]
        self.assertEqual(vpn["VPNType"], "IKEv2")
        self.assertEqual(vpn["IKEv2"]["RemoteAddress"], "vpn.example.jp")
        for os_name in ("windows", "android", "linux"):
            _, _, data = profiles.build(c, "alice", os_name)
            names = zipfile.ZipFile(io.BytesIO(data)).namelist()
            self.assertIn("README.txt", names)

    def test_guides(self):
        for lang in ("ja", "en"):
            for own in ("ownca", "letsencrypt"):
                for os_name in ("windows", "android", "linux"):
                    self.assertIn("vpn.example.jp", guides.guide(cfg(cert_mode=own), "alice", os_name, lang))

    def test_nft(self):
        n = net.render_nft(cfg(mode="new", tap="vfse"))
        self.assertIn("masquerade", n)
        self.assertIn('oifname "tap_vfse"', n)
        d = net.render_dnsmasq(cfg(mode="new", tap="vfse"))
        self.assertIn("dhcp-option=option:router,10.210.0.1", d)


if __name__ == "__main__":
    unittest.main()


class T2(unittest.TestCase):
    def test_names_and_conns(self):
        c = cfg(fqdn="ms-vpn.mydns.jp", alt_names=["vpn123.softether.net", "MS-VPN.mydns.jp", "203.0.113.5"])
        self.assertEqual(W.server_names(c), ["ms-vpn.mydns.jp", "vpn123.softether.net", "203.0.113.5"])
        conn = W.render_conn(c)
        self.assertIn("    vfse-ikev2 {", conn)
        self.assertIn("    vfse-ikev2-2 {", conn)
        self.assertIn('id = "203.0.113.5"', conn)
        self.assertEqual(conn.count("pools = vfse-pool"), 3)

    def test_dhcp_parse(self):
        import struct
        from vfse import dhcpdns
        xid = 0x12345678
        pkt = dhcpdns._inform_packet(xid, b"\x01\x02\x03\x04\x05\x06", "192.168.16.35")
        self.assertEqual(len(pkt), 240 + 8)
        # DHCPACK に見立てた返事(DNS 2 つ)
        ack = bytearray(pkt[:240]) + b"\x35\x01\x05" + b"\x06\x08" + bytes([192, 168, 16, 5, 192, 168, 16, 1]) + b"\xff"
        ack[0] = 2
        self.assertEqual(dhcpdns._parse_dns(bytes(ack), xid), ["192.168.16.5", "192.168.16.1"])
        self.assertIsNone(dhcpdns._parse_dns(bytes(ack), xid + 1))
        self.assertTrue(dhcpdns._ok("192.168.16.1"))
        self.assertFalse(dhcpdns._ok("127.0.0.1"))
        self.assertEqual(struct.unpack("!I", pkt[4:8])[0], xid)

    def test_vpnmode_wanted(self):
        from vfse import vpnmode
        c = cfg(hub="VPN", vpn={"mode": "ipsec", "l2tp": True, "etherip": False, "psk": "abcdefgh",
                                "l2tp_hub": "", "openvpn": False, "openvpn_ports": "1194, 1195", "sstp": True})
        w = vpnmode.wanted(c)
        self.assertFalse(w["ikev2"])
        self.assertTrue(w["l2tp_ipsec"])
        self.assertEqual(w["l2tp_hub"], "VPN")
        self.assertEqual(w["openvpn_ports"], "1194,1195")
        c["vpn"]["mode"] = "ikev2"
        w = vpnmode.wanted(c)
        self.assertTrue(w["ikev2"])
        self.assertFalse(w["l2tp_ipsec"])

    def test_ddns_disabled_flag(self):
        from vfse import ddns
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "vpn_server.config"), "w", encoding="utf-8-sig") as f:
            f.write("declare root\n{\n\tdeclare DDnsClient\n\t{\n\t\tbool Disabled true\n\t\tstring LocalHostname vm\n\t}\n}\n")
        self.assertTrue(ddns.disabled({"softether_dir": d}))


class T3(unittest.TestCase):
    def test_ranges(self):
        self.assertIsNone(net.check_ranges("10.211.0.0/24", "10.210.0.0/24", "10.210.0.10", "10.210.0.254", ["192.168.16.0/24"]))
        self.assertEqual(net.check_ranges("10.211.0.0/24", "10.211.0.0/25", "", "", []), "range_overlap_self")
        self.assertTrue(net.check_ranges("192.168.16.0/24", "10.210.0.0/24", "", "", ["192.168.16.0/24"]).startswith("range_overlap_lan"))
        self.assertEqual(net.check_ranges("10.211.0.0/24", "10.210.0.0/24", "10.210.0.1", "10.210.0.50", []), "bad_dhcp_range")
        self.assertEqual(net.check_ranges("8.8.8.0/24", "", "", "", []), "bad_range")

    def test_dnsmasq_range(self):
        c = cfg(mode="new", tap="vfse", tap_subnet="10.220.0.0/24", dhcp_start="10.220.0.100", dhcp_end="10.220.0.150", dhcp_lease_hours=6)
        txt = net.render_dnsmasq(c)
        self.assertIn("dhcp-range=10.220.0.100,10.220.0.150,255.255.255.0,6h", txt)
        self.assertTrue(net.dhcp_on(c))
        c["dhcp_enabled"] = False
        self.assertFalse(net.dhcp_on(c))


class T4(unittest.TestCase):
    """v0.3.5: 実物のアダプターだけを出す / Multi Frost Server が受け持つアダプター"""

    def test_physical(self):
        import tempfile
        from vfse import netui
        d = tempfile.mkdtemp()
        for name, phys in (("eth0", True), ("wlan0", True), ("veth7114a9b", False), ("docker0", False)):
            os.makedirs(os.path.join(d, name))
            if phys:
                os.makedirs(os.path.join(d, name, "device"))
        os.environ["VFSE_SYS_NET"] = d
        try:
            self.assertTrue(netui.physical("eth0"))
            self.assertTrue(netui.physical("wlan0"))
            self.assertFalse(netui.physical("veth7114a9b"))
            self.assertFalse(netui.physical("docker0"))
        finally:
            del os.environ["VFSE_SYS_NET"]

    def test_mfs(self):
        import importlib
        import tempfile
        from vfse import mfs
        d = tempfile.mkdtemp()
        os.environ["VFSE_MFS_DIR"] = os.path.join(d, "none")
        importlib.reload(mfs)
        self.assertFalse(mfs.present())
        self.assertFalse(mfs.managed("eth0"))
        os.environ["VFSE_MFS_DIR"] = d
        importlib.reload(mfs)
        self.assertTrue(mfs.managed("eth0"))
        self.assertTrue(mfs.managed("wlan0"))
        self.assertFalse(mfs.managed("eth1"))
        del os.environ["VFSE_MFS_DIR"]
        importlib.reload(mfs)


class T5(unittest.TestCase):
    """v0.3.6: ユーザーのまとめて登録と有効期限"""

    def test_expires(self):
        from vfse import users
        self.assertEqual(users.parse_expires(""), (users.NO_EXPIRE, ""))
        for s in ("20991231", "2099-12-31", "2099/12/31"):
            v, err = users.parse_expires(s)
            self.assertEqual(err, "")
            self.assertTrue(v.startswith("2099-12-31") or v.startswith("2099-12-3") or v.startswith("2100-01-01"), v)
        self.assertEqual(users.parse_expires("20200101")[1], "expired")
        self.assertEqual(users.parse_expires("2099131")[1], "bad_expires")
        self.assertEqual(users.parse_expires("20991340")[1], "bad_expires")
        self.assertEqual(users.parse_expires("abc")[1], "bad_expires")
        self.assertEqual(users.show_expires(users.NO_EXPIRE), "")

    def test_parse_and_check(self):
        from vfse import users
        text = ("# 説明の行、カンマ入り\r\n"
                "ユーザー名,パスワード,表示名,メモ,有効期限\r\n"
                "tanaka,Abcd1234xyz,田中 太郎,\"営業部, 東京\",\r\n"
                "old,Abcd1234xyz,,,\r\n"
                "nopw,,,,\r\n"
                "short,abc,,,\r\n"
                "bad name,Abcd1234xyz,,,\r\n"
                "dup,Abcd1234xyz,,,\r\n"
                "DUP,Abcd1234xyz,,,\r\n"
                "exp,Abcd1234xyz,,,20200101\r\n"
                "badexp,Abcd1234xyz,,,2099-13-01\r\n"
                ",Abcd1234xyz,,,\r\n"
                "suzuki,Efgh5678uvw,鈴木 花子,,20991231\r\n")
        rows = users.parse_csv(text)
        self.assertEqual(rows[0]["line"], 3)
        self.assertEqual(rows[0]["note"], "営業部, 東京")
        ok, skipped = users.check(rows, {"old"})
        self.assertEqual([r["name"] for r in ok], ["tanaka", "suzuki"])
        got = {(r["name"], reason) for r, reason, _ in skipped}
        self.assertEqual(got, {("old", "exists"), ("nopw", "no_password"), ("short", "short_password"),
                               ("bad name", "bad_name"), ("dup", "dup"), ("DUP", "dup"), ("exp", "expired"),
                               ("badexp", "bad_expires"), ("", "no_name")})
        m = users.message(4, "old", "exists")
        self.assertEqual(m, "スキップ：同一ユーザー名があるため登録をスキップしました。行：4 ユーザー名：old")

    def test_tab_and_sjis(self):
        from vfse import users
        rows = users.parse_csv(users.decode("a1\tAbcd1234xyz\t表示\tメモ\t\n".encode("cp932")))
        self.assertEqual((rows[0]["name"], rows[0]["realname"], rows[0]["line"]), ("a1", "表示", 1))


class T6(unittest.TestCase):
    """ダイナミック DNS(MyDNS 以外にも対応)"""

    def setUp(self):
        from vfse import dyndns
        self.D = dyndns
        self.calls = []
        self._get = dyndns._get
        self._ip = dyndns.public_ip

        def fake_get(url, headers=None, data=None, timeout=20):
            self.calls.append((url, headers or {}, data))
            if "duckdns" in url:
                return 200, "OK"
            if "/nic/update" in url:
                return 200, "good 203.0.113.5"
            return 200, "ok"
        dyndns._get = fake_get
        dyndns.public_ip = lambda v6=False: "2001:db8::5" if v6 else "203.0.113.5"
        C.update_status(ddns={})

    def tearDown(self):
        self.D._get = self._get
        self.D.public_ip = self._ip

    def test_compat_and_guess(self):
        D = self.D
        c = cfg(fqdn="myvpn.mydns.jp")
        c.pop("ddns", None)
        c["mydns"].update(enabled=True, master_id="mydns123", password="pw")
        self.assertEqual(D.settings(c)["service"], "mydns")      # 前の版の設定は MyDNS
        c["mydns"]["enabled"] = False
        self.assertEqual(D.settings(c)["service"], "none")
        self.assertEqual(D.guess("a.duckdns.org"), ("duckdns", ""))
        self.assertEqual(D.guess("x.ddns.net"), ("dyndns2", "noip"))
        self.assertEqual(D.guess("vpn.example.jp"), ("", ""))
        self.assertEqual(D.duck_domain(cfg(fqdn="myvpn.duckdns.org")), "myvpn")

    def test_apply_and_challenge(self):
        D = self.D
        c = cfg(fqdn="myvpn.duckdns.org", le_challenge="mydns")
        d = D.settings(c)
        d.update(service="duckdns", duckdns_token="tok")
        D.apply_settings(c, d)
        self.assertFalse(c["mydns"]["enabled"])
        self.assertEqual(D.le_challenge(c), "dns")                # 前の版の "mydns" は dns と同じ
        d["service"] = "dyndns2"
        D.apply_settings(c, d)
        self.assertEqual(c["le_challenge"], "http")              # DNS 認証が使えないサービスは 80 番
        self.assertEqual(D.le_challenge(c), "http")

    def test_notify_services(self):
        D = self.D
        c = cfg(fqdn="myvpn.duckdns.org")
        d = D.settings(c)
        d.update(service="duckdns", duckdns_token="tok", ipv6=True)
        D.apply_settings(c, d)
        st = D.notify(c, force=True)
        self.assertTrue(st["ok"])
        self.assertIn("domains=myvpn", self.calls[0][0])
        self.assertIn("ipv6=2001", self.calls[1][0])
        # 変わっていなければ通知しない
        n = len(self.calls)
        D.notify(c)
        self.assertEqual(len(self.calls), n)
        # dyndns2(No-IP)は IPv4 だけ、Basic 認証
        c = cfg(fqdn="x.ddns.net")
        d = D.settings(c)
        d.update(service="dyndns2", dyndns2_user="u", dyndns2_password="p", ipv6=True)
        D.apply_settings(c, d)
        self.calls.clear()
        st = D.notify(c, force=True)
        self.assertTrue(st["ok"])
        self.assertEqual(len(self.calls), 1)
        self.assertIn("dynupdate.no-ip.com/nic/update?hostname=x.ddns.net&myip=203.0.113.5", self.calls[0][0])
        self.assertTrue(self.calls[0][1]["Authorization"].startswith("Basic "))
        # 更新用 URL
        c = cfg(fqdn="vpn.example.jp")
        d = D.settings(c)
        d.update(service="url", url4="https://ddns.example.com/u?k=1&ip={ip}")
        D.apply_settings(c, d)
        self.calls.clear()
        self.assertTrue(D.notify(c, force=True)["ok"])
        self.assertEqual(self.calls[0][0], "https://ddns.example.com/u?k=1&ip=203.0.113.5")
        self.assertIsNone(D.notify(cfg(fqdn="vpn.example.jp", ddns={"service": "none"})))

    def test_renewal_sync(self):
        from vfse import certs
        D = self.D
        path = os.path.join(tempfile.mkdtemp(), "vfse.conf")
        with open(path, "w") as f:
            f.write("version = 2.1.0\narchive_dir = /x\n\n[renewalparams]\naccount = abc\n"
                    "authenticator = manual\nmanual_auth_hook = /usr/local/sbin/vfse mydns acme-auth\n"
                    "manual_cleanup_hook = /usr/local/sbin/vfse mydns acme-cleanup\npref_challs = dns-01,\n"
                    "server = https://acme-v02.api.letsencrypt.org/directory\n")
        old = certs.LE_RENEWAL
        certs.LE_RENEWAL = path
        try:
            c = cfg(fqdn="x.ddns.net")
            d = D.settings(c)
            d.update(service="dyndns2")
            D.apply_settings(c, d)
            self.assertTrue(certs.le_renewal_sync(c))
            txt = open(path).read()
            self.assertIn("authenticator = standalone", txt)
            self.assertNotIn("manual_auth_hook", txt)
            self.assertIn("account = abc", txt)
            self.assertIn("server = https://acme-v02", txt)
            self.assertFalse(certs.le_renewal_sync(c))             # 2 回目は変えない
            d.update(service="mydns")
            D.apply_settings(c, d)
            c["le_challenge"] = "dns"
            self.assertTrue(certs.le_renewal_sync(c))
            self.assertIn("manual_auth_hook = /usr/local/sbin/vfse mydns acme-auth", open(path).read())
        finally:
            certs.LE_RENEWAL = old


class T7(unittest.TestCase):
    """v0.3.9: L2TP の仮想 HUB・MSS・受け取りの範囲・この画面の接続の方式"""

    class SE:
        def __init__(self, l2tp_hub="DEFAULT", hubs=None):
            self.l2tp_hub = l2tp_hub
            self._hubs = hubs if hubs is not None else {"DEFAULT": 0, "VPN": 3}

        def ipsec(self):
            return {"L2TP_IPsec_bool": False, "EtherIP_IPsec_bool": False, "L2TP_Raw_bool": False,
                    "IPsec_Secret_str": "vpn", "L2TP_DefaultHub_str": self.l2tp_hub}

        def openvpn_sstp(self):
            return {"EnableOpenVPN_bool": True, "OpenVPNPortList_str": "1194", "EnableSSTP_bool": True}

        def hubs(self):
            return list(self._hubs)

        def hub_users(self):
            return dict(self._hubs)

    def test_capture_hub(self):
        from vfse import vpnmode
        c = cfg(hub="VPN", mode="new")
        c.pop("vpn", None)
        self.assertEqual(vpnmode.capture(c, self.SE(), "new")["l2tp_hub"], "VPN")     # DEFAULT を引き継がない
        c = cfg(hub="VPN", mode="add")
        c.pop("vpn", None)
        self.assertEqual(vpnmode.capture(c, self.SE("OFFICE", {"OFFICE": 2, "VPN": 0}), "add")["l2tp_hub"], "OFFICE")
        c.pop("vpn", None)
        self.assertEqual(vpnmode.capture(c, self.SE("GONE", {"VPN": 0}), "add")["l2tp_hub"], "VPN")

    def test_repair_hub(self):
        from vfse import vpnmode
        c = cfg(hub="VPN", mode="new", vpn=dict(vpnmode.defaults(), l2tp_hub="DEFAULT"))
        self.assertTrue(vpnmode.repair_l2tp_hub(c, self.SE()))
        self.assertEqual(c["vpn"]["l2tp_hub"], "VPN")
        self.assertFalse(vpnmode.repair_l2tp_hub(c, self.SE()))                    # 2 回目は何もしない
        # DEFAULT にユーザーがいる(自分で使っている)ときは変えない
        c = cfg(hub="VPN", mode="new", vpn=dict(vpnmode.defaults(), l2tp_hub="DEFAULT"))
        self.assertFalse(vpnmode.repair_l2tp_hub(c, self.SE(hubs={"DEFAULT": 2, "VPN": 1})))
        # 既存の SoftEther に追加した環境は変えない
        c = cfg(hub="VPN", mode="add", vpn=dict(vpnmode.defaults(), l2tp_hub="DEFAULT"))
        self.assertFalse(vpnmode.repair_l2tp_hub(c, self.SE()))

    def test_mss_and_replay(self):
        from vfse import net, strongswan as W
        c = cfg(pool="10.211.0.0/24", tap="", mode="new")
        txt = net.render_nft(c)
        self.assertIn("maxseg size > 1300 tcp option maxseg size set 1300", txt)
        self.assertNotIn("1360", txt)
        self.assertIn("hook input", txt)                 # このサーバー自身とのやり取りも
        self.assertIn("hook output", txt)
        self.assertEqual(txt.count("maxseg size set 1300"), 4)
        c["mss"] = 1280
        self.assertIn("set 1280", net.render_nft(c))
        c["mss"] = 9000
        self.assertEqual(net.mss_value(c), 1300)
        self.assertIn("replay_window = 1024", W.render_conn(cfg(pool="10.211.0.0/24")))

    def test_client_via(self):
        from vfse.web import _client_via
        c = cfg(pool="10.211.0.0/24", tap="vfse", tap_subnet="10.210.0.0/24", pool_start="", pool_end="")
        self.assertEqual(_client_via("10.211.0.5", c), "ikev2")
        self.assertEqual(_client_via("::ffff:10.210.0.20", c), "softether")
        self.assertEqual(_client_via("192.168.5.20", c), "")
        c.update(pool="192.168.5.0/24", pool_start="192.168.5.200", pool_end="192.168.5.220")
        self.assertEqual(_client_via("192.168.5.210", c), "ikev2")
        self.assertEqual(_client_via("192.168.5.20", c), "")


class T8(unittest.TestCase):
    """v0.3.10: Cloudflare のダイナミック DNS(API は偽物でためす)"""

    def setUp(self):
        import json as J
        from vfse import dyndns
        self.D, self.calls = dyndns, []
        self.records = {"A": [{"id": "r1", "name": "vpn.example.co.jp", "type": "A", "content": "198.51.100.1", "proxied": True}],
                        "AAAA": [], "TXT": []}
        self._get, self._ip = dyndns._get, dyndns.public_ip

        def fake(url, headers=None, data=None, timeout=20, method=None):
            body = J.loads(data) if data else None
            self.calls.append((method or ("POST" if data else "GET"), url, body, headers))
            path = url[len(dyndns.CF_API):]
            ok = lambda r: (200, J.dumps({"success": True, "errors": [], "result": r}))  # noqa
            if path.startswith("/zones?"):
                return ok([{"id": "z1"}] if "name=example.co.jp" in path else [])
            if "/dns_records?" in path:
                t = path.split("type=")[1].split("&")[0]
                return ok(self.records[t])
            if method == "PATCH":
                return ok({})
            if method == "DELETE":
                return ok({})
            if method == "POST" or data:
                self.records[body["type"]].append(dict(body, id="n%d" % len(self.calls)))
                return ok({})
            return ok(None)
        dyndns._get = fake
        dyndns.public_ip = lambda v6=False: "2001:db8::7" if v6 else "203.0.113.7"
        C.update_status(ddns={})

    def tearDown(self):
        self.D._get, self.D.public_ip = self._get, self._ip

    def test_notify(self):
        D = self.D
        c = cfg(fqdn="vpn.example.co.jp")
        d = D.settings(c)
        d.update(service="cloudflare", cloudflare_token="tok", ipv6=True)
        D.apply_settings(c, d)
        self.assertTrue(D.configured(c))
        self.assertTrue(D.dns01_ok(c))
        st = D.notify(c, force=True)
        self.assertTrue(st["ok"], st)
        self.assertEqual(st["results"]["ipv4"], "ok proxy-off")      # プロキシはオフにした
        patch = [x for x in self.calls if x[0] == "PATCH"][0]
        self.assertEqual(patch[2], {"type": "A", "name": "vpn.example.co.jp", "content": "203.0.113.7", "ttl": 1, "proxied": False})
        self.assertEqual(patch[3]["Authorization"], "Bearer tok")
        self.assertEqual(self.records["AAAA"][0]["content"], "2001:db8::7")   # なかった AAAA は作る
        self.assertFalse(D.configured(cfg(fqdn="203.0.113.9", ddns={"service": "cloudflare", "cloudflare_token": "t"})))

    def test_acme(self):
        D = self.D
        c = cfg(fqdn="vpn.example.co.jp", ddns={"service": "cloudflare", "cloudflare_token": "tok"})
        C.save(c)
        os.environ.update(CERTBOT_DOMAIN="vpn.example.co.jp", CERTBOT_VALIDATION="abc123", VFSE_ACME_WAIT="0")
        D.acme("REGIST")
        self.assertEqual(self.records["TXT"][0]["name"], "_acme-challenge.vpn.example.co.jp")
        self.assertEqual(self.records["TXT"][0]["content"], "abc123")
        D.acme("DELETE")
        self.assertTrue(any(x[0] == "DELETE" for x in self.calls))
