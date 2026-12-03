"""配布ファイルに入れる接続手順(日本語 / 英語)。"""

JA = {
    "windows": """VPN Frost SE - Windows 10 / 11 の設定

1. この zip をすべて展開します(展開せずに中のファイルを開かないでください)
2. setup-vpn.cmd をダブルクリックし、管理者の確認で「はい」を選びます
   - 「Windows によって PC が保護されました」と出たら「詳細情報」→「実行」
3. 「OK」と表示されたら、画面右下のネットワークのアイコン →「VPN」→「{name}」→「接続」
4. ユーザー名「{user}」とパスワードを入力します

接続先: {fqdn}
{ca_note}""",
    "android": """VPN Frost SE - Android の設定(Android 12 以降の標準 VPN)

{ca_step}
1. 設定 → ネットワークとインターネット → VPN →「+」(機種により場所が違います)
2. 次のように入力して保存します
   - 名前: {name}
   - タイプ: IKEv2/IPSec MSCHAPv2
   - サーバー アドレス: {fqdn}
   - IPSec ID: {user}
   - IPSec CA 証明書: {ca_choice}
   - IPSec サーバー証明書: (サーバーから受信)
   - ユーザー名: {user}
   - パスワード: (あなたのパスワード)
3. 作った VPN を選んで「接続」

strongSwan アプリを使う場合は、vfse.sswan をアプリで開くと設定が入ります。
""",
    "linux": """VPN Frost SE - Linux(NetworkManager)の設定

1. strongSwan のプラグインを入れます
   Debian / Ubuntu: sudo apt install network-manager-strongswan libcharon-extra-plugins
2. ネットワークの設定 → VPN を追加 →「IPsec/IKEv2 (strongswan)」
   - サーバー: {fqdn}
   - 証明書: {linux_cert}
   - 認証: EAP(ユーザー名とパスワード)
   - ユーザー名: {user}
   - 「内部 IP アドレスを要求」にチェック
3. 保存して接続します
""",
}

EN = {
    "windows": """VPN Frost SE - Windows 10 / 11 setup

1. Extract this whole zip first.
2. Double-click setup-vpn.cmd and answer "Yes" to the administrator prompt.
   - If "Windows protected your PC" appears, choose "More info" -> "Run anyway".
3. When "OK" appears, open the network icon -> "VPN" -> "{name}" -> "Connect".
4. Enter the user name "{user}" and your password.

Server: {fqdn}
{ca_note}""",
    "android": """VPN Frost SE - Android setup (built-in VPN, Android 12 or later)

{ca_step}
1. Settings -> Network & internet -> VPN -> "+" (location differs by device).
2. Enter the following and save:
   - Name: {name}
   - Type: IKEv2/IPSec MSCHAPv2
   - Server address: {fqdn}
   - IPSec identifier: {user}
   - IPSec CA certificate: {ca_choice}
   - IPSec server certificate: (Received from server)
   - Username: {user}
   - Password: (your password)
3. Tap the new VPN and connect.

With the strongSwan app, open vfse.sswan in the app instead.
""",
    "linux": """VPN Frost SE - Linux (NetworkManager) setup

1. Install the strongSwan plugin.
   Debian / Ubuntu: sudo apt install network-manager-strongswan libcharon-extra-plugins
2. Network settings -> Add VPN -> "IPsec/IKEv2 (strongswan)"
   - Server: {fqdn}
   - Certificate: {linux_cert}
   - Authentication: EAP (user name and password)
   - Username: {user}
   - Check "Request an inner IP address"
3. Save and connect.
""",
}


def guide(cfg, user, os_name, lang="ja"):
    own = cfg["cert_mode"] == "ownca"
    ja = lang != "en"
    v = {
        "name": "VPN Frost SE",
        "user": user,
        "fqdn": cfg["fqdn"],
        "ca_note": ("この PC には VPN 専用の CA 証明書(vfse-ca.cer)が登録されます。\n" if own else "")
        if ja else ("The VPN CA certificate (vfse-ca.cer) is installed on this PC.\n" if own else ""),
        "ca_step": ("0. 先に CA 証明書を入れます: 設定 → セキュリティ → 暗号化と認証情報 → 証明書のインストール →「CA 証明書」→ vfse-ca.crt を選ぶ\n"
                    "   (「ネットワークが監視される可能性があります」と出ることがありますが、この VPN 用なので問題ありません)\n"
                    if own else "")
        if ja else ("0. Install the CA certificate first: Settings -> Security -> Encryption & credentials -> Install a certificate -> \"CA certificate\" -> vfse-ca.crt\n"
                    "   (A \"network may be monitored\" notice can appear. It is expected for this VPN.)\n" if own else ""),
        "ca_choice": ("vfse-ca(入れた CA 証明書)" if own else "システム証明書を使用") if ja
        else ("vfse-ca (the installed CA)" if own else "Use system certificates"),
        "linux_cert": ("vfse-ca.pem を指定" if own else "空欄(システムの証明書を使う)") if ja
        else ("select vfse-ca.pem" if own else "leave empty (system certificates)"),
    }
    table = JA if ja else EN
    return table[os_name].format(**v).replace("\n", "\r\n" if os_name == "windows" else "\n")
