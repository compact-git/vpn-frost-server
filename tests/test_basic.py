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
