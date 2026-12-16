# VPN Frost SE(VPN Frost Server)

SoftEther VPN のための、strongSwan を用いた拡張統合環境です。
SoftEther VPN の各プロトコル(SoftEther / OpenVPN / SSTP)に加えて、**IKEv2/IPsec MSCHAPv2** に対応させます。
Android 12 以降のように、標準で選べる VPN の種類が限られる端末からも、OS 標準の機能だけで接続できるようにすることが目的です。

- **自己責任でお使いください。サポートは行っていません**
- SoftEther VPN Project・strongSwan Project とは関係ありません

## どちらで入れますか

| こんな人 | 入れ方 | 入口 |
|---|---|---|
| Raspberry Pi を新しく用意して、VPN サーバーにしたい | **Raspberry Pi キット**(SD カードに書き足すだけ。コマンド不要) | [最新の Raspberry Pi キット](https://github.com/compact-git/vpn-frost-server/releases/latest) / [説明](#pi-kit) |
| すでに動いている Linux(SoftEther VPN が入っていても、入っていなくても)に入れたい | **1 行の導入**(残りはブラウザで設定) | [導入のしかた](#install-linux) |

## できること

| 項目 | 内容 |
|---|---|
| 対象の OS | Raspberry Pi OS(64bit、Bookworm 以降)、Debian 12 / 13、Ubuntu 22.04 / 24.04、Fedora、AlmaLinux / Rocky Linux 9 以降、Arch Linux、openSUSE(arm64 / x86_64) |
| 導入の形 | **新規**:SoftEther VPN もこのキットで入れる / **追加**:すでに動いている SoftEther VPN に IKEv2 を追加する(自動で判別) |
| IKEv2 の認証 | ユーザー名とパスワード(EAP-MSCHAPv2) |
| ユーザー管理 | SoftEther の仮想 HUB のユーザーがそのまま IKEv2 でも使えます。Server Manager で追加したユーザーも約 1 分で反映(パスワードの入れ直しは不要)。CSV(または Excel から貼り付けた表)でまとめて登録、選んだユーザーをまとめて削除、有効期限(空欄なら無期限)にも対応。登録できなかった行は理由を出し、その場で CSV に出力できます |
| 管理画面 | ブラウザで開く Web UI(ログインは Web 管理画面のパスワード = SoftEther VPN の管理パスワード)(日本語 / 英語。ブラウザの言語で自動切替)。Server Manager や Windows 機は不要。操作に失敗したときの理由や、証明書の取得中・結果の知らせは、閉じるまで画面の上に残ります。画面の色は「標準・ライト・ダーク」から選べます(上の「色」ボタン。ブラウザごとに覚えます) |
| 証明書 | **自前CA** と **Let's Encrypt** から導入者ごとに選択。あとから Web UI で切り替え可能(取得の進み具合と結果を画面に表示)。Let's Encrypt の中間証明書も 1 枚ずつ端末に送ります |
| ダイナミック DNS | **MyDNS.jp(おすすめ)**・DuckDNS・Cloudflare(自分のドメイン。API トークン)・No-IP / Dynu など dyndns2 方式のサービス・「更新用の URL」を開くサービスに対応。IP の定期通知(IP が変わったらすぐ、変わらなくても 1 時間ごと)。Let's Encrypt の DNS 認証(80 番ポート不要)は MyDNS・DuckDNS・Cloudflare で使えます(ほかは 80 番ポートで認証)。Cloudflare のレコードはキットが作り・書き換え、プロキシ(オレンジの雲)はオフにします。サービスは Web UI の「設定」でいつでも変えられ、証明書の自動更新の方法も合わせて切り替わります |
| VPN の方式 | IKEv2(strongSwan)と、L2TP/IPsec・L2TPv3/IPsec・EtherIP/IPsec(SoftEther)を Web UI で切り替え(どちらも IPsec で同じポート UDP 500 / 4500 を使うので、どちらか一方)。OpenVPN・MS-SSTP は一緒に使えます。新規は IKEv2、既存の SoftEther への追加はいまの方式を引き継ぎます |
| 通信の大きさ | VPN の中を通る TCP の大きさ(MSS)を 1300 までに抑えます(PPPoE・IPoE の回線でも IPsec で包んだパケットが分割されない値。このサーバー自身とのやり取りも含む)。Web UI で 1200〜1460 に変えられます。IKEv2 の受け取りの範囲(replay window)は 1024 |
| 設定の見張り | Web UI で決めた方式の設定を守ります。Server Manager やコマンドなど Web UI 以外から変えられたら 1 分以内に元に戻し、どこが変えられたかを画面の一番上で知らせます |
| サーバーのアドレス | 端末が外からつなぐときのアドレス。ふつうはダイナミック DNS の名前(例:`myvpn.mydns.jp`)。固定のグローバル IP アドレスがあるときは、その IP アドレスか、それを指す自分のドメインでも可。別のアドレス(前から使っている SoftEther のダイナミック DNS の名前など)でもつなげるようにできます(ふつうは空。自前CA の証明書に両方入れます) |
| SoftEther のダイナミック DNS | 状態の表示、名前の変更、使う / 使わないの切り替え(上のダイナミック DNS や固定 IP なら不要) |
| 既存の SoftEther への追加 | いまの SoftEther の様子(仮想 HUB・ユーザー・使っている方式・ブリッジ)を読み取り、何がどうなるかを説明してから導入。IKEv2 の端末を LAN と同じネットワークに置くこともできます |
| ルーターの設定 | 転送するポートを方式に合わせて表示。UPnP でルーターに自動で頼むボタン、回線の種類(DS-Lite・CGNAT など)の判別、IPv6 での受け入れ |
| 端末に配る DNS | 初期値は LAN の DHCP サーバー(ふつうはルーター)が配っている DNS。空白で保存すると読み直します |
| 端末のアドレス | IKEv2 の端末と SoftEther の方式の端末に配る範囲を、LAN などと重ならない値で提案(決めるのは導入者)。Web UI でいつでも変えられ、重なる値は保存できません |
| 仮想 DHCP | 新規のとき、SoftEther の方式(L2TP/IPsec・OpenVPN・MS-SSTP など)の端末にアドレスを配ります。EtherIP の拠点間接続・LAN へのブリッジ・SecureNAT を使うときのために、止めることもできます |
| SoftEther VPN の証明書 | キットの証明書(自前CA / Let's Encrypt)を SoftEther VPN にも入れ、MS-SSTP などでも同じ証明書を使えます(新規は初期でオン) |
| 状態の画面 | IKEv2(strongSwan)・SoftEther VPN(仮想 DHCP を含む)・このサーバーの 3 つに分けて表示。使っていない側は灰色 |
| 死活監視 | SoftEther・strongSwan などが止まったら自動で再起動。証明書(自前CA)の自動更新 |
| 更新 | Web UI の「更新する」ボタンで最新版に更新(設定はそのまま。進み具合を画面に表示)。Web UI の「ターミナル」から導入・取り外しのコマンドを動かしても、途中で止まりません |
| Wi-Fi(Raspberry Pi) | 無線 LAN で動かすときだけ: 切れたままなら1分ごとにつなぎ直す見張りと、Wi-Fi の省電力オフ。Wi-Fi の部品(brcmfmac)が認証の途中で時間切れになる症状(`status_code=16`)が続くときだけ、部品の設定(`feature_disable=0x82000`)を自動で切り替えます(WIRES-X Pi キットと同じ対策) |
| ネットワーク | Web UI で、有線 LAN・Wi-Fi の使う/使わない、Wi-Fi の接続先、DHCP / 固定 IP を変えられます(NetworkManager を使う OS)。実物のアダプターだけを「有線 LAN」「Wi-Fi」に分けて、要約つきのカードで表示します(Docker の veth などの仮想のものは出しません)。変更から 2 分以内に新しいアドレスで「確定」しないと、自動で元に戻ります |
| Multi Frost Server との同居 | 同じ Pi に [Multi Frost Server](https://github.com/compact-git/multi-frost-server) があるときは、eth0・wlan0 のネットワークと Wi-Fi の見張りは Multi Frost Server が受け持ちます(VPN Frost SE では見るだけ)。ダイナミック DNS は VPN Frost SE が受け持ちます(Multi Frost Server のダイナミック DNS は、VPN Frost SE があると止まります) |
| ターミナル(上級者向け) | Web UI の中で SSH と同じように使える端末(入力を待つコマンド・nano・top なども使えます)。初期はオフ。サーバーのユーザー(Imager で作ったユーザーなど)のパスワードで入り、管理者の権限は sudo で使います。LAN と VPN の中からだけ、使い始め・終わりの時刻とユーザーは記録に残ります。コピー・貼り付けは Ctrl+C / Ctrl+V(Mac は ⌘C / ⌘V)、右クリックのメニュー、画面の下のボタンで |
| 配布ファイル | ユーザーごとに iPhone / iPad・Mac(.mobileconfig)、Windows(設定スクリプト)、Android、Linux 用を Web UI からダウンロード |
| ライセンスの表示 | Web UI の「設定」の一番下に、いっしょに使っているソフトウェア(SoftEther VPN・strongSwan など)のライセンスと、このサーバーで使っている版を表示 |

### 動作確認の状況

| 端末 | 状態 |
|---|---|
| Android(標準の VPN、IKEv2) | 確認済み |
| Windows 10 / 11(IKEv2) | 確認済み |
| iPhone / iPad / Mac(IKEv2) | 確認済み |
| L2TP/IPsec への切り替え(前の環境の端末設定のまま) | 確認済み |
| Let's Encrypt の証明書の取得(MyDNS の DNS 認証) | 確認済み |
| Let's Encrypt の証明書での IKEv2(Android・iPhone・Mac・Windows) | 確認済み |
| 完全に削除したあとの入れ直し(ブラウザでの初期設定) | 確認済み |
| Web 画面からの証明書の切り替え(自前CA → Let's Encrypt) | 確認済み |
| MyDNS 以外のダイナミック DNS(DuckDNS・No-IP・Dynu・更新用 URL) | |
| Linux(NetworkManager) | |

<a id="pi-kit"></a>
## Raspberry Pi キット(コマンド不要)

Raspberry Pi Imager で作った SD カードに書き足すだけで、モニター・キーボードなしで VPN サーバーができあがります。
GitHub の [Releases](https://github.com/compact-git/vpn-frost-server/releases) から `vpn-frost-se-pi-kit_v<版>.zip` をダウンロードし、
展開した `add-to-sd.cmd`(Windows)を実行します。手順は zip と一緒に配る README にあります(中身は [`pi/README.txt`](pi/README.txt))。

- 初回起動で、ネットを待ってから(Wi-Fi の立て直しつき)自動で導入します。アドレスはこのときは DHCP
- 固定 IP は、導入後に Web UI の「ネットワーク」で設定します
- 配布物(zip と README)は `bash pi/build-kit.sh` で作ります(版の番号は `VERSION` から入ります)

<a id="install-linux"></a>
## 導入(すでに動いている Linux に入れる)

サーバーで次の 1 行を実行します。

```
curl -fsSL https://raw.githubusercontent.com/compact-git/vpn-frost-server/main/install.sh | sudo bash
```

終わると、Web 画面のアドレスと **設定コード**(8 けたの数字。黄色の枠の中)が表示されます。
ブラウザでそのアドレスを開き、設定コードを入れると、残りの設定(パスワード・サーバーのアドレス・証明書など)をブラウザで行えます。
画面で質問に答えたいときは、`sudo VFSE_CLI=1 bash` のように `VFSE_CLI=1` を付けて実行します。

- SoftEther VPN が入っていなければ、ソースからビルドして入れます(Raspberry Pi では 10 分ほどかかります)
- すでに SoftEther VPN が動いていれば、その SoftEther に IKEv2 を追加します(設定・ユーザーはそのまま)
- 同じコマンドをもう一度実行すると、設定はそのままでプログラムだけ新しくなります(導入後は Web UI の「設定」→「更新する」でも更新できます)

設定すること(ブラウザ、または画面の質問):

1. Web 管理画面のパスワード(新規の場合は決める。SoftEther VPN をすでに使っている場合や、取り外して入れ直した場合は、いまの SoftEther VPN の管理パスワード。ログイン後に「設定」で変えられます)
2. 仮想 HUB
3. サーバーのアドレス(端末が外からつなぐときのアドレス。例:`myvpn.mydns.jp`。固定のグローバル IP アドレスか、それを指す自分のドメインでも可)と、ダイナミック DNS(MyDNS.jp がおすすめ。DuckDNS・No-IP・Dynu なども可)
4. 証明書の方式(自前CA / Let's Encrypt。IP アドレスのときは自前CA)
5. 端末に配る DNS(初期値は LAN の DHCP サーバーが配っている DNS)
6. 最初のユーザー

既存の SoftEther に追加するときは、いま使っている VPN の方式(L2TP/IPsec など)をそのまま引き継ぎます。IKEv2 は Web UI の「VPN の方式」で切り替えると使えます。

設定が終わると、Web 管理画面(`https://サーバーのIP:9443/`)にログインできます。ログインは Web 管理画面のパスワードです。
自前CA の場合、ブラウザに証明書の警告が出ます。Web UI の「証明書」から CA 証明書を入れると出なくなります。

### ルーターの設定

このサーバーへ次のポートを転送してください。

| ポート | 用途 |
|---|---|
| UDP 500、UDP 4500 | IKEv2 |
| TCP 443 / 992 / 5555、UDP 1194 | SoftEther VPN / SSTP / OpenVPN(使う場合) |

Web UI(TCP 9443)は転送しないでください。初期設定では LAN 内と VPN 接続中の端末からだけ開けます。

Web UI の「VPN の方式」に、いま使っている方式に合わせて転送するポートが出ます。ルーターが UPnP に対応していれば、「ルーターに頼む」ボタンで転送を頼めます。
「回線を調べる」で、外からの接続を IPv4 で受け付けられる回線か(DS-Lite・CGNAT などではないか)を確かめられます。IPv4 で受け付けられない回線では、「IPv6 でも受け付ける」をオンにして、ルーターの IPv6 のファイアウォールで UDP 500・4500 を通してください。

### 注意

- **IKEv2 と、SoftEther の L2TP/IPsec・EtherIP / L2TPv3 は同時には使えません。** 同じポート(UDP 500 / 4500)を使うためです。Web UI の「VPN の方式」で切り替えます(新しく入れたときは IKEv2、既存の SoftEther に追加したときはいまの方式のまま)
- 追加の形で導入する場合、SoftEther の JSON-RPC API が無効になっていれば、確認したうえで有効にします(SoftEther を一度再起動します)
- コンテナ型の VPS(LXC / OpenVZ)では動きません。KVM 型の VPS か実機を使ってください

## 端末の設定

Web UI の「ユーザー」で、ユーザーごとに端末を選んで配布ファイルをダウンロードします。パスワードは含まれません(接続するときに入力します)。

| 端末 | 配布ファイル | 設定の方法 |
|---|---|---|
| iPhone / iPad / Mac | `.mobileconfig` | 開いてインストールする(自前CA の CA 証明書も一緒に入ります) |
| Windows 10 / 11 | `.zip` | 展開して `setup-vpn.cmd` を実行する |
| Android | `.zip` | 中の README のとおり、標準の VPN 設定(IKEv2/IPSec MSCHAPv2)に入力する。strongSwan アプリなら `.sswan` を開く |
| Linux | `.zip` | 中の README のとおり、NetworkManager の strongSwan プラグインで設定する |

## 管理画面が開けないとき

サーバーで `vfse` コマンドが使えます(Web UI と同じ操作ができる予備の入口です)。

```
sudo vfse status                     # 状態
sudo vfse user list                  # ユーザー一覧
sudo vfse user add なまえ            # ユーザー追加
sudo vfse user add なまえ --expires 20271231   # 有効期限つきで追加
sudo vfse user import users.csv      # まとめて登録(列: ユーザー名, パスワード, 表示名, メモ, 有効期限)
sudo vfse user passwd なまえ         # パスワード変更
sudo vfse cert switch ownca          # 証明書を自前CA に
sudo vfse cert switch letsencrypt    # 証明書を Let's Encrypt に
sudo vfse ddns notify --force        # ダイナミック DNS に今すぐ通知(前の版の vfse mydns notify も使えます)
sudo vfse profile なまえ windows     # 配布ファイルを作る(ios / mac / windows / android / linux)
```

## Wi-Fi の対策(Raspberry Pi)

Raspberry Pi の無線 LAN で、起動のときなどに Wi-Fi が何分もつながらないことがあります。原因は2つあります。

- NetworkManager が、失敗が続くと「パスワードが無い」と判断して自動の接続をやめてしまう → 見張り(`vfse-wifi-watch`)が1分ごとに確かめ、切れたままならつなぎ直します
- Wi-Fi の部品(brcmfmac)が、認証の途中で自分から時間切れにする(`CTRL-EVENT-ASSOC-REJECT bssid=00:00:00:00:00:00 status_code=16`)→ 10 分間に 2 回以上出たときだけ、部品の WPA3(SAE)と認証の代行(FWSUP)を止める設定を書いて、部品を読み込み直します。症状が出ない環境では何もしません

- WPA3 だけのルーター(WPA2 を使えない設定)では、この部品の設定でつながらなくなることがあります。自動で入れた設定でも時間切れが続くときは、見張りが 1 回だけ外して元に戻し、それからは自動で入れません。手で元に戻すときは `/etc/modprobe.d/vfse-brcmfmac.conf` を消して再起動してください
- 記録: `/var/log/vpn-frost-se/wifi-watch.log`。状態は Web UI の「状態」にも出ます
- 同じ Pi に WIRES-X Pi キットか Multi Frost Server が入っているときは、そちらの見張りに任せます(二重には動きません)

## アンインストール

Web UI の「設定」の一番下に、コピーできる形でコマンドが出ています。SSH か、Web UI の「ターミナル」で実行します。

```
sudo /opt/vpn-frost-se/uninstall.sh            # 設定・証明書は残す
sudo /opt/vpn-frost-se/uninstall.sh --purge    # 設定・証明書も消す
```

SoftEther VPN 本体とユーザーは残ります。

入れ直すときは、導入と同じ 1 行を実行します(Web UI の「設定」の一番下にも出ています)。設定・証明書を残して外したときは、元の設定のまま動きます。`--purge` で外したときは、ブラウザでの初期設定からやり直します(パスワードは、いまの SoftEther VPN の管理パスワードを入れます)。

```
curl -fsSL https://raw.githubusercontent.com/compact-git/vpn-frost-server/main/install.sh | sudo bash
```

`--purge` のときは、Wi-Fi の対策(`/etc/modprobe.d/vfse-brcmfmac.conf` と Wi-Fi の省電力オフ)も外します(部品の設定は次の起動から元に戻ります)。VPN の方式(L2TP/IPsec のオン・オフなど)は、そのときの状態のまま SoftEther に残ります。

## 控え(mirror)について

SoftEther VPN・strongSwan などが将来入手できなくなったときや、動作を確認した版が配布されなくなったときのために、[`mirror/`](mirror/) に控えを置いています。内容は配布元と同一です(無改変)。

| 置き場所 | 中身 | 使われるとき |
|---|---|---|
| `mirror/softether-src-v4.44-9807-rtm.tar.xz` | SoftEther VPN 安定版のソース(https://github.com/SoftEtherVPN/SoftEtherVPN_Stable のタグ `v4.44-9807-rtm`、コミット `ed17437af9719ac66acab30faa29e375d613c35f` を `git archive` で固めたもの) | 本家から取得できないとき、本家のタグの中身が変わっていたとき |
| `mirror/strongswan-src-6.0.7.tar.xz` | strongSwan 本家のソース(https://github.com/strongswan/strongswan のタグ `6.0.7`、コミット `5973ff8e41deef4e015e1138a2de688acedf6f75`。ビルドには `./autogen.sh` が必要) | 保存用 |
| `mirror/debian-13/arm64/`・`amd64/` | Debian 13(trixie。Raspberry Pi OS を含む)の strongSwan と dnsmasq の `.deb`(動作を確認した版) | OS のパッケージから入れられないとき、または `VFSE_PINNED=1` を付けて実行したとき |
| `mirror/debian-13/source/` | 上の `.deb` のソースパッケージ(`.dsc`・元のソース・Debian の変更分) | 保存用(GPL のソースの提供) |

- SHA-256 は各フォルダの `SHA256SUMS` にあります。インストーラーは控えを使う前に照合し、一致しなければ導入を中止します
- `mirror/debian-13/VERSIONS.txt` に、控えのパッケージの版を記録しています。導入したサーバーで実際に入った版は `/var/lib/vpn-frost-se/packages.txt` に記録されます
- `mirror/debian-13/` は、GitHub の「Actions」→「Mirror packages」→「Run workflow」で、その時点の Debian 13 の版に取り直せます。動作を確認したあとに取り直してください
- 動作を確認した版の控えを必ず使うとき(例):
  ```
  curl -fsSL https://raw.githubusercontent.com/compact-git/vpn-frost-server/main/install.sh | sudo VFSE_PINNED=1 bash
  ```
- Python・nftables・OpenSSL・Certbot などの OS の基本的な部品は、OS の版ごとに提供が続くため控えを置いていません

## ライセンス

- このキット本体は MIT ライセンスです(`Copyright (c) compact`。[`LICENSE`](LICENSE))
- 導入時に取得する第三者のソフトウェアと、そのライセンスは [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) にまとめています(Web UI の「設定」の一番下の「ライセンス」にも、このサーバーで使っている版といっしょに出ます)
- SoftEther は SoftEther Corporation、Raspberry Pi は Raspberry Pi Ltd、Windows は Microsoft Corporation、iPhone・iPad・Mac は Apple Inc.、Android は Google LLC の商標または登録商標です
