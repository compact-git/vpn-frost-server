# 第三者のソフトウェア / Third-party software

VPN Frost SE 本体(このリポジトリのスクリプト・Python・Web UI)は MIT ライセンスです。
次のソフトウェアは VPN Frost SE 本体には含まれず、導入時に本家または OS のパッケージから取得します。`mirror/` の控えは配布元と同一の無改変のもので、バイナリ(.deb)にはソースパッケージを並べて置いています。

| ソフトウェア | 取得元 | ライセンス |
|---|---|---|
| SoftEther VPN(安定版 v4.44-9807-rtm) | https://github.com/SoftEtherVPN/SoftEtherVPN_Stable(ソースからビルド。控え: `mirror/softether-src-v4.44-9807-rtm.tar.xz`) | Apache License 2.0(同梱の LICENSE / THIRD_PARTY.TXT を参照) |
| strongSwan(charon-systemd / swanctl / pki とプラグイン) | OS のパッケージ。控え: `mirror/strongswan-src-6.0.7.tar.xz`(本家のソース)、`mirror/debian-13/`(Debian 13 の .deb と、そのソースパッケージ) | GNU GPL v2 以降(一部 MIT ほか。ソースは https://github.com/strongswan/strongswan) |
| dnsmasq | OS のパッケージ。控え: `mirror/debian-13/`(Debian 13 の .deb と、そのソースパッケージ) | GNU GPL v2 / v3 |
| nftables | OS のパッケージ | GNU GPL v2 |
| Certbot(Let's Encrypt を選んだ場合に使用) | OS のパッケージ | Apache License 2.0 |
| Python 3 | OS のパッケージ | PSF License |

## Web UI に同梱しているもの

| ソフトウェア | 場所 | ライセンス |
|---|---|---|
| xterm.js 6.0.0(@xterm/xterm) | `web/vendor/xterm.js`, `web/vendor/xterm.css` | MIT(`web/vendor/LICENSE-xterm.txt`) |
| @xterm/addon-fit 0.11.0 | `web/vendor/addon-fit.js` | MIT(`web/vendor/LICENSE-xterm-addon-fit.txt`) |

Web UI の「設定」→「ライセンス」に、この一覧と、サーバーで使っている版を表示します(VPN Frost SE の LICENSE は `web/licenses/` に同じものを置いています)。

- VPN Frost SE は strongSwan・SoftEther VPN と、コマンド(`swanctl` / `pki`)と API(SoftEther の JSON-RPC)を通してやり取りするだけで、これらのプログラムに組み込まれたり、これらを組み込んだりはしていません
- MyDNS(https://www.mydns.jp/)の IP 通知と DirectEdit は、公開されている方法に沿って VPN Frost SE 内で実装しています(MyDNS の配布物は含みません)
