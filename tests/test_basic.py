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
