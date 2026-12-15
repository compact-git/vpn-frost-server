"""SoftEther VPN Server の JSON-RPC API を使う部分。

パスワードはコマンドの引数に出さず、HTTP ヘッダーで渡す(ほかの利用者から ps で見えないように)。
"""
import base64
import datetime
import json
import ssl
import urllib.error
import urllib.request


class SoftEtherError(Exception):
    pass


class SoftEther:
    def __init__(self, password, port=5555, host="127.0.0.1", timeout=15):
        self.password = password
        self.url = "https://%s:%d/api/" % (host, port)
        self.timeout = timeout
        # SoftEther 自身の証明書はふつう自己署名なので、ローカル接続に限り検証しない
        self.ctx = ssl._create_unverified_context()

    def call(self, method, params=None, hub=""):
        body = json.dumps({"jsonrpc": "2.0", "id": "vfse", "method": method, "params": params or {}}).encode()
        req = urllib.request.Request(self.url, data=body, headers={
            "Content-Type": "application/json",
            "X-VPNADMIN-HUBNAME": hub,
            "X-VPNADMIN-PASSWORD": self.password,
        })
        try:
            with urllib.request.urlopen(req, context=self.ctx, timeout=self.timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 401:
                raise SoftEtherError("auth")
            raise SoftEtherError("http %d" % e.code)
        except (urllib.error.URLError, OSError) as e:
            raise SoftEtherError("connect: %s" % e)
        if "error" in data and data["error"]:
            err = data["error"]
            raise SoftEtherError("%s (%s)" % (err.get("message", "error"), err.get("code", "")))
        return data.get("result", {})

    # --- サーバー ---
    def test(self):
        return self.call("Test", {"IntValue_u32": 1})

    def server_info(self):
        return self.call("GetServerInfo")

    def flush(self):
        return self.call("Flush")

    def hubs(self):
        return [h["HubName_str"] for h in self.call("EnumHub").get("HubList", [])]

    def hub_users(self):
        """{仮想 HUB 名: ユーザーの数}"""
        return {h["HubName_str"]: int(h.get("NumUsers_u32") or 0) for h in self.call("EnumHub").get("HubList", [])}

    def create_hub(self, name, password):
        return self.call("CreateHub", {"HubName_str": name, "AdminPasswordPlainText_str": password,
                                       "Online_bool": True, "HubType_u32": 0})

    # --- ユーザー ---
    def users(self, hub):
        return self.call("EnumUser", {"HubName_str": hub}).get("UserList", [])

    def user(self, hub, name):
        return self.call("GetUser", {"HubName_str": hub, "Name_str": name})

    def create_user(self, hub, name, password, realname="", note="", expires=None):
        p = {"HubName_str": hub, "Name_str": name, "AuthType_u32": 1,
             "Auth_Password_str": password, "Realname_utf": realname, "Note_utf": note}
        if expires:
            p["ExpireTime_dt"] = expires          # "1970-01-01T00:00:00.000Z" は無期限
        return self.call("CreateUser", p)

    def set_user(self, hub, name, password=None, realname=None, note=None, expires=None):
        u = self.user(hub, name)
        p = {"HubName_str": hub, "Name_str": name, "AuthType_u32": u.get("AuthType_u32", 1),
             "Realname_utf": u.get("Realname_utf", "") if realname is None else realname,
             "Note_utf": u.get("Note_utf", "") if note is None else note,
             "GroupName_str": u.get("GroupName_str", ""),
             "ExpireTime_dt": u.get("ExpireTime_dt", "1970-01-01T00:00:00.000Z") if expires is None else expires}
        if password is not None:
            p["Auth_Password_str"] = password
        else:
            # パスワードを変えないときはハッシュをそのまま戻す
            p["HashedKey_bin"] = u.get("HashedKey_bin", "")
            p["NtLmSecureHash_bin"] = u.get("NtLmSecureHash_bin", "")
        return self.call("SetUser", p)

    def delete_user(self, hub, name):
        return self.call("DeleteUser", {"HubName_str": hub, "Name_str": name})

    def sessions(self, hub):
        return self.call("EnumSession", {"HubName_str": hub}).get("SessionList", [])

    # --- IPsec(L2TP)---
    def ipsec(self):
        return self.call("GetIPsecServices")

    def set_ipsec(self, l2tp_ipsec=None, l2tp_raw=None, etherip=None):
        cur = self.ipsec()
        p = {
            "L2TP_IPsec_bool": cur.get("L2TP_IPsec_bool") if l2tp_ipsec is None else l2tp_ipsec,
            "L2TP_Raw_bool": cur.get("L2TP_Raw_bool") if l2tp_raw is None else l2tp_raw,
            "EtherIP_IPsec_bool": cur.get("EtherIP_IPsec_bool") if etherip is None else etherip,
            "IPsec_Secret_str": cur.get("IPsec_Secret_str", ""),
            "L2TP_DefaultHub_str": cur.get("L2TP_DefaultHub_str", ""),
        }
        return self.call("SetIPsecServices", p)

    def set_ipsec_all(self, l2tp_ipsec, l2tp_raw, etherip, secret, default_hub):
        return self.call("SetIPsecServices", {
            "L2TP_IPsec_bool": bool(l2tp_ipsec), "L2TP_Raw_bool": bool(l2tp_raw),
            "EtherIP_IPsec_bool": bool(etherip), "IPsec_Secret_str": secret or "",
            "L2TP_DefaultHub_str": default_hub or ""})

    def listeners(self):
        """SoftEther が待ち受けている TCP ポート(使っているもの)。"""
        return [x["Ports_u32"] for x in self.call("EnumListener").get("ListenerList", []) if x.get("Enables_bool")]

    def set_server_password(self, password):
        return self.call("SetServerPassword", {"PlainTextPassword_str": password})

    def set_server_cert(self, cert_der, key_der):
        """SoftEther のサーバー証明書(MS-SSTP・OpenVPN・SoftEther のクライアントが見る証明書)を入れ替える。"""
        return self.call("SetServerCert", {"Cert_bin": base64.b64encode(cert_der).decode(),
                                           "Key_bin": base64.b64encode(key_der).decode(), "Flag1_u32": 0})

    # --- OpenVPN / MS-SSTP ---
    def openvpn_sstp(self):
        return self.call("GetOpenVpnSstpConfig")

    def set_openvpn_sstp(self, openvpn, ports, sstp):
        return self.call("SetOpenVpnSstpConfig", {"EnableOpenVPN_bool": bool(openvpn),
                                                  "OpenVPNPortList_str": ports or "1194",
                                                  "EnableSSTP_bool": bool(sstp)})

    def openvpn_config_zip(self):
        """SoftEther が作る OpenVPN の接続設定ファイル一式(zip)。"""
        b = self.call("MakeOpenVpnConfigFile").get("Buffer_bin", "")
        return base64.b64decode(b) if b else b""

    # --- SoftEther のダイナミック DNS ---
    def ddns(self):
        return self.call("GetDDnsClientStatus")

    def ddns_change(self, hostname):
        return self.call("ChangeDDnsClientHostname", {"StrValue_str": hostname})

    def ipsec_conflict(self):
        """SoftEther 側の IPsec(UDP 500/4500 を使う機能)がオンなら True。"""
        cur = self.ipsec()
        return bool(cur.get("L2TP_IPsec_bool") or cur.get("EtherIP_IPsec_bool"))

    # --- ローカルブリッジ / SecureNAT ---
    def bridges(self):
        return self.call("EnumLocalBridge").get("LocalBridgeList", [])

    def add_tap_bridge(self, hub, tap):
        return self.call("AddLocalBridge", {"DeviceName_str": tap, "HubNameLB_str": hub, "TapMode_bool": True})

    def securenat(self, hub):
        try:
            return bool(self.call("GetSecureNATOption", {"RpcHubName_str": hub}) and
                        self.call("GetHub", {"HubName_str": hub}).get("SecureNAT_bool", False))
        except SoftEtherError:
            return False

    def disable_securenat(self, hub):
        return self.call("DisableSecureNAT", {"HubName_str": hub})


def nt_hash_hex(user_info):
    b = user_info.get("NtLmSecureHash_bin") or ""
    try:
        raw = base64.b64decode(b)
    except ValueError:
        return ""
    if len(raw) != 16 or raw == b"\0" * 16:
        return ""
    return raw.hex()


EMPTY_NT_HASH = "31d6cfe0d16ae931b73c59d7e0c089c0"  # 空のパスワード


def parse_dt(s):
    """SoftEther の日時(なしの場合は 1970 年)を datetime にする。なしなら None。"""
    if not s:
        return None
    try:
        d = datetime.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return None
    if d.year <= 1970:
        return None
    return d.replace(tzinfo=datetime.timezone.utc)


def is_expired(user_entry, now=None):
    exp = parse_dt(user_entry.get("Expires_dt") or user_entry.get("ExpireTime_dt"))
    if exp is None:
        return False
    now = now or datetime.datetime.now(datetime.timezone.utc)
    return exp <= now
