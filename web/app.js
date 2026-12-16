/* VPN Frost SE — Web UI */
'use strict';

const T = {
  ja: {
    tagline: 'SoftEther VPN + strongSwan(IKEv2)管理画面',
    admin_password: '管理パスワード', login: 'ログイン', logout: 'ログアウト',
    login_hint: 'SoftEther VPN Server の管理パスワードです(Server Manager と同じ)。',
    wrong_password: 'パスワードが違います', too_many: '何度も間違えたため、しばらく待ってからお試しください',
    forbidden_network: 'この場所からは開けません(LAN 内か VPN 接続中の端末から開いてください)',
    tab_status: '状態', tab_users: 'ユーザー', tab_sessions: '接続中', tab_cert: '証明書', tab_settings: '設定',
    lang: 'English', reload: '再読み込み', save: '保存', apply: '適用', cancel: 'キャンセル', ok: 'OK',
    saved: '保存しました', done: '完了しました', failed: '失敗しました',
    events: '最近のできごと', no_events: 'ありません',
    l2tp_on: 'SoftEther の L2TP/IPsec(または L2TPv3/IPsec・EtherIP/IPsec)がオンです。IKEv2 と同じポートを使うため、IKEv2 がつながらなくなります。',
    l2tp_off: 'オフにする',
    update_avail: '新しい版 v{v} があります。サーバーで次のコマンドを実行すると更新できます:',
    s_ikev2: 'IKEv2(strongSwan)', s_softether: 'SoftEther VPN', s_web: 'Web UI', s_dhcp: 'DHCP(SoftEther の端末用)', s_wifiwatch: 'Wi-Fi の見張り',
    wifi: 'Wi-Fi', wifi_ok: 'つながっています', wifi_ng: 'つながっていません',
    wifi_rej: 'この起動での部品の時間切れ: {n} 回', wifi_fix: '部品の設定: WPA3 と認証の代行を止めています', wifi_by_wx: '見張りは WIRES-X Pi キットに任せています',
    running: '動作中', stopped: '停止', restart: '再起動',
    ikev2_now: 'IKEv2 で接続中', devices: '台',
    cert: '証明書', days_left: 'あと {d} 日', expires: '期限',
    mydns: 'MyDNS', mydns_off: '使っていません', mydns_ok: '通知できています', mydns_ng: '通知に失敗しています',
    sync: 'ユーザーの反映', sync_users: 'IKEv2 で使えるユーザー {n} 人', sync_now: '今すぐ反映',
    users_of_hub: '仮想 HUB のユーザー', add_user: 'ユーザーを追加',
    users_hint: 'ここのユーザーは SoftEther・IKEv2 の両方で使えます。Server Manager で追加したユーザーも 1 分ほどで IKEv2 に反映されます。',
    ikev2_ok: 'IKEv2 可', ikev2_ng: 'IKEv2 不可',
    r_name: 'ユーザー名に使えない文字があります', r_auth: 'パスワード認証ではありません', r_deny: 'アクセス拒否に設定されています',
    r_expired: '有効期限が切れています', r_nohash: 'パスワードをもう一度設定すると使えます', r_empty: 'パスワードが空です',
    download: '配布ファイル', password: 'パスワード', change_pw: 'パスワード変更', edit: '編集', del: '削除',
    user_name: 'ユーザー名(英数字)', realname: '名前(任意)', note: '説明(任意)', password_again: 'パスワード(もう一度)',
    pw_mismatch: 'パスワードが一致しません', short_password: 'パスワードは 8 文字以上にしてください', bad_name: 'ユーザー名は英数字と . _ - @ で 63 文字までです',
    confirm_del: '{u} を削除しますか?SoftEther と IKEv2 の両方で使えなくなります。',
    no_users: 'ユーザーがいません',
    softether_sessions: 'SoftEther(SoftEther クライアント / OpenVPN / SSTP など)', none: 'ありません',
    cert_now: '現在の証明書', cert_mode: '方式', ownca: '自前CA', host: 'サーバーのアドレス', ca_key: 'CA の秘密鍵',
    present: 'このサーバーにあります', absent: '取り外し済み(自動更新できません)',
    cert_renew: '証明書を作り直す',
    cert_switch: '方式の切り替え',
    cert_switch_hint: '自前CA は端末に CA 証明書を一度入れる必要があります。Let\'s Encrypt は端末側の作業が要りませんが、取得に失敗することがあります。切り替えたあとは、端末の設定(特に CA 証明書)を見直してください。',
    dd_title: 'ダイナミック DNS', dd_hint: 'このサーバーのグローバル IP アドレスを、サーバーのアドレス(名前)のサービスに知らせます。迷ったら MyDNS.jp がおすすめです(無料・日本語・Let\'s Encrypt の DNS 認証にも使えます)。',
    dd_service: '使うサービス', dd_s_mydns: 'MyDNS.jp(おすすめ)', dd_s_duckdns: 'DuckDNS', dd_s_dyndns2: 'No-IP・Dynu など(dyndns2 方式)', dd_s_url: '更新用の URL を開く(そのほかのサービス)', dd_s_none: '使わない',
    dd_h_mydns: '無料・日本語。Let\'s Encrypt の DNS 認証にも使えるので、ルーターで 80 番ポートを開けなくてすみます。',
    dd_h_duckdns: '無料。サーバーのアドレスは 〇〇.duckdns.org にします。トークンは DuckDNS にログインすると上に出ます。Let\'s Encrypt の DNS 認証にも使えます。',
    dd_s_cloudflare: 'Cloudflare(自分のドメイン)', dd_cftoken: 'API トークン',
    dd_h_cloudflare: 'Cloudflare で管理している自分のドメインの名前(例: vpn.example.com)を使います。Cloudflare の管理画面の「API トークン」で、権限「Zone - DNS - 編集」と「Zone - Zone - 読み取り」を付け、対象をこのドメインだけにしたトークンを作って入れてください。名前のレコードはキットが作り・書き換えます。プロキシ(オレンジの雲)は VPN が通らないので、自動でオフ(DNS のみ)にします。Let\'s Encrypt の DNS 認証にも使えます。',
    cf_name: 'Cloudflare のときは、サーバーのアドレスを自分のドメインの名前(例: vpn.example.com)にしてください',
    dd_h_dyndns2: 'IP の通知だけします。Let\'s Encrypt を使うときは、ルーターで TCP 80 番をこのサーバーへ転送してください(自前CA なら不要)。No-IP の無料の名前は、30 日ごとに No-IP 側で確認の操作が要ります。',
    dd_h_url: 'サービスが案内している「更新用の URL」を開いて知らせます。URL の中に {ip} と書くと、そこにグローバル IP アドレスが入ります。IP の通知だけなので、Let\'s Encrypt は 80 番ポートで認証します。',
    dd_h_none: '固定のグローバル IP アドレスがある、ルーターや別の機械が通知している、などのときに選びます。',
    dd_token: 'トークン', dd_server: '更新サーバー', dd_other: 'そのほか(自分で入れる)', dd_server_host: '更新サーバーの名前', dd_user: 'ユーザー名', dd_pass: 'パスワード(サービスによっては更新用のキー)',
    dd_url4: '更新用の URL(IPv4)', dd_url6: '更新用の URL(IPv6)',
    dd_now: '今すぐ通知', dd_off: '使っていません', dd_ok: '通知できています', dd_ng: '通知に失敗しています',
    le_dns_of: '{s} の DNS 認証(80番ポート不要)', le_http_only: 'いまのダイナミック DNS では DNS 認証が使えないので、80 番ポートで認証します。ルーターで TCP 80 番をこのサーバーへ転送してください。',
    duck_name: 'DuckDNS のときは、サーバーのアドレスを 〇〇.duckdns.org にしてください', bad_url: 'URL は https:// で始めてください', ddns_incomplete: 'ダイナミック DNS の設定が足りません(ID・パスワードなど)',
    su_need_dd: 'ダイナミック DNS の入力が足りません(使わないときは「使わない」を選びます)',
    le_http_mfs: 'Multi Frost Server と同じ機械では 80 番ポートを Multi Frost Server が使っているので、Let\'s Encrypt は使えません。ダイナミック DNS を MyDNS.jp・DuckDNS・Cloudflare にすると、80 番を使わずに取れます(自前CA なら、どのサービスでも使えます)。',
    le_challenge: '認証の方法', le_mydns: 'MyDNS の DNS 認証(80番ポート不要)', le_http: '80番ポートで認証', le_email: 'メールアドレス(任意・期限切れの通知用)',
    confirm_switch: '証明書の方式を切り替えます。よろしいですか?',
    ca_title: 'CA 証明書(自前CA)', ca_hint: '端末に入れる CA 証明書です。iPhone / Mac / Windows の配布ファイルには最初から含まれています。',
    ca_dl_crt: 'CA 証明書(.crt)', ca_dl_pem: 'CA 証明書(.pem)',
    cakey_title: 'CA の秘密鍵', cakey_hint: '秘密鍵が漏れると、この CA を入れた端末の通信を偽装されるおそれがあります。保管用にダウンロードしたうえで、サーバーから取り外せます(取り外すと証明書の自動更新ができなくなります)。',
    cakey_dl: '秘密鍵をダウンロード', cakey_rm: 'サーバーから取り外す', cakey_import: '秘密鍵を戻す',
    confirm_cakey_rm: '保管用にダウンロード済みですか?取り外すと、証明書の自動更新ができなくなります。',
    cakey_paste: 'ダウンロードしておいた秘密鍵(.key)の中身を貼り付けてください',
    mydns_enable: 'MyDNS で IP を通知する', mydns_id: 'マスターID', mydns_pw: 'パスワード(変えるときだけ入力)', mydns_v6: 'IPv6 も通知する',
    mydns_now: '今すぐ通知', mydns_last: '最後の通知: {t} / IP: {ip}',
    client_dns: '端末に配る DNS', client_dns_hint: 'カンマ区切り(例: 1.1.1.1, 8.8.8.8)',
    web_access: 'Web UI を開ける場所', web_private: 'LAN と VPN の中から(おすすめ)', web_any: 'どこからでも(インターネット側からも)',
    about: 'このサーバー', version: '版', mode: '導入の形', mode_new: '新規(キットで SoftEther を導入)', mode_add: '追加(既存の SoftEther に追加)',
    hub: '仮想 HUB', pool: 'IKEv2 の端末のアドレス', tap: 'SoftEther の端末のアドレス',
    os_ios: 'iPhone / iPad', os_mac: 'Mac', os_windows: 'Windows', os_android: 'Android', os_linux: 'Linux',
    dl_hint: '端末を選ぶと配布ファイルをダウンロードします。パスワードは含まれません(接続するときに入力します)。',
    ago_s: '{n} 秒前', ago_m: '{n} 分前', ago_h: '{n} 時間前', ago_d: '{n} 日前',
    softether: 'SoftEther エラー', internal: 'サーバーのエラー', login_again: 'もう一度ログインしてください',
    tab_net: 'ネットワーク', tab_term: 'ターミナル',
    net_hint: 'LAN と Wi-Fi の使う/使わない、アドレスの決め方(DHCP / 固定 IP)を変えられます。変えるときは、アダプターのカードの「IP アドレス」などを開きます。変えると、画面とのつながりが一度切れることがあります。変更から {s} 秒以内に新しいアドレスで「確定」しないと、自動で元に戻ります。',
    net_unavailable: 'このサーバーは NetworkManager を使っていないため、ここでは設定できません。',
    dev_ethernet: '有線 LAN', dev_wifi: 'Wi-Fi', st_connected: 'つながっています', st_disconnected: 'つながっていません', st_unavailable: '使えません(ケーブルなど)', st_unmanaged: '管理外',
    in_use_here: 'この画面はこのアダプター経由で開いています',
    use_adapter: 'このアダプターを使う', addr_now: '今のアドレス', gw: 'ゲートウェイ', dns: 'DNS', mac: 'MAC アドレス', profile: '接続の設定', ssid_now: '接続先',
    ip_method: 'アドレスの決め方', dhcp: 'DHCP(自動)', static: '固定 IP', ip_addr: 'IP アドレス', prefix: 'プレフィックス長(255.255.255.0 なら 24)', dns_opt: 'DNS(カンマ区切り。空ならゲートウェイ)',
    net_apply: 'この設定にする', net_confirm: '確定する', net_revert: '今すぐ元に戻す',
    net_pending: 'ネットワークの変更を試しています。この画面が開けているなら「確定する」を押してください。押さないと、あと {s} 秒で元の設定に戻ります。',
    net_pending_login: 'ネットワークの変更を試しています。ログインして「確定する」を押してください。押さないと、あと {s} 秒で元の設定に戻ります。',
    ip_now_is: 'いまの設定:「{m}」。', ip_unsaved: 'まだ反映していません。「この設定にする」を押すと変わります。', ip_same: 'いまと同じ設定です。',
    net_moved: '新しいアドレスに移ります: {u}(開けたら「確定する」を押してください。{s} 秒以内に押さないと元に戻ります)',
    net_confirm_change: '{d} の設定を変えます。画面とのつながりが一度切れることがあります。続けますか?',
    net_confirm_off: '{d} を使わないようにします。この画面がこのアダプター経由なら、つながりが切れます({s} 秒後に自動で元に戻ります)。続けますか?',
    bad_ip: 'アドレス・プレフィックス長・ゲートウェイの組み合わせが正しくありません', no_connection: 'このアダプターの接続の設定が見つかりません',
    wifi_choose: 'Wi-Fi の接続先', wifi_scan: '探す', wifi_scanning: '探しています…', wifi_none: '見つかりません', wifi_connect: 'つなぐ', wifi_pw: '{s} のパスワード',
    bad_wifi_password: 'Wi-Fi のパスワードは 8〜63 文字です', wifi_open: '(パスワードなし)',
    advanced: '上級者向け', term_enable: 'ターミナルを使う(SSH なしでサーバーにコマンドを送る)',
    term_enable_hint: '管理者の権限でどんなコマンドも実行できます。使うときだけオンにしてください。LAN と VPN の中からだけ使えます。',
    term_warn: '上級者向けの機能です。入力したコマンドは、サーバーの管理者の権限(root)でそのまま実行されます。操作を誤るとサーバーが動かなくなることがあります。',
    term_unlock_title: '使い始める前に、管理パスワードをもう一度入力してください', term_unlock: '使い始める', term_lock: '終わる', term_clear: '画面を消す',
    term_hint: '1 回ずつコマンドを実行して結果を表示します。画面を使い続けるコマンド(nano・top・less など)や、入力を待つコマンドは使えません。↑↓ で履歴。実行したコマンドは記録に残ります。',
    term_disabled: 'ターミナルはオフになっています(設定でオンにできます)', term_locked: '管理パスワードをもう一度入力してください', running_cmd: '実行中…'
  },
  en: {
    tagline: 'SoftEther VPN + strongSwan (IKEv2) console',
    admin_password: 'Admin password', login: 'Log in', logout: 'Log out',
    login_hint: 'The SoftEther VPN Server admin password (same as Server Manager).',
    wrong_password: 'Wrong password', too_many: 'Too many attempts. Please wait and try again.',
    forbidden_network: 'Not allowed from this network (open it from the LAN or over the VPN).',
    tab_status: 'Status', tab_users: 'Users', tab_sessions: 'Sessions', tab_cert: 'Certificate', tab_settings: 'Settings',
    lang: '日本語', reload: 'Reload', save: 'Save', apply: 'Apply', cancel: 'Cancel', ok: 'OK',
    saved: 'Saved', done: 'Done', failed: 'Failed',
    events: 'Recent events', no_events: 'None',
    l2tp_on: 'SoftEther L2TP/IPsec (or L2TPv3/IPsec, EtherIP/IPsec) is on. It uses the same ports as IKEv2, so IKEv2 cannot connect.',
    l2tp_off: 'Turn off',
    update_avail: 'Version v{v} is available. Run this on the server to update:',
    s_ikev2: 'IKEv2 (strongSwan)', s_softether: 'SoftEther VPN', s_web: 'Web UI', s_dhcp: 'DHCP (SoftEther clients)', s_wifiwatch: 'Wi-Fi watch',
    wifi: 'Wi-Fi', wifi_ok: 'Connected', wifi_ng: 'Not connected',
    wifi_rej: 'Firmware auth timeouts this boot: {n}', wifi_fix: 'Driver option: WPA3 and firmware auth offload disabled', wifi_by_wx: 'Watched by the WIRES-X Pi kit',
    running: 'Running', stopped: 'Stopped', restart: 'Restart',
    ikev2_now: 'IKEv2 connected', devices: 'devices',
    cert: 'Certificate', days_left: '{d} days left', expires: 'Expires',
    mydns: 'MyDNS', mydns_off: 'Not used', mydns_ok: 'Notifying', mydns_ng: 'Notification failed',
    sync: 'User sync', sync_users: '{n} users can use IKEv2', sync_now: 'Sync now',
    users_of_hub: 'Users of virtual HUB', add_user: 'Add user',
    users_hint: 'These users work for both SoftEther and IKEv2. Users added in Server Manager appear in IKEv2 within about a minute.',
    ikev2_ok: 'IKEv2 OK', ikev2_ng: 'No IKEv2',
    r_name: 'User name has unsupported characters', r_auth: 'Not password authentication', r_deny: 'Access is denied',
    r_expired: 'Expired', r_nohash: 'Set the password again to enable', r_empty: 'Empty password',
    download: 'Profiles', password: 'Password', change_pw: 'Change password', edit: 'Edit', del: 'Delete',
    user_name: 'User name (letters and digits)', realname: 'Full name (optional)', note: 'Note (optional)', password_again: 'Password (again)',
    pw_mismatch: 'Passwords do not match', short_password: 'Use 8 or more characters', bad_name: 'Use letters, digits and . _ - @ (up to 63)',
    confirm_del: 'Delete {u}? The user can no longer connect with SoftEther or IKEv2.',
    no_users: 'No users',
    softether_sessions: 'SoftEther (SoftEther client / OpenVPN / SSTP etc.)', none: 'None',
    cert_now: 'Current certificate', cert_mode: 'Type', ownca: 'Own CA', host: 'Server address', ca_key: 'CA private key',
    present: 'On this server', absent: 'Removed (no automatic renewal)',
    cert_renew: 'Reissue certificate',
    cert_switch: 'Switch type',
    cert_switch_hint: 'Own CA requires installing the CA certificate on each device once. Let\'s Encrypt needs nothing on devices but issuance can fail. After switching, review device settings (especially the CA certificate).',
    dd_title: 'Dynamic DNS', dd_hint: 'Tells the name service this server\'s global IP address. If unsure, MyDNS.jp is recommended (free, also works for Let\'s Encrypt DNS validation).',
    dd_service: 'Service', dd_s_mydns: 'MyDNS.jp (recommended)', dd_s_duckdns: 'DuckDNS', dd_s_dyndns2: 'No-IP, Dynu, etc. (dyndns2)', dd_s_url: 'Open an update URL (other services)', dd_s_none: 'None',
    dd_h_mydns: 'Free. Also works for Let\'s Encrypt DNS validation, so port 80 need not be opened.',
    dd_h_duckdns: 'Free. Use a name like xxx.duckdns.org. The token is shown after logging in to DuckDNS. Also works for Let\'s Encrypt DNS validation.',
    dd_s_cloudflare: 'Cloudflare (own domain)', dd_cftoken: 'API token',
    dd_h_cloudflare: 'Uses a name in your own domain managed on Cloudflare (e.g. vpn.example.com). Create an API token with "Zone - DNS - Edit" and "Zone - Zone - Read" limited to this domain. The kit creates and updates the record. The proxy (orange cloud) blocks VPN traffic, so it is turned off (DNS only) automatically. Also works for Let\'s Encrypt DNS validation.',
    cf_name: 'For Cloudflare, use a name in your own domain (e.g. vpn.example.com) as the server address',
    dd_h_dyndns2: 'IP notification only. For Let\'s Encrypt, forward TCP 80 to this server (not needed with the own CA). Free No-IP names must be confirmed on No-IP every 30 days.',
    dd_h_url: 'Opens the update URL given by your service. {ip} in the URL is replaced by the global IP address. IP notification only, so Let\'s Encrypt uses port 80.',
    dd_h_none: 'For a fixed global IP, or when the router or another machine already updates the name.',
    dd_token: 'Token', dd_server: 'Update server', dd_other: 'Other (enter it)', dd_server_host: 'Update server host', dd_user: 'User name', dd_pass: 'Password (or update key)',
    dd_url4: 'Update URL (IPv4)', dd_url6: 'Update URL (IPv6)',
    dd_now: 'Notify now', dd_off: 'Not used', dd_ok: 'Notifying', dd_ng: 'Notification failed',
    le_dns_of: '{s} DNS-01 (no port 80)', le_http_only: 'The current dynamic DNS cannot do DNS validation, so port 80 is used. Forward TCP 80 to this server on the router.',
    duck_name: 'For DuckDNS, use a server address like xxx.duckdns.org', bad_url: 'The URL must start with https://', ddns_incomplete: 'Dynamic DNS settings are incomplete (ID, password, etc.)',
    su_need_dd: 'Dynamic DNS settings are incomplete (choose "None" if not used)',
    le_http_mfs: 'On the same machine as Multi Frost Server, port 80 is used by Multi Frost Server, so Let\'s Encrypt is not available. With MyDNS.jp, DuckDNS or Cloudflare it works without port 80 (the own CA works with any service).',
    le_challenge: 'Validation', le_mydns: 'MyDNS DNS-01 (no port 80)', le_http: 'HTTP on port 80', le_email: 'E-mail (optional, expiry notices)',
    confirm_switch: 'Switch the certificate type?',
    ca_title: 'CA certificate (own CA)', ca_hint: 'The CA certificate for devices. It is already included in the iPhone / Mac / Windows profiles.',
    ca_dl_crt: 'CA certificate (.crt)', ca_dl_pem: 'CA certificate (.pem)',
    cakey_title: 'CA private key', cakey_hint: 'If the key leaks, traffic of devices trusting this CA could be impersonated. You can download it for safekeeping and remove it from the server (automatic renewal then stops).',
    cakey_dl: 'Download private key', cakey_rm: 'Remove from server', cakey_import: 'Restore private key',
    confirm_cakey_rm: 'Have you downloaded it? Automatic certificate renewal will stop.',
    cakey_paste: 'Paste the contents of the saved private key (.key)',
    mydns_enable: 'Notify IP to MyDNS', mydns_id: 'Master ID', mydns_pw: 'Password (only to change)', mydns_v6: 'Also notify IPv6',
    mydns_now: 'Notify now', mydns_last: 'Last: {t} / IP: {ip}',
    client_dns: 'DNS for clients', client_dns_hint: 'Comma separated (e.g. 1.1.1.1, 8.8.8.8)',
    web_access: 'Web UI access', web_private: 'LAN and VPN only (recommended)', web_any: 'Anywhere (including the Internet)',
    about: 'This server', version: 'Version', mode: 'Install type', mode_new: 'New (SoftEther installed by the kit)', mode_add: 'Add-on (existing SoftEther)',
    hub: 'Virtual HUB', pool: 'IKEv2 client addresses', tap: 'SoftEther client addresses',
    os_ios: 'iPhone / iPad', os_mac: 'Mac', os_windows: 'Windows', os_android: 'Android', os_linux: 'Linux',
    dl_hint: 'Pick a device to download its profile. Passwords are not included (entered when connecting).',
    ago_s: '{n}s ago', ago_m: '{n} min ago', ago_h: '{n} h ago', ago_d: '{n} days ago',
    softether: 'SoftEther error', internal: 'Server error', login_again: 'Please log in again',
    tab_net: 'Network', tab_term: 'Terminal',
    net_hint: 'Choose which adapters to use and how they get addresses (DHCP / static); open the sections on each adapter card to change them. The page may lose its connection for a moment. Unless you press "Keep" on the new address within {s} seconds, the change is rolled back automatically.',
    net_unavailable: 'This server does not use NetworkManager, so it cannot be configured here.',
    dev_ethernet: 'Wired LAN', dev_wifi: 'Wi-Fi', st_connected: 'Connected', st_disconnected: 'Not connected', st_unavailable: 'Unavailable (cable etc.)', st_unmanaged: 'Unmanaged',
    in_use_here: 'This page is reached through this adapter',
    use_adapter: 'Use this adapter', addr_now: 'Address now', gw: 'Gateway', dns: 'DNS', mac: 'MAC address', profile: 'Profile', ssid_now: 'Network',
    ip_method: 'Addressing', dhcp: 'DHCP (automatic)', static: 'Static IP', ip_addr: 'IP address', prefix: 'Prefix length (24 for 255.255.255.0)', dns_opt: 'DNS (comma separated; empty = gateway)',
    net_apply: 'Apply', net_confirm: 'Keep', net_revert: 'Revert now',
    net_pending: 'A network change is being tried. If you can see this page, press "Keep". Otherwise it reverts in {s} seconds.',
    net_pending_login: 'A network change is being tried. Log in and press "Keep". Otherwise it reverts in {s} seconds.',
    ip_now_is: 'Current: {m}', ip_unsaved: 'Not applied yet. Press "Apply" to change it.', ip_same: 'Same as the current setting.',
    net_moved: 'Moving to the new address: {u} (press "Keep" there within {s} seconds, or it reverts)',
    net_confirm_change: 'Change the settings of {d}? The page may lose its connection for a moment.',
    net_confirm_off: 'Stop using {d}? If this page goes through it, the connection drops (it reverts after {s} seconds). Continue?',
    bad_ip: 'Address, prefix length and gateway do not match', no_connection: 'No profile found for this adapter',
    wifi_choose: 'Wi-Fi network', wifi_scan: 'Scan', wifi_scanning: 'Scanning…', wifi_none: 'Nothing found', wifi_connect: 'Connect', wifi_pw: 'Password for {s}',
    bad_wifi_password: 'Wi-Fi passwords are 8 to 63 characters', wifi_open: '(open)',
    advanced: 'Advanced', term_enable: 'Enable the terminal (send commands without SSH)',
    term_enable_hint: 'Any command runs with administrator rights. Turn it on only while needed. Usable only from the LAN or over the VPN.',
    term_warn: 'Advanced feature. Commands run as root on the server exactly as typed. A mistake can break the server.',
    term_unlock_title: 'Enter the admin password again to start', term_unlock: 'Start', term_lock: 'Finish', term_clear: 'Clear',
    term_hint: 'Runs one command at a time and shows the result. Full-screen or interactive commands (nano, top, less, prompts) do not work. Use ↑↓ for history. Commands are logged.',
    term_disabled: 'The terminal is off (enable it in Settings)', term_locked: 'Enter the admin password again', running_cmd: 'Running…'
  }
};

// 追加・変更した文言
Object.assign(T.ja, {
  tab_vpn: 'VPN の方式',
  update_avail: '新しい版 v{v} があります。', upd_title: '更新', upd_check: '最新版か確かめる', upd_run: '更新する', upd_close: '閉じる',
  upd_state: 'いまの版: v{v} / 最新の版: {l}', upd_latest: 'v{v}', upd_unknown: '確かめられませんでした', upd_is_latest: '最新版です',
  upd_confirm: 'v{v} に更新します。設定はそのまま残ります。途中で画面が一度切れますが、終わると自動でつながり直します。続けますか?',
  upd_confirm_same: '最新版をもう一度入れ直します。設定はそのまま残ります。続けますか?',
  upd_running: '更新しています。終わるまでこの画面を開いたままにしてください(数分かかります)。',
  upd_restarting: '画面が入れ直されています。つながり直すのを待っています…',
  upd_done: 'v{v} に更新しました。', upd_failed: '更新に失敗しました。下の記録を確かめてください。', update_running: 'いま更新しています',
  vpn_ipsec_title: 'IKEv2(strongSwan)か L2TP/IPsec など(SoftEther)か(どちらか一方)',
  vpn_ipsec_hint: 'IKEv2(strongSwan)と、L2TP/IPsec・L2TPv3/IPsec・EtherIP/IPsec(SoftEther)は、どちらも IPsec で同じポート(UDP 500 / 4500)を使うので、どちらか一方だけを使えます。',
  vpn_ikev2: 'IKEv2(strongSwan)', vpn_ipsec: 'L2TP/IPsec など(SoftEther)',
  vpn_now: 'いまの方式:「{m}」。', vpn_unsaved: 'まだ反映していません。下の「この設定にする」を押すと切り替わります。',
  vpn_l2tp: 'L2TP/IPsec(スマホ・パソコンの接続)', vpn_etherip: 'L2TPv3/IPsec・EtherIP/IPsec(ルーターとの拠点間接続)',
  vpn_psk: 'IPsec の事前共有キー', vpn_l2tp_hub: 'L2TP でつなぐ仮想 HUB(ユーザー名に @HUB 名を付けなかったとき)',
  vpn_l2tp_note: 'L2TP/IPsec の端末には、サーバーのアドレス・ユーザー名・パスワード・事前共有キーを入れてつなぎます。Android 12 以降は L2TP/IPsec を使えません(IKEv2 を使ってください)。',
  vpn_ikev2_note: 'IKEv2 の端末用の設定ファイルは「ユーザー」画面から受け取れます。',
  vpn_other_title: '一緒に使える方式', vpn_other_hint: 'OpenVPN と MS-SSTP は、上でどちらを選んでいても一緒に使えます。',
  vpn_openvpn_ports: 'OpenVPN の UDP ポート(カンマ区切り)', vpn_openvpn_dl: 'OpenVPN の接続設定ファイル',
  vpn_guard_hint: 'ここで決めた設定は、このサーバーが守ります。Server Manager やコマンドなど、この画面以外から変えられたときは、1 分以内に元に戻して、どこが変えられたかを画面の一番上でお知らせします。',
  vpn_hub_none: 'この仮想 HUB はありません。@HUB 名を付けずに L2TP でつなぐと、ユーザー名とパスワードのエラーになります。{h} を選んでください。',
  vpn_hub_empty: 'この仮想 HUB にはユーザーがいません。@HUB 名を付けずに L2TP でつなぐと、ユーザー名とパスワードのエラーになります。ふだんは {h} を選びます。',
  vpn_cut_ikev2: 'この画面は IKEv2 でつないで開いています。L2TP/IPsec など(SoftEther)に切り替えると、この接続はすぐに切れ、IKEv2 ではつながらなくなります。切り替えたあとは、L2TP/IPsec の接続(事前共有キー・ユーザー名・パスワード)でつなぎ直してください。外から使っているときは、つなぎ直せる端末があることを確かめてから切り替えてください。続けますか?',
  vpn_cut_softether: 'この画面は SoftEther の方式(L2TP/IPsec・OpenVPN・MS-SSTP など)でつないで開いています。IKEv2 に切り替えると、L2TP/IPsec でつないでいる場合はこの接続がすぐに切れ、L2TP/IPsec ではつながらなくなります(OpenVPN・MS-SSTP はそのまま使えます)。切り替えたあとは、IKEv2 の接続でつなぎ直してください。外から使っているときは、つなぎ直せる端末があることを確かめてから切り替えてください。続けますか?',
  mss_title: '通信の大きさ(MSS)', mss_hint: 'VPN の中を通る TCP の大きさの上限です。大きすぎると、IPsec で包んだときに回線で分割され、遅くなります。ふだんは 1300 のままにします(PPPoE・IPoE の回線でも収まる値)。遅いときに 1280 など少し小さくすると改善することがあります。',
  mss_label: 'MSS の上限(1200〜1460)', bad_mss: 'MSS は 1200〜1460 の数字で入れてください',
  vpn_apply: 'この設定にする', vpn_confirm: 'VPN の方式の設定を変えます。いまつながっている端末は一度切れることがあります。続けますか?',
  bad_ports: 'ポート番号が正しくありません', need_psk: '事前共有キーを入れてください',
  secret_set: '●●●●●●●●(入力済み)', secret_keep: '変えるときだけ入力してください。空のまま保存すると、いまの値のまま使います。',
  guard_title: 'Web 画面以外から設定が変えられていたので、元に戻しました({t})',
  guard_err_auth: 'Web 管理画面のパスワード(SoftEther VPN の管理パスワード)が Web 画面以外で変えられたため、設定を確かめられません。新しいパスワードでログインし直すと、確かめるのを再開します。',
  guard_err_connect: 'SoftEther に接続できないため、設定を確かめられません。',
  guard_ack: '確認しました', guard_psk_changed: '事前共有キー: 変えられていました → 元のキーに戻しました',
  g_ikev2: 'strongSwan(IKEv2 対応)', g_l2tp_ipsec: 'L2TP/IPsec', g_etherip: 'L2TPv3/IPsec・EtherIP/IPsec', g_l2tp_raw: 'L2TP(IPsec なし)',
  g_l2tp_hub: 'L2TP の仮想 HUB', g_openvpn: 'OpenVPN', g_openvpn_ports: 'OpenVPN のポート', g_sstp: 'MS-SSTP',
  v_on: 'オン', v_off: 'オフ', v_running: '動いていた', v_stopped: '止めた',
  names_title: 'サーバーのアドレス', names_main: 'サーバーのアドレス(端末の設定ファイルと案内は、このアドレスで作ります)',
  names_hint: '端末が外からつなぐときのアドレスです。ふつうはダイナミック DNS の名前(例: myvpn.mydns.jp)を入れます。固定のグローバル IP アドレスがあるときは、その IP アドレスか、それを指す自分のドメインでもかまいません。',
  names_alt: '別のアドレス(ふつうは空)', names_alt_hint: 'サーバーのアドレスとは別の名前でもつなげるようにしたいときだけ、1 行に 1 つずつ書きます(例: 前から使っている SoftEther のダイナミック DNS の名前)。自前CA の証明書には、ここに書いた名前も入れます。',
  names_le_note: 'Let\'s Encrypt の証明書は、サーバーのアドレスにだけ使えます(IP アドレスには使えません)。別のアドレスでつなぐときは、自前CA を使ってください。',
  need_new_ca: '新しい名前を入れるには、自前CA を作り直す必要があります。作り直すと、端末に CA 証明書を入れ直してもらう必要があります。作り直しますか?',
  le_ip: 'Let\'s Encrypt は IP アドレスでは使えません。自前CA に切り替えてください。', bad_name: '名前が正しくありません',
  ddns_title: 'SoftEther のダイナミック DNS', ddns_name_now: '名前', ddns_ip: 'いまの IP', ddns_err: 'エラー', ddns_off_state: '使っていません',
  ddns_hint: 'ダイナミック DNS(MyDNS など。「設定」の一番上)を使っている場合や、固定のグローバル IP を持っている場合は、SoftEther のダイナミック DNS は要りません。止めてもかまいません。',
  ddns_use: '使う', ddns_nouse: '使わない', ddns_name: '名前を変える(○○.softether.net の ○○ の部分)', ddns_rename: '名前を変える',
  ddns_confirm_off: 'SoftEther のダイナミック DNS を止めます。切り替えのため SoftEther を一度止めるので、つながっている端末はすべて一度切れます。続けますか?',
  ddns_confirm_on: 'SoftEther のダイナミック DNS を使うようにします。切り替えのため SoftEther を一度止めるので、つながっている端末はすべて一度切れます。続けますか?',
  ddns_no_toggle: 'SoftEther がサービスとして登録されていないため、ここでは切り替えられません。', bad_ddns_name: '名前は英小文字・数字・- で 3〜32 文字です',
  client_dns_label: 'カンマ区切り', dns_hint: '空白で保存すると、LAN の DHCP サーバーが配っている DNS({d})を入れます。書いた場合は、書いた DNS だけを VPN の端末に配ります。',
  mydns_pw: 'パスワード',
  cert_mode_now: 'いまの方式:「{m}」。', cert_unsaved: 'まだ反映していません。「適用」を押すと切り替わります。',
  term_hint: 'SSH と同じように使えます(入力を待つコマンド・nano・top なども使えます)。最初に「{u}」のパスワードを聞かれます。管理者の権限が要るときは sudo を使ってください。使い始め・終わりの時刻とユーザーは記録に残ります。',
  term_reconnect: 'つなぎ直す', term_connecting: 'つないでいます…', term_connected: 'つながっています', term_closed: '終わりました(「つなぎ直す」で新しく始められます)',
  term_failed: 'つなげませんでした',
  admin_password: 'Web 管理画面のパスワード',
  login_hint: 'SoftEther VPN をすでに使っている場合は、SoftEther VPN の管理パスワードでログインできます。ログインしたあと「設定」で変えられます。',
  psk_show: 'キーを表示する', psk_ask: '事前共有キーを表示します。Web 管理画面のパスワードを入れてください。', psk_is: '事前共有キー: {k}',
  wifi_unused: '使っていません(有線 LAN で接続中)',
  su_title: 'はじめの設定', su_code_hint: '導入したときに画面(SSH など)の最後に出た「設定コード」(8 けたの数字)を入れてください。忘れたときは、同じ 1 行の導入をもう一度実行すると、新しいコードが出ます。',
  su_code: '設定コード', su_next: '次へ', wrong_code: '設定コードが違います', setup_code: '設定コードを入れ直してください',
  su_existing: 'いまの SoftEther VPN', su_existing_pw: 'SoftEther VPN の管理パスワード(これが Web 管理画面のパスワードになります)',
  su_probe: '読み取る', su_hub_ike: 'IKEv2 をつなぐ仮想 HUB',
  su_pw_hint: 'Web 管理画面にログインするパスワードです(SoftEther VPN の管理パスワードにもなります)。8 文字以上。',
  su_hubname: '仮想 HUB の名前', su_fqdn: 'サーバーのアドレス',
  su_fqdn_hint: '端末が外からつなぐときのアドレスです。ふつうはダイナミック DNS の名前(例: myvpn.mydns.jp)を入れます。固定のグローバル IP アドレスがあるときは、その IP アドレスか、それを指す自分のドメインでもかまいません。IP アドレスのときは、自前CA を使います。',
  su_ranges_hint: 'LAN と重ならない範囲を提案しています。そのままで大丈夫です。',
  su_first: '最初のユーザー', su_first_hint: 'VPN でつなぐ人のユーザー名とパスワードです。あとで「ユーザー」の画面でも作れます(空のままでもかまいません)。',
  su_run: 'この内容で設定する', su_running: '設定しています。数分かかります。この画面を開いたままにしてください(途中で一度つながりが切れることがあります)。',
  su_ok: '設定が終わりました。「ログイン画面へ」を押して、Web 管理画面のパスワードでログインしてください。',
  su_failed: '設定に失敗しました。下の記録を見て、内容を直してからやり直してください。', su_to_login: 'ログイン画面へ', su_back: '入力に戻る',
  su_need_probe: '先に「読み取る」を押してください', su_need_mydns: 'MyDNS のマスターID とパスワードを入れてください(使わないときはチェックを外します)', su_cert_ip: 'IP アドレスのときは、自前CA を使います',
  upnp_title: 'ルーターに自動で頼む(UPnP)', upnp_hint: 'ルーターが UPnP に対応していてオンになっていれば、上のうち VPN に要るポート(SoftEther の管理の入口になるポートは除く)の転送を、このサーバーからルーターに頼みます。押したときだけ頼みます。',
  upnp_add: 'ルーターに頼む', upnp_remove: '頼んだ転送を取り消す', upnp_ok: '転送できました(→ {ip})', upnp_ng: '断られました',
  upnp_notfound: 'UPnP に対応したルーターが見つかりません(ルーターの UPnP がオフか、対応していません)。ルーターの設定画面で転送してください。', upnp_removed: '{n} 件の転送を取り消しました',
  line_title: '回線の種類', line_hint: 'この家の回線が、外からの接続を IPv4 で受け付けられるかを調べます。', line_check: '回線を調べる',
  line_global: 'IPv4 でそのまま受け付けられる回線です(v6プラスなど一部の回線では、使えるポートが限られることがあります)。',
  line_dslite: 'DS-Lite の回線です。IPv4 では外からの接続を受け付けられません。IPv6 での受け入れを使ってください。',
  line_cgnat: '回線事業者の NAT の内側です(CGNAT)。IPv4 では外からの接続を受け付けられません。IPv6 での受け入れを使うか、固定 IP などのサービスを検討してください。',
  line_double_nat: 'ルーターの外にもう 1 台ルーターがあります(二重ルーター)。外側のルーターでも転送が必要です。',
  line_unknown_router: 'ルーターに聞けませんでした(UPnP がオフなど)。外から見た IPv4 だけ分かりました。',
  line_mismatch: 'ルーターの IPv4 と外から見た IPv4 が違います。回線事業者の NAT の内側の可能性があります。',
  line_no_v4: 'IPv4 でインターネットにつながっていません。', line_unknown: '分かりませんでした。',
  line_pub4: '外から見た IPv4: {ip}', line_router4: 'ルーターが持っている IPv4: {ip}', line_v6: 'このサーバーの IPv6: {ip}', line_no_v6: 'このサーバーには IPv6 のアドレスがありません',
  v6_title: 'IPv6 での受け入れ', v6_on: 'IPv6 でも受け付ける',
  v6_hint: 'このサーバーの IPv6 アドレス: {ip}。オンにすると、MyDNS に IPv6 も通知し、IPv6 アドレスが日々変わらないようにします。ルーターの IPv6 のファイアウォール(IPv6 フィルター)で、このアドレスへの UDP 500・4500(SSTP を使うなら TCP 443)を通してください。',
  v6_none: 'このサーバーには IPv6 のアドレスがないため、使えません。',
  rg_lan: 'IKEv2 の端末を LAN と同じネットワークに置く', rg_lan_hint: 'IKEv2 の端末に、LAN({n})のアドレスを振ります。端末は LAN の機器から直接見えます(このサーバーが代わりに答えます)。ルーターの DHCP が配る範囲と重ならない範囲を、始まりと終わりで決めてください。このサーバー自身({me})は入れないでください。',
  no_lan: 'LAN のネットワークが分かりません', pool_has_server: '振る範囲に、このサーバー自身のアドレスが入っています',
  env_title: 'いまの SoftEther VPN の様子',
  users_hint_ikev2: 'ここで加えたユーザーは、IKEv2 と、SoftEther の方式(OpenVPN・MS-SSTP・SoftEther のクライアント)でつなげます。端末ごとのボタンから、IKEv2 の設定ファイルを受け取れます。Server Manager で加えたユーザーも 1 分ほどで IKEv2 に反映されます。',
  users_hint_ipsec: 'ここで加えたユーザーは、L2TP/IPsec・OpenVPN・MS-SSTP・SoftEther のクライアントでつなげます。端末の設定は、ユーザーごとの「接続の情報」を見てください。',
  m_ikev2: 'IKEv2', m_l2tp: 'L2TP/IPsec', m_openvpn: 'OpenVPN', m_sstp: 'MS-SSTP',
  conn_info: '接続の情報',
  ci_server: 'サーバーのアドレス: {s}', ci_user: 'ユーザー名: {u}', ci_pw: 'パスワード: このユーザーのパスワード(ここには表示しません)',
  ci_l2tp: '【L2TP/IPsec】事前共有キーは、「VPN の方式」の「キーを表示する」で確かめられます。',
  ci_l2tp_win: 'Windows: 設定 → ネットワークとインターネット → VPN → VPN を追加。VPN の種類「事前共有キーを使った L2TP/IPsec」、サインイン情報の種類「ユーザー名とパスワード」。',
  ci_l2tp_ios: 'iPhone / iPad: 設定 → 一般 → VPN とデバイス管理 → VPN → VPN 構成を追加。タイプ「L2TP」、アカウント・パスワード・シークレット(事前共有キー)を入れます。',
  ci_l2tp_android: 'Android(11 以前): 設定 → ネットワーク → VPN → 追加。タイプ「L2TP/IPSec PSK」。Android 12 以降は L2TP/IPsec を使えないので、IKEv2 に切り替えて使ってください。',
  ci_sstp: '【MS-SSTP】Windows: VPN の種類「Secure Socket トンネリング プロトコル(SSTP)」。サーバーの証明書を端末が信頼している必要があります(「証明書」の画面)。',
  ci_openvpn: '【OpenVPN】「OpenVPN の接続設定ファイル」を受け取り、OpenVPN Connect などのアプリで読み込みます。ユーザー名とパスワードは、つなぐときに入れます。',
  un_title: '取り外し(アンインストール)', copy: 'コピー', copied: 'コピーしました',
  un_hint: 'VPN Frost SE を外すときは、SSH か「ターミナル」で次のコマンドを実行してください。SoftEther VPN 本体とそのユーザーは残ります。設定と証明書も残るので、下の「入れ直すとき」のコマンドでもう一度入れると、元の設定のまま動きます。',
  un_purge: '設定と証明書も消すとき:', un_reinstall: '入れ直すとき(取り外したあと、SSH で実行します。設定と証明書を消したときは、ブラウザでの初期設定からやり直します):',
  psk_short: '事前共有キーが 8 文字より短いため、推測されやすくなります(SoftEther の初期値「vpn」など)。前の環境の端末をそのまま使うためなら、このまま続けてかまいません。続けますか?', bad_psk: '事前共有キーは 255 文字までで、表示できる文字にしてください',
  s_ikev2: 'strongSwan(IKEv2 対応)', 
  rg_title: 'VPN接続中の端末に振るIPアドレス', d_addr: 'VPN接続中の端末に振るIPアドレス', d_addr_ike: '',
  rg_net: '範囲(ネットワーク)', rg_start: '振る範囲の始まり', rg_end: '振る範囲の終わり', rg_lease: '貸し出す時間(時間)',
  rg_ike_hint: '始まりと終わりが空なら、範囲全部を使います。strongSwan は VPN がつながっている間だけアドレスを渡し、切れたら返してもらいます。',
  rg_range_hint: '始まりと終わりが空なら、範囲の 10 番目から最後までを振ります(1 番目はこのサーバーが使います)。',
  rg_lease_hint: '「貸し出す時間」は、仮想 DHCP がアドレスを貸す期限です。strongSwan(IKEv2 対応)はつながっている間だけ渡すので、この設定はありません。',
  bad_pool_range: 'strongSwan(IKEv2 対応)の振る範囲が正しくありません(範囲の中で、始まり ≦ 終わりにしてください)',
  rg_hint: 'VPN でつないだ端末に配るアドレスの範囲です。LAN やほかのネットワークと重ならない範囲にしてください(重なる値は保存できません)。変えると、つながっている端末は一度切れます。',
  rg_used: 'このサーバーが知っているネットワーク(重ねられません): {n}', rg_pool: 'IKEv2 の端末', rg_tap: 'SoftEther の方式の端末', 
  rg_suggest: '重ならない範囲を提案する', rg_save: 'この範囲にする', rg_confirm: 'アドレスの範囲を変えます。つながっている端末は一度切れます。続けますか?', rg_suggested: '提案した範囲を入れました。よければ「この範囲にする」を押してください。',
  bad_range: '範囲が正しくありません(例: 10.210.0.0/24。/16〜/29 のプライベートアドレス)', range_overlap_self: 'IKEv2 と SoftEther の方式の範囲が重なっています',
  range_overlap_lan: 'LAN やほかのネットワークと重なっています', bad_dhcp_range: '配る範囲が正しくありません(SoftEther の方式の範囲の中で、1 番目を含まない範囲にしてください)',
  dhcp_use: '使う', dhcp_nouse: '使わない',
  dhcp_when_off: '次の場合は「使わない」にしてください。',
  dhcp_off_etherip: 'EtherIP / L2TPv3 で、相手の拠点の LAN を仮想 HUB につないでいるとき(相手の拠点の機器にまでアドレスを配ってしまい、相手のルーターの DHCP とぶつかります)',
  dhcp_off_bridge: '仮想 HUB を家の LAN にもつなぎ(ブリッジ)、ルーターの DHCP を使うとき(DHCP が 2 つになります)',
  dhcp_off_securenat: 'SoftEther の SecureNAT を使うとき(SecureNAT にも DHCP があり、2 つになります)',
  dhcp_off_warn: '「使わない」にすると、L2TP/IPsec・OpenVPN・MS-SSTP の端末は、ほかの DHCP からアドレスをもらう必要があります。ほかに何もないと、つながっても通信できません。',
  dhcp_confirm_off: '仮想 DHCP を止めます。SoftEther の方式の端末は、ほかの DHCP からアドレスをもらう必要があります。続けますか?',
  dhcp_confirm_on: '仮想 DHCP を動かします。仮想 HUB にほかの DHCP があるとぶつかります。続けますか?',
  secert_title: 'SoftEther VPN の証明書', secert_on: 'SoftEther VPN(MS-SSTP・OpenVPN・SoftEther のクライアント)にも同じ証明書を使う',
  secert_hint: 'MS-SSTP(Windows)は、信頼できて名前の合う証明書でないとつながりません。オンにすると、この画面の証明書を SoftEther VPN にも入れます(更新したときも自動で入れ直します)。既存の SoftEther に追加したときは、いまの証明書を残すため初期はオフです。',
  s_dhcp: '仮想 DHCP(SoftEther の方式の端末にアドレスを配る)', s_softether: 'SoftEther VPN', 
  d_service: '動作', d_connected: '接続中', 
  d_stopped_by_mode: '止めています', d_off_ipsec: '使っていません(SoftEther の L2TP/IPsec などを使用中)',
  d_methods: '使っている方式', d_methods_none: 'なし(SoftEther のクライアントだけ)', d_methods_sub: '「VPN の方式」で切り替え',
  d_dhcp_off: '使っていません', d_dhcp_idle: 'SoftEther のクライアントでつなぐときだけ使います',
  d_name: 'サーバーのアドレス', d_net: 'LAN でのアドレス', d_guard: '設定の見張り', d_guard_ok: '守っています', d_guard_ng: '確かめられません',
  d_server: 'このサーバー(共通)', d_server_sub: '名前・ネットワーク・見張り・版',
  f_client: '端末', f_server: 'このサーバーが中継', f_lan: 'LAN・インターネット', f_hub: '仮想 HUB「{h}」', f_dhcp: '仮想 DHCP({n})', f_existing: 'いまの SoftEther の設定どおり',
  term_warn: '上級者向けの機能です。コマンドはこのサーバーのユーザーとして動きます。sudo で管理者の権限を使うときは、操作を誤るとサーバーが動かなくなることがあるので注意してください。',
  term_user: 'ターミナルで入るユーザー(空なら、最初に作られたユーザー)', bad_term_user: 'そのユーザーはこのサーバーにいません(普通のユーザーを指定してください)',
  term_no_user: 'ターミナルで入るユーザーが見つかりません(設定で指定してください)',
  term_enable_hint: 'このサーバーのユーザー(Raspberry Pi Imager で作ったユーザーなど)のパスワードで入ります。使うときだけオンにしてください。LAN と VPN の中からだけ使えます。',
  pw_title: 'Web 管理画面のパスワードを変える',
  pw_hint: 'このパスワードは SoftEther VPN の管理パスワードと同じものです。ここで変えると、Server Manager で使うパスワードも同じものに変わります。',
  pw_current: 'いまのパスワード', pw_new: '新しいパスワード(8 文字以上)', pw_new2: '新しいパスワード(もう一度)', pw_save: 'パスワードを変える', pw_done: 'パスワードを変えました',
  ip_addr: 'IP アドレス', prefix: 'プレフィックス長', dns_opt: 'DNS',
  static_hint: 'プレフィックス長は、255.255.255.0 なら 24 です。DNS はカンマ区切りで、空ならゲートウェイを使います。',
  ports_title: 'ルーターで転送するポート', ports_to: 'ルーターのポート転送(ポートマッピング)で、次のポートをこのサーバー({ip})に向けてください。いま使っている方式に合わせて出しています。',
  ports_link: 'ルーターで転送するポートは「VPN の方式」の画面に出ています。', ports_go: '見る',
  p_ikev2: 'IKEv2', p_ipsec: 'L2TP/IPsec・L2TPv3/IPsec・EtherIP/IPsec', p_openvpn: 'OpenVPN', p_sstp: 'MS-SSTP',
  p_softether: 'SoftEther のクライアント・拠点間接続(使う場合だけ)', p_le: 'Let\'s Encrypt の認証(80 番ポートの方法のとき)', p_web: 'Web 管理画面(どこからでも開ける設定のとき)',
  pn_web: 'Web 管理画面のポート(9443)は、ふつうは転送しないでください(LAN と VPN の中から開く作りです)。',
  pn_softether: 'SoftEther の待ち受けポートは、Server Manager の管理の入口も兼ねています。SoftEther のクライアント・SSTP・拠点間接続を使わないなら、転送しないほうが安全です。',
  pn_router_vpn: 'ルーター自身の VPN 機能(IPsec・L2TP)がオンだと、UDP 500・4500 をルーターが受け取ってしまいます。その場合はオフにしてください。',
  pn_hairpin: '家の中の Wi-Fi から外向きの名前で試すと、ルーターによってはつながりません。試すときはモバイル回線でつないでください。'
});
Object.assign(T.en, {
  tab_vpn: 'VPN protocols',
  update_avail: 'Version v{v} is available.', upd_title: 'Update', upd_check: 'Check for updates', upd_run: 'Update', upd_close: 'Close',
  upd_state: 'Installed: v{v} / Latest: {l}', upd_latest: 'v{v}', upd_unknown: 'could not check', upd_is_latest: 'Up to date',
  upd_confirm: 'Update to v{v}? Settings are kept. The page reconnects by itself when done.',
  upd_confirm_same: 'Reinstall the latest version? Settings are kept.',
  upd_running: 'Updating. Keep this page open (takes a few minutes).', upd_restarting: 'The web UI is restarting. Waiting to reconnect…',
  upd_done: 'Updated to v{v}.', upd_failed: 'The update failed. See the log below.', update_running: 'An update is already running',
  vpn_ipsec_title: 'IKEv2 (strongSwan) or L2TP/IPsec etc. (SoftEther) — one of them',
  vpn_ipsec_hint: 'IKEv2 (strongSwan) and L2TP/IPsec, L2TPv3/IPsec, EtherIP/IPsec (SoftEther) are all IPsec and use the same ports (UDP 500 / 4500), so only one of them can be used.',
  vpn_ikev2: 'IKEv2 (strongSwan)', vpn_ipsec: 'L2TP/IPsec etc. (SoftEther)',
  vpn_now: 'Current: {m}', vpn_unsaved: 'Not applied yet. Press "Apply" below.',
  vpn_l2tp: 'L2TP/IPsec (phones and PCs)', vpn_etherip: 'L2TPv3/IPsec, EtherIP/IPsec (site-to-site with routers)',
  vpn_psk: 'IPsec pre-shared key', vpn_l2tp_hub: 'Virtual HUB for L2TP (when the user name has no @HUB)',
  vpn_l2tp_note: 'L2TP/IPsec clients need the server name, user name, password and pre-shared key. Android 12 and later cannot use L2TP/IPsec (use IKEv2).',
  vpn_ikev2_note: 'IKEv2 client files are on the Users page.',
  vpn_other_title: 'Protocols that work together', vpn_other_hint: 'OpenVPN and MS-SSTP work with either choice above.',
  vpn_openvpn_ports: 'OpenVPN UDP ports (comma separated)', vpn_openvpn_dl: 'OpenVPN config files',
  vpn_guard_hint: 'This server keeps these settings. If they are changed elsewhere (Server Manager, commands), they are restored within a minute and the changes are shown at the top of the page.',
  vpn_hub_none: 'This virtual HUB does not exist. L2TP users without @HUB will get a user name / password error. Choose {h}.',
  vpn_hub_empty: 'This virtual HUB has no users. L2TP users without @HUB will get a user name / password error. Normally choose {h}.',
  vpn_cut_ikev2: 'This page is open over IKEv2. Switching to L2TP/IPsec etc. (SoftEther) cuts this connection immediately and IKEv2 stops working. Reconnect with L2TP/IPsec (pre-shared key, user name, password). If you are away, make sure a device can reconnect first. Continue?',
  vpn_cut_softether: 'This page is open over a SoftEther protocol (L2TP/IPsec, OpenVPN, MS-SSTP, etc.). Switching to IKEv2 cuts L2TP/IPsec connections immediately (OpenVPN and MS-SSTP keep working). Reconnect with IKEv2. If you are away, make sure a device can reconnect first. Continue?',
  mss_title: 'Packet size (MSS)', mss_hint: 'Upper limit of TCP segment size inside the VPN. If too large, packets are fragmented on the line after IPsec encapsulation, which is slow. Keep 1300 normally (fits PPPoE / IPoE lines). Try a little smaller (e.g. 1280) if slow.',
  mss_label: 'MSS limit (1200–1460)', bad_mss: 'Enter MSS as a number from 1200 to 1460',
  vpn_apply: 'Apply', vpn_confirm: 'Change the VPN protocol settings? Connected clients may be disconnected once.',
  bad_ports: 'Invalid port number', need_psk: 'Enter a pre-shared key',
  secret_set: '●●●●●●●● (saved)', secret_keep: 'Type only to change it. Leaving it empty keeps the current value.',
  guard_title: 'Settings were changed outside this web UI and have been restored ({t})',
  guard_err_auth: 'The web console password (SoftEther VPN admin password) was changed elsewhere, so settings cannot be checked. Log in again with the new password to resume.',
  guard_err_connect: 'Cannot reach SoftEther, so settings cannot be checked.',
  guard_ack: 'OK', guard_psk_changed: 'Pre-shared key: was changed → restored',
  g_ikev2: 'strongSwan (IKEv2)', g_l2tp_ipsec: 'L2TP/IPsec', g_etherip: 'L2TPv3/IPsec, EtherIP/IPsec', g_l2tp_raw: 'L2TP (no IPsec)',
  g_l2tp_hub: 'L2TP virtual HUB', g_openvpn: 'OpenVPN', g_openvpn_ports: 'OpenVPN ports', g_sstp: 'MS-SSTP',
  v_on: 'on', v_off: 'off', v_running: 'was running', v_stopped: 'stopped',
  names_title: 'Server address', names_main: 'Server address (client files and guides use this address)',
  names_hint: 'The address devices use to connect from outside. Usually a dynamic DNS name (e.g. myvpn.mydns.jp). With a fixed global IP address, you can use that IP address or your own domain pointing to it.',
  names_alt: 'Other addresses (usually empty)', names_alt_hint: 'Only if devices should also connect with another name, list it here, one per line (e.g. the SoftEther dynamic DNS name you used before). The own-CA certificate includes these names too.',
  names_le_note: 'A Let\'s Encrypt certificate covers only the server address (not an IP address). To connect with other addresses, use the own CA.',
  need_new_ca: 'Adding this name requires a new own CA. Clients must install the new CA certificate. Recreate the CA?',
  le_ip: 'Let\'s Encrypt cannot be used with an IP address. Switch to the own CA.', bad_name: 'Invalid name',
  ddns_title: 'SoftEther dynamic DNS', ddns_name_now: 'Name', ddns_ip: 'Current IP', ddns_err: 'Error', ddns_off_state: 'Not used',
  ddns_hint: 'If you use the dynamic DNS above (MyDNS etc.) or have a fixed global IP, SoftEther dynamic DNS is not needed and can be turned off.',
  ddns_use: 'Use', ddns_nouse: 'Do not use', ddns_name: 'New name (the xxx in xxx.softether.net)', ddns_rename: 'Rename',
  ddns_confirm_off: 'Turn off SoftEther dynamic DNS? SoftEther restarts, so all connected clients are disconnected once.',
  ddns_confirm_on: 'Turn on SoftEther dynamic DNS? SoftEther restarts, so all connected clients are disconnected once.',
  ddns_no_toggle: 'SoftEther is not registered as a service, so this cannot be switched here.', bad_ddns_name: 'Use 3–32 lowercase letters, digits or -',
  client_dns_label: 'Comma separated', dns_hint: 'If saved empty, the DNS from the LAN DHCP server ({d}) is used. If you enter DNS servers, only those are given to VPN clients.',
  mydns_pw: 'Password',
  cert_mode_now: 'Current: {m}', cert_unsaved: 'Not applied yet. Press "Apply" to switch.',
  term_hint: 'Works like SSH (interactive commands, nano, top and so on work). You are asked for the password of "{u}" first. Use sudo for administrator tasks. Start/end times and the user are logged.',
  term_reconnect: 'Reconnect', term_connecting: 'Connecting…', term_connected: 'Connected', term_closed: 'Ended (press "Reconnect" to start again)',
  term_failed: 'Could not connect',
  admin_password: 'Web console password',
  login_hint: 'If you already use SoftEther VPN, log in with the SoftEther VPN admin password. You can change it in Settings after logging in.',
  psk_show: 'Show key', psk_ask: 'Enter the web console password to show the pre-shared key.', psk_is: 'Pre-shared key: {k}',
  wifi_unused: 'Not used (wired LAN connected)',
  su_title: 'Initial setup', su_code_hint: 'Enter the 8-digit setup code shown at the end of the install (e.g. in SSH). If you lost it, run the same one-line install again to get a new code.',
  su_code: 'Setup code', su_next: 'Next', wrong_code: 'Wrong setup code', setup_code: 'Enter the setup code again',
  su_existing: 'Current SoftEther VPN', su_existing_pw: 'SoftEther VPN admin password (becomes the web console password)',
  su_probe: 'Read', su_hub_ike: 'Virtual HUB for IKEv2',
  su_pw_hint: 'Password for the web console (also the SoftEther VPN admin password). 8+ characters.',
  su_hubname: 'Virtual HUB name', su_fqdn: 'Server address',
  su_fqdn_hint: 'The address devices use to connect from outside. Usually a dynamic DNS name (e.g. myvpn.mydns.jp). With a fixed global IP address, use that IP or your own domain pointing to it. With an IP address the own CA is used.',
  su_ranges_hint: 'Ranges that do not overlap your LAN are suggested; you can keep them.',
  su_first: 'First user', su_first_hint: 'User name and password for VPN clients. You can also add users later (may be left empty).',
  su_run: 'Set up with these values', su_running: 'Setting up. This takes a few minutes; keep this page open (the connection may drop once).',
  su_ok: 'Setup finished. Press "Go to login" and log in with the web console password.',
  su_failed: 'Setup failed. Check the log, fix the values and try again.', su_to_login: 'Go to login', su_back: 'Back to the form',
  su_need_probe: 'Press "Read" first', su_need_mydns: 'Enter the MyDNS master ID and password (or uncheck MyDNS)', su_cert_ip: 'An IP address uses the own CA',
  upnp_title: 'Ask the router automatically (UPnP)', upnp_hint: 'If the router supports UPnP and it is on, this server asks it to forward the VPN ports above (not the SoftEther admin ports). Only when you press the button.',
  upnp_add: 'Ask the router', upnp_remove: 'Cancel forwarding', upnp_ok: 'Forwarded (→ {ip})', upnp_ng: 'Refused',
  upnp_notfound: 'No UPnP router found (UPnP is off or unsupported). Set forwarding in the router settings.', upnp_removed: 'Removed {n} forwarding entries',
  line_title: 'Line type', line_hint: 'Checks whether your line accepts incoming IPv4 connections.', line_check: 'Check the line',
  line_global: 'Incoming IPv4 works (some lines such as v6 Plus limit usable ports).',
  line_dslite: 'DS-Lite line: incoming IPv4 is not possible. Use IPv6.',
  line_cgnat: 'Behind carrier-grade NAT: incoming IPv4 is not possible. Use IPv6 or a fixed-IP service.',
  line_double_nat: 'Another router is in front of your router (double NAT). Forward ports on the outer router too.',
  line_unknown_router: 'Could not ask the router (UPnP off?). Only the public IPv4 is known.',
  line_mismatch: 'The router\'s IPv4 differs from the public IPv4; probably behind carrier NAT.',
  line_no_v4: 'No IPv4 internet connection.', line_unknown: 'Unknown.',
  line_pub4: 'Public IPv4: {ip}', line_router4: 'Router IPv4: {ip}', line_v6: 'Server IPv6: {ip}', line_no_v6: 'This server has no IPv6 address',
  v6_title: 'Accept over IPv6', v6_on: 'Also accept over IPv6',
  v6_hint: 'Server IPv6: {ip}. When on, MyDNS is also notified of IPv6 and the IPv6 address is kept stable. Allow UDP 500 / 4500 (and TCP 443 for SSTP) to this address in the router\'s IPv6 firewall.',
  v6_none: 'This server has no IPv6 address, so this cannot be used.',
  rg_lan: 'Put IKEv2 clients on the LAN', rg_lan_hint: 'IKEv2 clients get LAN ({n}) addresses and are directly reachable from LAN devices (this server answers for them). Choose a start and end outside the router\'s DHCP range, not including this server ({me}).',
  no_lan: 'The LAN network is unknown', pool_has_server: 'The range includes this server\'s own address',
  env_title: 'Current SoftEther VPN',
  users_hint_ikev2: 'Users added here can connect with IKEv2 and with SoftEther protocols (OpenVPN, MS-SSTP, SoftEther clients). Download IKEv2 files with the device buttons. Users added in Server Manager reach IKEv2 within about a minute.',
  users_hint_ipsec: 'Users added here can connect with L2TP/IPsec, OpenVPN, MS-SSTP and SoftEther clients. See each user\'s "Connection info" for client settings.',
  m_ikev2: 'IKEv2', m_l2tp: 'L2TP/IPsec', m_openvpn: 'OpenVPN', m_sstp: 'MS-SSTP',
  conn_info: 'Connection info',
  ci_server: 'Server: {s}', ci_user: 'User name: {u}', ci_pw: 'Password: this user\'s password (not shown here)',
  ci_l2tp: '[L2TP/IPsec] Check the pre-shared key with "Show key" on the VPN protocols page.',
  ci_l2tp_win: 'Windows: Settings → Network & internet → VPN → Add VPN. Type "L2TP/IPsec with pre-shared key", sign-in "User name and password".',
  ci_l2tp_ios: 'iPhone / iPad: Settings → General → VPN & Device Management → VPN → Add VPN Configuration. Type "L2TP"; enter account, password and secret (pre-shared key).',
  ci_l2tp_android: 'Android (11 or earlier): Settings → Network → VPN → Add, type "L2TP/IPSec PSK". Android 12 and later cannot use L2TP/IPsec; switch to IKEv2.',
  ci_sstp: '[MS-SSTP] Windows: VPN type "Secure Socket Tunneling Protocol (SSTP)". The device must trust the server certificate (Certificate page).',
  ci_openvpn: '[OpenVPN] Download "OpenVPN config files" and import it into an app such as OpenVPN Connect. Enter the user name and password when connecting.',
  un_title: 'Uninstall', copy: 'Copy', copied: 'Copied',
  un_hint: 'To remove VPN Frost SE, run this command over SSH or in the Terminal page. SoftEther VPN and its users stay. Settings and certificates are kept, so installing again with the command below restores them.',
  un_purge: 'To remove settings and certificates too:', un_reinstall: 'To install again (run over SSH after removing. If settings were removed too, set up again in the browser):',
  psk_short: 'The pre-shared key is shorter than 8 characters and easy to guess (e.g. SoftEther default "vpn"). Continue if you need it for existing clients.', bad_psk: 'Use up to 255 printable characters for the pre-shared key',
  s_ikev2: 'strongSwan (IKEv2)', 
  rg_title: 'IP addresses for connected VPN clients', d_addr: 'IP addresses for VPN clients', d_addr_ike: '',
  rg_net: 'Range (network)', rg_start: 'Start', rg_end: 'End', rg_lease: 'Lease time (hours)',
  rg_ike_hint: 'Empty start/end uses the whole range. strongSwan gives an address only while connected and takes it back on disconnect.',
  rg_range_hint: 'Empty start/end hands out from the 10th address to the last (the first address is used by this server).',
  rg_lease_hint: 'Lease time is how long the virtual DHCP lends an address. strongSwan (IKEv2) gives addresses only while connected, so it has no such setting.',
  bad_pool_range: 'Invalid strongSwan (IKEv2) range (inside the network, start ≤ end)',
  rg_hint: 'Address ranges given to VPN clients. Use ranges that do not overlap the LAN or other networks (overlapping values cannot be saved). Changing them disconnects clients once.',
  rg_used: 'Networks known to this server (cannot overlap): {n}', rg_pool: 'IKEv2 clients', rg_tap: 'SoftEther clients', 
  rg_suggest: 'Suggest free ranges', rg_save: 'Apply ranges', rg_confirm: 'Change the address ranges? Connected clients are disconnected once.', rg_suggested: 'Suggested ranges were filled in. Press "Apply ranges" if they look fine.',
  bad_range: 'Invalid range (e.g. 10.210.0.0/24; private /16–/29)', range_overlap_self: 'The IKEv2 and SoftEther ranges overlap',
  range_overlap_lan: 'Overlaps the LAN or another network', bad_dhcp_range: 'Invalid DHCP range (inside the SoftEther range, excluding the first address)',
  dhcp_use: 'Use', dhcp_nouse: 'Do not use',
  dhcp_when_off: 'Turn it off in these cases:',
  dhcp_off_etherip: 'EtherIP / L2TPv3 joins a remote site LAN to the virtual HUB (it would hand out addresses to remote devices and clash with the remote DHCP)',
  dhcp_off_bridge: 'The virtual HUB is also bridged to your LAN and uses the router DHCP (two DHCP servers)',
  dhcp_off_securenat: 'SoftEther SecureNAT is used (it has its own DHCP)',
  dhcp_off_warn: 'When off, L2TP/IPsec, OpenVPN and MS-SSTP clients need another DHCP server; otherwise they connect but cannot communicate.',
  dhcp_confirm_off: 'Stop the virtual DHCP? SoftEther clients will need another DHCP server.',
  dhcp_confirm_on: 'Start the virtual DHCP? It clashes if the virtual HUB has another DHCP server.',
  secert_title: 'SoftEther VPN certificate', secert_on: 'Use the same certificate for SoftEther VPN (MS-SSTP, OpenVPN, SoftEther clients)',
  secert_hint: 'MS-SSTP (Windows) only connects with a trusted certificate that matches the name. When on, the certificate from this page is also installed in SoftEther VPN (and again on renewal). Off by default when added to an existing SoftEther, to keep its current certificate.',
  s_dhcp: 'Virtual DHCP (addresses for SoftEther clients)', s_softether: 'SoftEther VPN', 
  d_service: 'Service', d_connected: 'Connected', 
  d_stopped_by_mode: 'Stopped', d_off_ipsec: 'Not used (SoftEther L2TP/IPsec etc. selected)',
  d_methods: 'Protocols', d_methods_none: 'None (SoftEther clients only)', d_methods_sub: 'Change on the VPN protocols page',
  d_dhcp_off: 'Not used', d_dhcp_idle: 'Used only by SoftEther clients',
  d_name: 'Server address', d_net: 'LAN address', d_guard: 'Settings guard', d_guard_ok: 'Protecting', d_guard_ng: 'Cannot check',
  d_server: 'This server (common)', d_server_sub: 'Name, network, guard, version',
  f_client: 'Client', f_server: 'Relayed by this server', f_lan: 'LAN / Internet', f_hub: 'Virtual HUB "{h}"', f_dhcp: 'Virtual DHCP ({n})', f_existing: 'As configured in SoftEther',
  term_warn: 'Advanced feature. Commands run as a user of this server. Be careful with sudo: a mistake with administrator rights can break the server.',
  term_user: 'User for the terminal (empty = the first user created)', bad_term_user: 'No such user on this server (choose a normal user)',
  term_no_user: 'No user for the terminal was found (set one in Settings)',
  term_enable_hint: 'You log in with a user of this server (such as the one made with Raspberry Pi Imager). Turn it on only while needed. Usable only from the LAN or over the VPN.',
  pw_title: 'Change the web console password',
  pw_hint: 'This password is the same as the SoftEther VPN admin password. Changing it here also changes the password used by Server Manager.',
  pw_current: 'Current password', pw_new: 'New password (8+ characters)', pw_new2: 'New password (again)', pw_save: 'Change password', pw_done: 'Password changed',
  ip_addr: 'IP address', prefix: 'Prefix length', dns_opt: 'DNS',
  static_hint: 'Prefix length is 24 for 255.255.255.0. DNS is comma separated; empty means the gateway.',
  ports_title: 'Ports to forward on the router', ports_to: 'Forward these ports on your router to this server ({ip}). The list follows the protocols in use.',
  ports_link: 'The ports to forward on your router are listed on the VPN protocols page.', ports_go: 'Show',
  p_ikev2: 'IKEv2', p_ipsec: 'L2TP/IPsec・L2TPv3/IPsec・EtherIP/IPsec', p_openvpn: 'OpenVPN', p_sstp: 'MS-SSTP',
  p_softether: 'SoftEther clients and site-to-site (only if used)', p_le: 'Let\'s Encrypt validation (port 80 method)', p_web: 'Web console (when open from anywhere)',
  pn_web: 'Do not forward the web console port (9443) normally; it is meant to be opened from the LAN or over the VPN.',
  pn_softether: 'SoftEther listener ports are also the Server Manager admin entrance. If you do not use SoftEther clients, SSTP or site-to-site, do not forward them.',
  pn_router_vpn: 'If the router\'s own VPN (IPsec / L2TP) is on, the router takes UDP 500 / 4500. Turn it off.',
  pn_hairpin: 'Testing from your home Wi-Fi with the outside name may not work on some routers. Test over mobile data.'
});

// ---------- 言語 ----------
function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
Object.assign(T.ja, {
  tap_close: '押すと閉じます',
  cj_run_le: 'Let\'s Encrypt の証明書を取得しています。この画面を閉じても、取得は続きます。',
  cj_run_own: '自前CA の証明書を用意しています。',
  cj_ok_switch: '証明書を「{m}」に切り替えました。',
  cj_ok_renew: '「{m}」の証明書を作り直しました。',
  cj_ng_switch: '証明書を「{m}」に切り替えられませんでした。いまの証明書のまま動いています。',
  cj_ng_renew: '「{m}」の証明書を作り直せませんでした。いまの証明書のまま動いています。',
  cj_reason: '理由: ', cj_interrupted: '途中で止まりました(電源が切れたなど)。もう一度お試しください。',
  cert_running: 'いま証明書を用意しています。終わるまでお待ちください。',
  su_pw_current: 'いまの SoftEther VPN の管理パスワード',
  su_pw_hint_keep: 'この SoftEther VPN には、すでに管理パスワードが決まっています(前に入れたときのものなど)。そのパスワードを入れてください。Web 管理画面のパスワードも同じになります。あとで「設定」で変えられます。',
  su_need_pw: 'パスワードを入れてください',
  elapsed: '(経過 {t})', elapsed_le: '(経過 {t}。ふつう 2〜5 分)',
  cj_reload: 'Web 画面の証明書も入れ替わるので、まもなく自動で読み込み直します。証明書の警告が出たら、そのまま進んでください。',
  reload_in: '{n} 秒後に自動で読み込み直します(証明書の警告が出たら、そのまま進んでください)。',
  lost_conn: 'サーバーから返事がありません。Web 画面の証明書が入れ替わったか、Web 画面が入れ直されているところです。「再読み込み」を押してください(証明書の警告が出たら、そのまま進んでください)。',
  reload_btn: '再読み込み',
  lic_title: 'ライセンス', lic_hint: 'VPN Frost SE と、いっしょに使っているソフトウェアのライセンスです。版は、このサーバーで使っているものです。',
  lic_sw: 'ソフトウェア', lic_use: '使いみち', lic_license: 'ライセンス',
  lic_u_vfse: 'このキット本体(Web 管理画面・設定・見張り)', lic_u_se: 'VPN サーバー(L2TP/IPsec・OpenVPN・MS-SSTP など、ユーザー)',
  lic_u_sw: 'IKEv2 の VPN', lic_u_dnsmasq: '仮想 DHCP(SoftEther の方式の端末にアドレスを配る)', lic_u_nft: '通信の中継(ファイアウォール)',
  lic_u_certbot: 'Let\'s Encrypt の証明書の取得と更新', lic_u_py: 'このキット本体を動かす', lic_u_xterm: 'Web 管理画面のターミナル',
  lic_gpl2p: 'GNU GPL v2 以降', lic_os: 'OS のパッケージ', lic_built: 'ソースからビルド', lic_text: '全文',
  lic_note: 'VPN Frost SE は、SoftEther VPN・strongSwan などをコマンドと API で操作するだけで、これらに組み込まれたり、これらを組み込んだりはしていません。SoftEther VPN・strongSwan・dnsmasq は本家または OS から取得したものを、変えずに使っています。ソースは各リンク先から入手できます。',
  lic_tm: 'SoftEther は SoftEther Corporation、Raspberry Pi は Raspberry Pi Ltd、Windows は Microsoft Corporation、iPhone・iPad・Mac は Apple Inc.、Android は Google LLC の商標または登録商標です。',
  theme_standard: '色: 標準', theme_light: '色: ライト', theme_dark: '色: ダーク',
  theme_hint: '押すたびに、画面の色が 標準 → ライト → ダーク と変わります(このブラウザに覚えます)',
  bulk_add: 'まとめて登録', sel_all: 'すべて選ぶ', del_sel: '選んだ {n} 人を削除',
  confirm_del_sel: '選んだ {n} 人を削除します。元に戻せません。よろしいですか?\n{u}', deleted_n: '{n} 人を削除しました。', del_failed: '削除できなかったユーザー: {u}',
  expires_opt: '有効期限(空欄なら無期限)', exp_until: '{d} まで',
  bulk_hint: 'CSV ファイルを選ぶか、Excel やメモ帳の表を下の欄に貼り付けて「取り込む」を押します。列の並びは「ユーザー名・パスワード・表示名・メモ・有効期限」です(1 行目の見出しはあってもなくてもかまいません)。',
  bulk_r_name: 'ユーザー名: 半角の英数字と . _ @ - だけ(63 文字まで)。大文字と小文字は同じユーザーとみなします',
  bulk_r_pw: 'パスワード: 8 文字以上。空欄の行は登録しません',
  bulk_r_text: '表示名・メモ: 空欄でもかまいません。スペース(全角・半角)も使えます(前後のスペースは取り除きます)。カンマや改行を入れるときは、その欄をダブルクォーテーションで囲みます',
  bulk_r_exp: '有効期限: 期限を付けるときだけ yyyymmdd で書きます(例: 20271231 → 2027 年 12 月 31 日の終わりまで)。2027-12-31 や 2027/12/31 でも読みます。空欄は無期限',
  bulk_r_excel: 'Excel: 数字だけのパスワードは、先頭の 0 が消えることがあります(その列を「文字列」にしてから入れてください)。UTF-8 と Shift_JIS のどちらで保存した CSV も読めます',
  bulk_template: 'ひな形(CSV)をダウンロード', bulk_file: 'CSV ファイル', bulk_paste: 'または、表を貼り付け', bulk_run: '取り込む',
  bulk_empty: 'CSV ファイルを選ぶか、表を貼り付けてください', bulk_big: 'ファイルが大きすぎます(2MB まで)',
  bulk_done: '取り込みが終わりました。登録: {n} 人 / スキップ: {s} 行',
  bulk_ask: 'スキップした行を CSV に出力しますか? 出力しない場合、この一覧は保存されずに消えます。',
  bulk_csv: 'CSV に出力する', bulk_discard: '出力しない', bulk_discarded: 'スキップした行の一覧を消しました',
  col_name: 'ユーザー名', col_pw: 'パスワード', col_real: '表示名', col_note: 'メモ', col_exp: '有効期限', col_line: '行', col_reason: 'スキップの理由',
  tpl_c1: '# VPN Frost SE ユーザーのまとめて登録のひな形(「#」で始まる行は説明です。取り込むときは読み飛ばします。消してもかまいません)',
  tpl_ex1_real: '田中 太郎', tpl_ex1_note: '営業部', tpl_ex2_real: '鈴木 花子', tpl_ex2_note: '期間限定の利用',
  bad_expires: '有効期限の書き方が正しくありません(例: 20271231)', expired: '有効期限が過ぎています',
  use_short: '使う', no_addr: 'アドレスなし', nic_count: '{n} 個', nic_none: '使える有線 LAN・Wi-Fi のアダプターが見つかりません。',
  sec_ip: 'IP アドレス(DHCP / 固定 IP)', sec_info: '詳しい情報',
  mfs_net_title: 'Multi Frost Server の設定を優先しています。',
  mfs_net_body: 'この機械には Multi Frost Server が入っているので、{d} のネットワークと Wi-Fi の見張りは Multi Frost Server が受け持ちます。ここでは見るだけで、変えられません。変えるときは Multi Frost Server の管理画面で変えてください。',
  mfs_open: 'Multi Frost Server の管理画面を開く', mfs_locked: 'Multi Frost Server の設定を優先しています(ここでは変えられません)',
  mfs_managed: 'このアダプターは Multi Frost Server の設定を優先しています。Multi Frost Server の管理画面で変えてください。',
  wifi_by_mfs: '見張りは Multi Frost Server に任せています', wifi_auto_failed: '自動の部品の設定は効かなかったので外しました',
  term_copy: 'コピー', term_paste: '貼り付け', term_selall: 'すべて選択',
  term_nosel: 'コピーする文字を、マウスでなぞって選んでください', term_copy_ng: 'コピーできませんでした(ブラウザが許していません)',
  term_paste_multi: '{n} 行の文字を貼り付けます。貼り付けると、各行がコマンドとして実行されることがあります。貼り付けますか?',
  term_paste_here: 'ブラウザがクリップボードを読ませてくれないため、下の欄に {k} で貼り付けてから「貼り付け」を押してください。',
  term_keys: 'コピー: 文字をなぞって選び、{c}(または右クリック →「コピー」)。貼り付け: {v}(または右クリック →「貼り付け」)。何も選んでいないときの Ctrl+C は、ふつうどおりコマンドの中断です。',
});
Object.assign(T.en, {
  tap_close: 'Tap to close',
  cj_run_le: 'Getting a Let\'s Encrypt certificate. It continues even if you close this page.',
  cj_run_own: 'Preparing the own-CA certificate.',
  cj_ok_switch: 'Switched the certificate to "{m}".',
  cj_ok_renew: 'Reissued the "{m}" certificate.',
  cj_ng_switch: 'Could not switch the certificate to "{m}". The current certificate is still in use.',
  cj_ng_renew: 'Could not reissue the "{m}" certificate. The current certificate is still in use.',
  cj_reason: 'Reason: ', cj_interrupted: 'It stopped midway (e.g. power loss). Please try again.',
  cert_running: 'A certificate is being prepared. Please wait until it finishes.',
  su_pw_current: 'Current SoftEther VPN admin password',
  su_pw_hint_keep: 'This SoftEther VPN already has an admin password (e.g. from a previous install). Enter it; it also becomes the web console password. You can change it later in Settings.',
  su_need_pw: 'Enter the password',
  elapsed: '(elapsed {t})', elapsed_le: '(elapsed {t}; usually 2–5 minutes)',
  cj_reload: 'The web console certificate changes too, so the page reloads automatically shortly. If the browser warns about the certificate, continue.',
  reload_in: 'Reloading in {n} s (if the browser warns about the certificate, continue).',
  lost_conn: 'No answer from the server. The web console certificate changed or the web console is restarting. Press "Reload" (if the browser warns about the certificate, continue).',
  reload_btn: 'Reload',
  lic_title: 'Licenses', lic_hint: 'Licenses of VPN Frost SE and the software it works with. Versions are those used on this server.',
  lic_sw: 'Software', lic_use: 'Used for', lic_license: 'License',
  lic_u_vfse: 'This kit (web console, setup, guard)', lic_u_se: 'VPN server (L2TP/IPsec, OpenVPN, MS-SSTP, users)',
  lic_u_sw: 'IKEv2 VPN', lic_u_dnsmasq: 'Virtual DHCP (addresses for SoftEther clients)', lic_u_nft: 'Forwarding (firewall)',
  lic_u_certbot: 'Getting and renewing Let\'s Encrypt certificates', lic_u_py: 'Runs this kit', lic_u_xterm: 'Terminal in the web console',
  lic_gpl2p: 'GNU GPL v2 or later', lic_os: 'OS package', lic_built: 'Built from source', lic_text: 'Full text',
  lic_note: 'VPN Frost SE only controls SoftEther VPN, strongSwan and others through commands and APIs; it is not linked into them and does not include them. SoftEther VPN, strongSwan and dnsmasq are obtained unmodified from upstream or the OS. Sources are available from the links.',
  lic_tm: 'SoftEther is a trademark of SoftEther Corporation; Raspberry Pi of Raspberry Pi Ltd; Windows of Microsoft Corporation; iPhone, iPad and Mac of Apple Inc.; Android of Google LLC.',
  theme_standard: 'Theme: Standard', theme_light: 'Theme: Light', theme_dark: 'Theme: Dark',
  theme_hint: 'Each press switches Standard → Light → Dark (remembered in this browser)',
  bulk_add: 'Bulk add', sel_all: 'Select all', del_sel: 'Delete {n} selected',
  confirm_del_sel: 'Delete {n} selected users? This cannot be undone.\n{u}', deleted_n: 'Deleted {n} users.', del_failed: 'Could not delete: {u}',
  expires_opt: 'Expires (empty = never)', exp_until: 'until {d}',
  bulk_hint: 'Choose a CSV file, or paste a table from Excel or a text editor below, then press "Import". Columns: user name, password, display name, note, expires (a header row is optional).',
  bulk_r_name: 'User name: ASCII letters, digits and . _ @ - only (up to 63). Upper and lower case are the same user',
  bulk_r_pw: 'Password: 8 characters or more. Rows with no password are skipped',
  bulk_r_text: 'Display name / note: may be empty and may contain spaces (leading and trailing spaces are removed). Quote the cell to include commas or line breaks',
  bulk_r_exp: 'Expires: only when needed, as yyyymmdd (e.g. 20271231 = until the end of Dec 31, 2027). 2027-12-31 and 2027/12/31 also work. Empty = never',
  bulk_r_excel: 'Excel: leading zeros of all-digit passwords may be lost (format the column as Text). CSV saved as UTF-8 or Shift_JIS both work',
  bulk_template: 'Download template (CSV)', bulk_file: 'CSV file', bulk_paste: 'Or paste a table', bulk_run: 'Import',
  bulk_empty: 'Choose a CSV file or paste a table', bulk_big: 'The file is too large (2 MB max)',
  bulk_done: 'Import finished. Added: {n} / Skipped: {s} rows',
  bulk_ask: 'Export the skipped rows as CSV? If not, this list is discarded and not kept.',
  bulk_csv: 'Export CSV', bulk_discard: 'No', bulk_discarded: 'Discarded the list of skipped rows',
  col_name: 'name', col_pw: 'password', col_real: 'realname', col_note: 'note', col_exp: 'expires', col_line: 'line', col_reason: 'reason',
  tpl_c1: '# VPN Frost SE bulk user template (lines starting with # are notes and are skipped on import; you may delete them)',
  tpl_ex1_real: 'Taro Tanaka', tpl_ex1_note: 'Sales', tpl_ex2_real: 'Hanako Suzuki', tpl_ex2_note: 'Temporary access',
  bad_expires: 'Invalid expiry date (e.g. 20271231)', expired: 'The expiry date has passed',
  use_short: 'Use', no_addr: 'No address', nic_count: '{n}', nic_none: 'No wired LAN or Wi-Fi adapter found.',
  sec_ip: 'IP address (DHCP / static)', sec_info: 'Details',
  mfs_net_title: 'Multi Frost Server settings take priority.',
  mfs_net_body: 'Multi Frost Server is installed on this machine, so it manages the network and Wi-Fi watch for {d}. You can view them here but not change them. Use the Multi Frost Server console to change them.',
  mfs_open: 'Open the Multi Frost Server console', mfs_locked: 'Managed by Multi Frost Server (read-only here)',
  mfs_managed: 'This adapter is managed by Multi Frost Server. Change it in the Multi Frost Server console.',
  wifi_by_mfs: 'Watched by Multi Frost Server', wifi_auto_failed: 'The automatic driver option did not help and was removed',
  term_copy: 'Copy', term_paste: 'Paste', term_selall: 'Select all',
  term_nosel: 'Select text with the mouse first', term_copy_ng: 'Could not copy (blocked by the browser)',
  term_paste_multi: 'Paste {n} lines? Each line may run as a command.',
  term_paste_here: 'The browser does not allow reading the clipboard. Paste into the box below with {k}, then press "Paste".',
  term_keys: 'Copy: select text, then {c} (or right-click → Copy). Paste: {v} (or right-click → Paste). Ctrl+C with nothing selected interrupts as usual.',
});

let LANG = store('vfse-lang') || ((navigator.languages || [navigator.language || 'en']).some(l => /^ja/i.test(l)) ? 'ja' : 'en');
function t(k, vars) {
  let s = (T[LANG] && T[LANG][k]) || T.ja[k] || k;
  if (vars) for (const [a, b] of Object.entries(vars)) s = s.split('{' + a + '}').join(b);
  return s;
}
function applyLang() {
  document.documentElement.lang = LANG;
  document.querySelectorAll('[data-t]').forEach(el => { el.textContent = t(el.dataset.t); });
  document.querySelectorAll('.lang-btn').forEach(b => { b.textContent = t('lang'); });
  drawThemeBtn();
}

// ---------- 画面の色(標準 / ライト / ダーク)。このブラウザに覚える ----------
const THEMES = ['standard', 'light', 'dark'];
const THEME_COLOR = { standard: '#07111e', light: '#eef3f8', dark: '#0b0c0e' };
function curTheme() { const v = document.documentElement.getAttribute('data-theme'); return THEMES.includes(v) ? v : 'standard'; }
function setTheme(v) {
  if (v === 'standard') document.documentElement.removeAttribute('data-theme');
  else document.documentElement.setAttribute('data-theme', v);
  store('vfse-theme', v);
  drawThemeBtn();
}
function drawThemeBtn() {
  const v = curTheme();
  const m = document.querySelector('meta[name="theme-color"]'); if (m) m.setAttribute('content', THEME_COLOR[v]);
  document.querySelectorAll('.theme-btn').forEach(b => { b.textContent = t('theme_' + v); b.title = t('theme_hint'); });
}

// ---------- 共通 ----------
const $ = s => document.querySelector(s);
function el(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === 'class') e.className = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat()) if (c !== null && c !== undefined) e.append(c.nodeType ? c : document.createTextNode(String(c)));
  return e;
}
// シーソー式の切り替えスイッチ(どちらか一方)。onChange(value)
function seesaw(left, right, value, onChange) {
  const bL = el('button', { type: 'button', class: 'ss-l', role: 'radio' }, left[1]);
  const bR = el('button', { type: 'button', class: 'ss-r', role: 'radio' }, right[1]);
  const knob = el('button', { type: 'button', class: 'ss-track' }, el('span', { class: 'ss-knob' }));
  const box = el('div', { class: 'seesaw', role: 'radiogroup' }, bL, knob, bR);
  let v = value;
  const draw = () => {
    box.classList.toggle('right', v === right[0]);
    bL.classList.toggle('on', v === left[0]); bR.classList.toggle('on', v === right[0]);
    bL.setAttribute('aria-checked', v === left[0]); bR.setAttribute('aria-checked', v === right[0]);
  };
  const set = (nv, quiet) => { v = nv; draw(); if (!quiet && onChange) onChange(v); };
  bL.onclick = () => set(left[0]); bR.onclick = () => set(right[0]);
  knob.onclick = () => set(v === left[0] ? right[0] : left[0]);
  draw();
  return { el: box, get: () => v, set };
}
let toastTimer;
function toast(msg, err) {
  const b = $('#toast');
  b.textContent = msg; b.className = 'toast' + (err ? ' err' : '');
  clearTimeout(toastTimer);
  // 失敗の知らせは、読み終えて押すまで消さない
  if (err) { b.append(el('span', { class: 'toast-x' }, ' ×')); b.title = t('tap_close'); }
  else toastTimer = setTimeout(() => b.classList.add('hidden'), 3500);
}
$('#toast').addEventListener('click', () => $('#toast').classList.add('hidden'));
function errText(j) {
  if (!j) return t('failed');
  const k = String(j.error || '');
  if (T.ja[k]) return t(k) + (j.detail ? ' (' + j.detail + ')' : '');
  return t('failed') + ': ' + k + (j.detail ? ' (' + j.detail + ')' : '');
}
async function api(path, body) {
  const opt = { credentials: 'same-origin', headers: {} };
  if (body !== undefined) {
    opt.method = 'POST'; opt.headers['Content-Type'] = 'application/json'; opt.headers['X-VFSE'] = '1';
    opt.body = JSON.stringify(body);
  }
  const r = await fetch('api/' + path, opt);
  let j = null;
  try { j = await r.json(); } catch (e) { /* 空 */ }
  if (r.status === 401 && path !== 'login') { showLogin(t('login_again')); throw new Error('login'); }
  if (!r.ok) { const e = new Error(errText(j)); e.data = j; throw e; }
  return j;
}
function ago(iso) {
  if (!iso) return '-';
  const s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (s < 60) return t('ago_s', { n: Math.round(s) });
  if (s < 3600) return t('ago_m', { n: Math.round(s / 60) });
  if (s < 86400) return t('ago_h', { n: Math.round(s / 3600) });
  return t('ago_d', { n: Math.round(s / 86400) });
}
function fmtElapsed(ms) { const s = Math.floor(ms / 1000); return LANG === 'ja' ? (s >= 60 ? Math.floor(s / 60) + '分' : '') + (s % 60) + '秒' : (s >= 60 ? Math.floor(s / 60) + 'm ' : '') + (s % 60) + 's'; }
function SP() { return LANG === 'ja' ? '' : ' '; }
function fmtDate(iso) { return iso ? new Date(iso).toLocaleString(LANG === 'ja' ? 'ja-JP' : 'en-US') : '-'; }

// ---------- ダイアログ ----------
function dialog(title, fields, okText) {
  return new Promise(resolve => {
    $('#dlg-title').textContent = title;
    const body = $('#dlg-body'); body.textContent = '';
    const inputs = {};
    for (const f of fields) {
      if (f.text) { body.append(el('p', { class: 'hint' }, f.text)); continue; }
      const inp = f.type === 'textarea' ? el('textarea', { rows: 6 }) :
        el('input', { type: f.type || 'text', autocomplete: f.ac || 'off', value: f.value || '' });
      if (f.type === 'textarea' && f.value) inp.value = f.value;
      inputs[f.name] = inp;
      body.append(el('label', {}, el('span', {}, f.label), inp));
    }
    $('#dlg-err').textContent = '';
    $('#dlg-ok').textContent = okText || t('ok');
    $('#dlg').classList.remove('hidden');
    const first = Object.values(inputs)[0]; if (first) setTimeout(() => first.focus(), 50);
    const done = v => { $('#dlg').classList.add('hidden'); $('#dlg-form').onsubmit = null; $('#dlg-cancel').onclick = null; resolve(v); };
    $('#dlg-cancel').onclick = () => done(null);
    $('#dlg-form').onsubmit = ev => {
      ev.preventDefault();
      const out = {}; for (const [k, v] of Object.entries(inputs)) out[k] = v.value;
      done(out);
    };
  });
}
async function confirmBox(text) { return (await dialog(t('ok'), [{ text }])) !== null; }

// ---------- ログイン ----------
function showLogin(msg) {
  $('#app').classList.add('hidden'); $('#login').classList.remove('hidden');
  $('#login-err').textContent = msg || '';
  setTimeout(() => $('#login-pw').focus(), 50);
}
$('#login-form').addEventListener('submit', async ev => {
  ev.preventDefault();
  $('#login-err').textContent = '';
  try {
    await api('login', { password: $('#login-pw').value });
    $('#login-pw').value = '';
    AUTHED = true; drawPending();
    start();
  } catch (e) { $('#login-err').textContent = e.message; }
});
$('#logout').addEventListener('click', async () => { try { await api('logout', {}); } catch (e) { /* */ } AUTHED = false; drawPending(); showLogin(); });
document.querySelectorAll('.theme-btn').forEach(b => b.addEventListener('click', () => {
  setTheme(THEMES[(THEMES.indexOf(curTheme()) + 1) % THEMES.length]);
}));
document.querySelectorAll('.lang-btn').forEach(b => b.addEventListener('click', () => {
  LANG = LANG === 'ja' ? 'en' : 'ja'; store('vfse-lang', LANG); applyLang(); if (STATE) renderAll(); if (TAB === 'settings') renderLicenses();
}));

// ---------- タブ ----------
let TAB = 'status';
document.querySelectorAll('#tabs button').forEach(b => b.addEventListener('click', () => showTab(b.dataset.tab)));
function showTab(name) {
  TAB = name;
  document.querySelectorAll('#tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === name));
  document.querySelectorAll('.tab').forEach(s => s.classList.toggle('hidden', s.id !== 'tab-' + name));
  if (name === 'users') loadUsers();
  if (name === 'sessions') loadSessions();
  if (name === 'net') loadNet();
  if (name === 'vpn') { VPN_SEL = null; if (STATE) renderVpn(); loadState().then(renderVpn); }
  if (name === 'term') {
    document.querySelector('[data-t="term_hint"]').textContent = t('term_hint', { u: (STATE && STATE.term_user) || '' });
    $('#term-keys').textContent = t('term_keys', { c: IS_MAC ? '⌘C' : 'Ctrl+Shift+C / Ctrl+C', v: IS_MAC ? '⌘V' : 'Ctrl+V / Ctrl+Shift+V' });
    if (!WS) termConnect(); else if (XFIT) setTimeout(() => { try { XFIT.fit(); } catch (e) { /* */ } }, 50);
  }
  if (name === 'settings') renderLicenses();
  if (name === 'status' || name === 'cert' || name === 'settings') loadState();
}

// ---------- 状態 ----------
let STATE = null;
async function loadState() {
  try { STATE = await api('state'); renderAll(); } catch (e) { if (e.message !== 'login') toast(e.message, true); }
}
function renderAll() { renderStatus(); renderCert(); renderSettings(); if (TAB === 'vpn') renderVpn(); drawNotice(STATE.vpn); drawCertJob(STATE.cert_job); }

function tile(k, v, s, dot, extra) {
  return el('div', { class: 'tile glass' }, el('div', { class: 'k' }, k),
    el('div', { class: 'v' }, dot ? el('span', { class: 'dot ' + dot }) : null, v), s ? el('div', { class: 's' }, s) : null, extra || null);
}
function svcTile(label, unit) {
  const on = STATE.services[unit];
  return tile(label, on ? t('running') : t('stopped'), unit, on ? 'ok' : 'ng',
    el('div', { class: 'row left' }, el('button', { class: 'ghost small', onclick: async () => {
      try { await api('service/' + encodeURIComponent(unit), {}); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); }
    } }, t('restart'))));
}
function renderStatus() {
  const s = STATE; if (!s) return;
  const up = $('#update-note');
  if (s.latest && cmpVer(s.latest, s.version) > 0) {
    up.textContent = '';
    up.append(el('p', {}, t('update_avail', { v: s.latest })),
      el('button', { class: 'primary small', onclick: () => runUpdate(s.latest) }, t('upd_run')));
    up.classList.remove('hidden');
  } else up.classList.add('hidden');

  const g = $('#status-cards'); g.textContent = '';
  const units = Object.keys(s.services);
  const v = s.vpn || {};
  const swUnit = units.find(u => /strongswan/.test(u));
  const seUnit = units.find(u => u !== swUnit && !/^vfse-/.test(u));
  const flow = (...xs) => el('div', { class: 'flow' }, ...xs.flatMap((x, i) => i ? [el('span', { class: 'arrow' }, '→'), el('span', { class: 'node' }, x)] : [el('span', { class: 'node' }, x)]));
  const pillar = (title, sub, off, offText, tiles) => el('section', { class: 'pillar panel glass' + (off ? ' off' : '') },
    el('div', { class: 'pillar-h' }, el('h3', {}, title), off ? el('span', { class: 'pill' }, offText) : null), sub,
    el('div', { class: 'grid tight' }, ...tiles));
  const pair = el('div', { class: 'pillars2' });   // strongSwan と SoftEther VPN を横に並べる(段の高さをそろえる)

  // ① IKEv2(strongSwan)
  const ikeOff = v.mode === 'ipsec';
  const c = s.cert, warn = c.days_left !== null && c.days_left < 30;
  const sy = s.sync || {};
  const ikeTiles = [
    swUnit ? svcTile(t('d_service'), swUnit) : tile(t('d_service'), ikeOff ? t('d_stopped_by_mode') : t('stopped'), 'strongswan', ikeOff ? '' : 'ng'),
    tile(t('d_connected'), String((s.ikev2 || []).length) + ' ' + t('devices'), '', (s.ikev2 || []).length ? 'ok' : ''),
    tile(t('d_addr'), (s.pool_range || [])[0] ? s.pool_range.join(' 〜 ') : s.pool, (s.pool_range || [])[0] ? s.pool : '', ''),
    tile(t('sync'), t('sync_users', { n: sy.users === undefined ? '-' : sy.users }), ago(sy.time), sy.time ? 'ok' : 'wn',
      el('div', { class: 'row left' }, el('button', { class: 'ghost small', onclick: async () => {
        try { await api('sync', {}); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); }
      } }, t('sync_now')))),
    tile(t('cert'), c.mode === 'ownca' ? t('ownca') : "Let's Encrypt",
      c.days_left === null ? '-' : t('days_left', { d: c.days_left }) + ' (' + fmtDate(c.not_after) + ')', warn ? 'ng' : 'ok')];
  pair.append(pillar(t('s_ikev2'), flow(t('f_client'), 'IKEv2', t('f_server'), t('f_lan')), ikeOff, t('d_off_ipsec'), ikeTiles));

  // ② SoftEther VPN(仮想 DHCP はこの配下)
  const methods = [];
  if (v.mode === 'ipsec') { if (v.l2tp) methods.push('L2TP/IPsec'); if (v.etherip) methods.push('L2TPv3/IPsec・EtherIP/IPsec'); }
  if (v.openvpn) methods.push('OpenVPN'); if (v.sstp) methods.push('MS-SSTP');
  const seTiles = [
    seUnit ? svcTile(t('d_service'), seUnit) : tile(t('d_service'), s.softether.ok ? t('running') : t('stopped'), 'build ' + (s.softether.build || '-'), s.softether.ok ? 'ok' : 'ng'),
    tile(t('d_methods'), methods.length ? methods.join(' / ') : t('d_methods_none'), t('d_methods_sub'), methods.length ? 'ok' : ''),
    tile(t('d_connected'), String(s.softether.sessions || 0) + ' ' + t('devices'), t('hub') + ': ' + s.hub, s.softether.sessions ? 'ok' : '')];
  const d = s.dhcp || {};
  if (d.available) {
    const idle = !methods.length;     // SoftEther の方式を何も使っていない(SoftEther のクライアントだけ)
    const st = !d.enabled ? t('d_dhcp_off') : (s.services['vfse-dnsmasq'] ? t('running') : t('stopped'));
    const tl = tile(t('s_dhcp'), st, (d.range || []).join(' 〜 ') + (idle && d.enabled ? ' / ' + t('d_dhcp_idle') : ''),
      !d.enabled ? '' : (s.services['vfse-dnsmasq'] ? 'ok' : 'ng'),
      d.enabled ? el('div', { class: 'row left' }, el('button', { class: 'ghost small', onclick: async () => {
        try { await api('service/vfse-dnsmasq', {}); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); }
      } }, t('restart'))) : null);
    if (idle || !d.enabled) tl.classList.add('dim');
    seTiles.push(tl);
  }
  const seFlow = d.available ? flow(t('f_client'), t('f_hub', { h: s.hub }), t('f_dhcp', { n: d.subnet }), t('f_server'), t('f_lan'))
    : flow(t('f_client'), t('f_hub', { h: s.hub }), t('f_existing'));
  pair.append(pillar(t('s_softether'), seFlow, false, '', seTiles));

  // ③ このサーバー(共通)
  const comTiles = [];
  const m = s.dyndns || {};
  const names = [s.fqdn].concat(s.alt_names || []).join(', ');
  if (!m.service || m.service === 'none') comTiles.push(tile(t('d_name'), s.fqdn, t('dd_title') + ': ' + t('dd_off'), ''));
  else {
    const ok = m.status && m.status.ok && m.status.service === m.service;
    comTiles.push(tile(t('d_name'), s.fqdn, (names !== s.fqdn ? names + ' / ' : '') + DD_LABEL[m.service] + ': ' + (ok ? t('dd_ok') : t('dd_ng')) +
      (m.status ? ' (' + t('mydns_last', { t: ago(m.status.time), ip: m.status.ip || '-' }) + ')' : ''), ok ? 'ok' : 'ng'));
  }
  comTiles.push(tile(t('d_net'), s.lan_ip || '-', s.uplink ? (/^wl/.test(s.uplink) ? 'Wi-Fi' : t('dev_ethernet')) + ' (' + s.uplink + ')' : '', s.lan_ip ? 'ok' : 'ng'));
  if (s.wifi && s.wifi.wlan) {
    const w = s.wifi;
    const sub = [w.ssid, t('wifi_rej', { n: w.rejects_boot }), w.fix ? t('wifi_fix') : '', w.watch === 'wiresx' ? t('wifi_by_wx') : '', w.watch === 'mfs' ? t('wifi_by_mfs') : '', w.auto_failed ? t('wifi_auto_failed') : ''].filter(Boolean).join(' / ');
    const unused = !w.connected && s.uplink && !/^wl/.test(s.uplink);   // 有線 LAN でつながっていて、Wi-Fi は使っていない
    if (unused) comTiles.push(tile(t('wifi'), t('wifi_unused'), w.fix ? t('wifi_fix') : '', ''));
    else comTiles.push(tile(t('wifi'), w.connected ? t('wifi_ok') : t('wifi_ng'), sub, w.connected ? (w.rejects_boot >= 3 && !w.fix ? 'wn' : 'ok') : 'ng'));
  }
  if (units.includes('vfse-wifi-watch')) comTiles.push(svcTile(t('s_wifiwatch'), 'vfse-wifi-watch'));
  const gd = v.error ? t('d_guard_ng') : t('d_guard_ok');
  comTiles.push(tile(t('d_guard'), gd, s.watchdog ? ago(s.watchdog.time) : '', v.error ? 'ng' : 'ok'));
  comTiles.push(tile(t('version'), 'v' + s.version, s.latest && cmpVer(s.latest, s.version) > 0 ? t('update_avail', { v: s.latest }) : t('upd_is_latest'), ''));
  // このサーバー(共通)を一番上に、その下に 2 本の柱を並べる
  g.append(pillar(t('d_server'), flow(t('d_server_sub')), false, '', comTiles), pair);

}
function cmpVer(a, b) {
  const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number);
  for (let i = 0; i < 3; i++) { if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0); }
  return 0;
}

// ---------- ユーザー ----------
const OSES = ['ios', 'mac', 'windows', 'android', 'linux'];
function userMethods() {
  // いまオンの方式(ユーザーの画面に印を出す順)
  const v = (STATE && STATE.vpn) || {};
  const out = [];
  if (v.mode === 'ikev2') out.push('ikev2');
  if (v.mode === 'ipsec' && v.l2tp) out.push('l2tp');
  if (v.openvpn) out.push('openvpn');
  if (v.sstp) out.push('sstp');
  return out;
}
async function loadUsers() {
  let d;
  try { d = await api('users'); if (!STATE) await loadState(); } catch (e) { if (e.message !== 'login') toast(e.message, true); return; }
  $('#hub-name').textContent = d.hub;
  const v = (STATE && STATE.vpn) || {};
  const ms = userMethods();
  const se = ms.filter(m => m !== 'ikev2');
  // 画面の説明は、選んでいる方式に合わせる
  $('[data-t="users_hint"]').textContent = v.mode === 'ipsec' ? t('users_hint_ipsec') : t('users_hint_ikev2');
  const box = $('#users'); box.textContent = '';
  USER_NAMES = d.users.map(u => u.name);
  for (const n of [...USER_SEL]) if (!USER_NAMES.includes(n)) USER_SEL.delete(n);
  $('#user-selbar').classList.toggle('hidden', !d.users.length);
  drawSel();
  if (!d.users.length) box.append(el('p', { class: 'sub' }, t('no_users')));
  for (const u of d.users) {
    const seBlocked = u.reason === 'deny' || u.reason === 'expired';
    const badges = ms.map(m => {
      const ok = m === 'ikev2' ? u.ikev2 : !seBlocked;
      const why = m === 'ikev2' ? (u.reason ? t('r_' + u.reason) : '') : (seBlocked ? t('r_' + u.reason) : '');
      return el('span', { class: 'pill ' + (ok ? 'ok' : 'ng'), title: why }, t('m_' + m) + (ok ? ' ✓' : ' ✗'));
    });
    const sub = [u.realname, u.note, u.expires_day ? t('exp_until', { d: u.expires_day }) : ''].filter(Boolean).join(' / ');
    const sel = el('input', { type: 'checkbox', class: 'user-sel', 'aria-label': u.name });
    sel.checked = USER_SEL.has(u.name);
    sel.addEventListener('change', () => { if (sel.checked) USER_SEL.add(u.name); else USER_SEL.delete(u.name); drawSel(); });
    const acts = el('div', { class: 'dl' });
    if (ms.includes('ikev2') && u.ikev2) {
      for (const o of OSES) acts.append(el('a', { class: 'ghost small btn', href: 'api/profile/' + encodeURIComponent(u.name) + '/' + o + (LANG === 'en' ? '?lang=en' : ''), download: true }, t('os_' + o)));
    }
    if (se.length && !seBlocked) acts.append(el('button', { class: 'ghost small', onclick: () => connInfo(u, d.hub) }, t('conn_info')));
    if (ms.includes('openvpn') && !seBlocked) acts.append(el('a', { class: 'ghost small btn', href: 'api/openvpn', download: true }, t('vpn_openvpn_dl')));
    const reasonLine = ms.includes('ikev2') && !u.ikev2 && u.reason ? el('div', { class: 'sub' }, 'IKEv2: ' + t('r_' + u.reason)) :
      (seBlocked ? el('div', { class: 'sub' }, t('r_' + u.reason)) : null);
    box.append(el('div', { class: 'user' }, el('label', { class: 'check user-check' }, sel),
      el('div', { class: 'who' }, el('b', {}, u.name), ' ', ...badges,
        el('div', { class: 'sub' }, sub || ' '), reasonLine),
      el('div', { class: 'acts' },
        el('button', { class: 'ghost small', onclick: () => changePw(u.name) }, t('change_pw')),
        el('button', { class: 'ghost small', onclick: () => editUser(u) }, t('edit')),
        el('button', { class: 'ghost small danger', onclick: () => delUser(u.name) }, t('del'))),
      acts.childNodes.length ? acts : null));
  }
  if (ms.includes('ikev2') && d.users.some(u => u.ikev2)) box.append(el('p', { class: 'hint' }, t('dl_hint')));
}
async function connInfo(u, hub) {
  // L2TP/IPsec・MS-SSTP・OpenVPN の端末に入れる情報(パスワードと事前共有キーそのものは出さない)
  const v = STATE.vpn || {}, ms = userMethods();
  const l2hub = v.l2tp_hub || hub;
  const uname = l2hub && hub && l2hub !== hub ? u.name + '@' + hub : u.name;
  const lines = [{ text: t('ci_server', { s: STATE.fqdn }) }, { text: t('ci_user', { u: uname }) }, { text: t('ci_pw') }];
  if (ms.includes('l2tp')) lines.push({ text: t('ci_l2tp') }, { text: t('ci_l2tp_win') }, { text: t('ci_l2tp_ios') }, { text: t('ci_l2tp_android') });
  if (ms.includes('sstp')) lines.push({ text: t('ci_sstp') });
  if (ms.includes('openvpn')) lines.push({ text: t('ci_openvpn') });
  await dialog(t('conn_info') + ': ' + u.name, lines, t('ok'));
}
$('#user-add-btn').addEventListener('click', async () => {
  const v = await dialog(t('add_user'), [
    { name: 'name', label: t('user_name'), ac: 'off' },
    { name: 'password', label: t('password'), type: 'password', ac: 'new-password' },
    { name: 'password2', label: t('password_again'), type: 'password', ac: 'new-password' },
    { name: 'realname', label: t('realname') }, { name: 'note', label: t('note') },
    { name: 'expires', label: t('expires_opt'), type: 'date' }]);
  if (!v) return;
  if (v.password !== v.password2) return toast(t('pw_mismatch'), true);
  try { await api('users', v); toast(t('done')); loadUsers(); } catch (e) { toast(e.message, true); }
});
async function changePw(name) {
  const v = await dialog(t('change_pw') + ': ' + name, [
    { name: 'password', label: t('password'), type: 'password', ac: 'new-password' },
    { name: 'password2', label: t('password_again'), type: 'password', ac: 'new-password' }]);
  if (!v) return;
  if (v.password !== v.password2) return toast(t('pw_mismatch'), true);
  try { await api('users/' + encodeURIComponent(name) + '/password', { password: v.password }); toast(t('done')); loadUsers(); } catch (e) { toast(e.message, true); }
}
async function editUser(u) {
  const v = await dialog(t('edit') + ': ' + u.name, [
    { name: 'realname', label: t('realname'), value: u.realname }, { name: 'note', label: t('note'), value: u.note },
    { name: 'expires', label: t('expires_opt'), type: 'date', value: u.expires_day || '' }]);
  if (!v) return;
  try { await api('users/' + encodeURIComponent(u.name) + '/update', v); toast(t('saved')); loadUsers(); } catch (e) { toast(e.message, true); }
}
async function delUser(name) {
  if (!await confirmBox(t('confirm_del', { u: name }))) return;
  try { await api('users/' + encodeURIComponent(name) + '/delete', {}); toast(t('done')); loadUsers(); } catch (e) { toast(e.message, true); }
}

// 選んだユーザーをまとめて削除
const USER_SEL = new Set();
let USER_NAMES = [];
function drawSel() {
  const n = USER_SEL.size, b = $('#user-delsel');
  b.textContent = t('del_sel', { n }); b.classList.toggle('hidden', !n);
  const all = $('#user-selall');
  all.checked = n > 0 && n === USER_NAMES.length; all.indeterminate = n > 0 && n < USER_NAMES.length;
}
$('#user-selall').addEventListener('change', e => {
  USER_SEL.clear(); if (e.target.checked) USER_NAMES.forEach(n => USER_SEL.add(n));
  document.querySelectorAll('.user-sel').forEach(c => { c.checked = e.target.checked; });
  drawSel();
});
$('#user-delsel').addEventListener('click', async () => {
  const names = [...USER_SEL];
  if (!names.length) return;
  const list = names.length > 12 ? names.slice(0, 12).join(', ') + ' …' : names.join(', ');
  if (!await confirmBox(t('confirm_del_sel', { n: names.length, u: list }))) return;
  try {
    const r = await api('userbulk/delete', { names });
    USER_SEL.clear();
    toast(t('deleted_n', { n: r.deleted.length }) + (r.failed.length ? ' ' + t('del_failed', { u: r.failed.map(f => f.name).join(', ') }) : ''), !!r.failed.length);
    loadUsers();
  } catch (e) { toast(e.message, true); }
});

// まとめて登録(CSV・貼り付け)。登録できなかった行は理由を出し、CSV に出すか聞く(出さなければ捨てる)
let BULK_SKIPPED = null;
const BULK_COLS = ['name', 'password', 'realname', 'note', 'expires'];
function csvCell(v) { v = String(v == null ? '' : v); return /[",\r\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
function saveCsv(name, lines) {
  const blob = new Blob(['\ufeff' + lines.join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8' });
  const a = el('a', { href: URL.createObjectURL(blob), download: name }); document.body.append(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
function bulkHeader() { return [t('col_name'), t('col_pw'), t('col_real'), t('col_note'), t('col_exp')].join(','); }
$('#user-bulk-btn').addEventListener('click', () => { $('#bulk-panel').classList.remove('hidden'); $('#bulk-panel').scrollIntoView({ behavior: 'smooth' }); });
$('#bulk-close').addEventListener('click', () => { $('#bulk-panel').classList.add('hidden'); BULK_SKIPPED = null; });
$('#bulk-template').addEventListener('click', () => {
  // ひな形: 「#」の行は説明(取り込むときは読み飛ばす)。入力例も入れる
  saveCsv('vpn-frost-se-users-template.csv', [
    t('tpl_c1'), '# ' + t('bulk_r_name'), '# ' + t('bulk_r_pw'), '# ' + t('bulk_r_text'), '# ' + t('bulk_r_exp'), '# ' + t('bulk_r_excel'),
    bulkHeader(),
    ['tanaka', 'Abcd1234xyz', t('tpl_ex1_real'), t('tpl_ex1_note'), ''].map(csvCell).join(','),
    ['suzuki', 'Efgh5678uvw', t('tpl_ex2_real'), t('tpl_ex2_note'), '20271231'].map(csvCell).join(','),
  ].map(l => l.replace(/,/g, l.startsWith('#') ? '、' : ',')));
});
async function fileB64(f) {
  const buf = new Uint8Array(await f.arrayBuffer());
  let bin = ''; for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  return btoa(bin);
}
$('#bulk-run').addEventListener('click', async () => {
  const f = $('#bulk-file').files[0], text = $('#bulk-text').value;
  if (!f && !text.trim()) return toast(t('bulk_empty'), true);
  if (f && f.size > 2 * 1024 * 1024) return toast(t('bulk_big'), true);
  const btn = $('#bulk-run'); btn.disabled = true;
  try {
    const body = f ? { file: await fileB64(f) } : { text };
    const r = await api('userbulk/import', body);
    $('#bulk-result').classList.remove('hidden');
    $('#bulk-sum').textContent = t('bulk_done', { n: r.added.length, s: r.skipped.length });
    $('#bulk-msgs').textContent = r.skipped.map(x => x.message).join('\n');
    $('#bulk-msgs').classList.toggle('hidden', !r.skipped.length);
    BULK_SKIPPED = r.skipped.length ? r.skipped : null;
    $('#bulk-ask').classList.toggle('hidden', !BULK_SKIPPED);
    $('#bulk-file').value = ''; $('#bulk-text').value = '';
    loadUsers();
  } catch (e) { toast(e.message, true); } finally { btn.disabled = false; }
});
$('#bulk-csv').addEventListener('click', () => {
  if (!BULK_SKIPPED) return;
  // スキップした行: 直してそのまま取り込み直せるように、同じ列の並び + 行と理由
  const lines = [bulkHeader() + ',' + t('col_line') + ',' + t('col_reason')];
  for (const x of BULK_SKIPPED) lines.push([...BULK_COLS.map(k => x.row[k]), x.line, x.message].map(csvCell).join(','));
  const d = new Date(), p = n => String(n).padStart(2, '0');
  saveCsv('vpn-frost-se-users-skipped_' + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + '-' + p(d.getHours()) + p(d.getMinutes()) + '.csv', lines);
  BULK_SKIPPED = null; $('#bulk-ask').classList.add('hidden');
});
$('#bulk-discard').addEventListener('click', () => { BULK_SKIPPED = null; $('#bulk-ask').classList.add('hidden'); toast(t('bulk_discarded')); });

// ---------- 接続中 ----------
async function loadSessions() {
  let d;
  try { d = await api('sessions'); } catch (e) { if (e.message !== 'login') toast(e.message, true); return; }
  const a = $('#sess-ikev2'); a.textContent = '';
  if (!d.ikev2.length) a.append(el('div', { class: 'item empty' }, t('none')));
  for (const s of d.ikev2) a.append(el('div', { class: 'item' }, el('b', {}, s.user || '-'),
    el('span', {}, (s.vip || '') + '  ←  ' + (s.remote || '')), el('span', { class: 'sub' }, s.established ? ago(new Date(Date.now() - s.established * 1000).toISOString()) : s.state)));
  const b = $('#sess-se'); b.textContent = '';
  if (!d.softether.length) b.append(el('div', { class: 'item empty' }, t('none')));
  for (const s of d.softether) b.append(el('div', { class: 'item' }, el('b', {}, s.user || '-'), el('span', {}, s.host || ''), el('span', { class: 'sub' }, s.name || '')));
}
$('#sess-reload').addEventListener('click', loadSessions);

// ---------- ダウンロード ----------
// 自前CA の証明書をまだ信頼していないブラウザでは、リンクから直接ダウンロードすると
// 「ネットワークエラー」になることがある(ダウンロードは別の仕組みで行われ、証明書の例外が効かないため)。
// ページの中で受け取ってから保存する
document.addEventListener('click', async ev => {
  const a = ev.target.closest('a[download]');
  if (!a || !a.getAttribute('href') || !a.getAttribute('href').startsWith('api/')) return;
  ev.preventDefault();
  try {
    const r = await fetch(a.getAttribute('href'), { credentials: 'same-origin' });
    if (r.status === 401) { showLogin(t('login_again')); return; }
    if (!r.ok) { let j = null; try { j = await r.json(); } catch (e) { /* */ } throw new Error(errText(j)); }
    const cd = r.headers.get('Content-Disposition') || '';
    const m = cd.match(/filename="([^"]+)"/);
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const tmp = document.createElement('a');
    tmp.href = url; tmp.download = m ? m[1] : 'download';
    document.body.append(tmp); tmp.click(); tmp.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  } catch (e) { toast(e.message, true); }
});

// ---------- 証明書 ----------
let certSel = null, CERT_SW = null;
function renderCert() {
  const s = STATE; if (!s) return;
  const c = s.cert;
  const kv = $('#cert-info'); kv.textContent = '';
  const add = (k, v) => kv.append(el('div', { class: 'k' }, k), el('div', { class: 'v' }, v));
  add(t('cert_mode'), c.mode === 'ownca' ? t('ownca') : "Let's Encrypt");
  add(t('host'), c.fqdn);
  add(t('expires'), c.not_after ? fmtDate(c.not_after) + '(' + t('days_left', { d: c.days_left }) + ')' : '-');
  add(t('ca_key'), c.ca_key_present ? t('present') : t('absent'));
  if (certSel === null) certSel = c.mode;
  if (!CERT_SW) {
    CERT_SW = seesaw(['ownca', t('ownca')], ['letsencrypt', "Let's Encrypt"], certSel, v => { certSel = v; renderCert(); });
    $('#cert-mode-sw').append(CERT_SW.el);
  }
  CERT_SW.set(certSel, true);
  const modeName = m => m === 'ownca' ? t('ownca') : "Let's Encrypt";
  $('#cert-mode-now').textContent = t('cert_mode_now', { m: modeName(c.mode) }) + (certSel !== c.mode ? SP() + t('cert_unsaved') : '');
  $('#cert-mode-now').classList.toggle('changed', certSel !== c.mode);
  $('#le-opts').classList.toggle('hidden', certSel !== 'letsencrypt');
  // サーバーのアドレス
  if (document.activeElement !== $('#names-main')) $('#names-main').value = s.fqdn || '';
  if (document.activeElement !== $('#names-alt')) $('#names-alt').value = (s.alt_names || []).join('\n');
  $('#names-le-note').classList.toggle('hidden', c.mode !== 'letsencrypt');
  $('#secert-on').checked = !!s.softether_cert;
  const ddsvc = (s.dyndns || {}).service || 'none', dns01 = DD_DNS01.includes(ddsvc);
  $('#le-opt-dns').textContent = t('le_dns_of', { s: DD_LABEL[ddsvc] === '-' ? 'DNS' : DD_LABEL[ddsvc] });
  $('#le-opt-dns').disabled = !dns01;
  $('#le-challenge').value = dns01 ? (s.le_challenge || 'dns') : 'http';
  $('#le-http-note').classList.toggle('hidden', dns01);
  $('#le-http-note').textContent = t(s.mfs_present ? 'le_http_mfs' : 'le_http_only');
  if (!$('#le-email').value) $('#le-email').value = s.le_email || '';
  $('#cakey-state').textContent = c.ca_key_present ? t('present') : t('absent');
  $('#cakey-dl').classList.toggle('hidden', !c.ca_key_present);
  $('#cakey-rm').classList.toggle('hidden', !c.ca_key_present);
  $('#cakey-import').classList.toggle('hidden', c.ca_key_present);
}
async function saveNames(recreate) {
  const body = { main: $('#names-main').value.trim(), alt_names: $('#names-alt').value.split(/[\s,]+/).filter(Boolean) };
  if (recreate) body.recreate_ca = true;
  try { const r = await api('names', body); toast(t('saved')); if (r && r.cert_job) await pollCertJob(); loadState(); }
  catch (e) {
    if (e.data && e.data.error === 'need_new_ca' && !recreate) { if (await confirmBox(t('need_new_ca'))) saveNames(true); return; }
    toast(e.message, true);
  }
}
$('#names-save').addEventListener('click', () => saveNames(false));
$('#cert-apply').addEventListener('click', async () => {
  if (!await confirmBox(t('confirm_switch'))) return;
  const btn = $('#cert-apply'); btn.disabled = true;
  try {
    await api('cert/mode', { mode: certSel, challenge: $('#le-challenge').value, email: $('#le-email').value });
    await pollCertJob();
  } catch (e) { toast(e.message, true); btn.disabled = false; }
});
$('#cert-renew').addEventListener('click', async () => {
  const btn = $('#cert-renew'); btn.disabled = true;
  try { await api('cert/renew', {}); await pollCertJob(); } catch (e) { toast(e.message, true); btn.disabled = false; }
});
$('#cakey-rm').addEventListener('click', async () => {
  if (!await confirmBox(t('confirm_cakey_rm'))) return;
  try { await api('cert/remove-ca-key', {}); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); }
});
$('#cakey-import').addEventListener('click', async () => {
  const v = await dialog(t('cakey_import'), [{ name: 'key', label: t('cakey_paste'), type: 'textarea' }]);
  if (!v) return;
  try { await api('cert/import-ca-key', { key: v.key }); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); }
});

// 証明書の切り替え・作り直しの進み具合(Web UI が途中で再起動しても、結果を読み直して出す)
let certJobTimer = null, CJ_FAILS = 0, CJ_LOST = false, CJ_PHASE = null, CJ_LAST = 0;
function certModeName(m) { return m === 'letsencrypt' ? "Let's Encrypt" : t('ownca'); }
function drawCertJob(job) {
  const bar = $('#certjob-note');
  const on = AUTHED && !!job;
  bar.classList.toggle('hidden', !on);
  if (!on) { clearInterval(certJobTimer); certJobTimer = null; $('#cert-job-inline').classList.add('hidden'); return; }
  const run = job.state === 'running';
  // 証明書が入れ替わったら Web 画面も入れ直されるので、少し待って自動で読み込み直す(1 回だけ)
  if (job.state === 'ok' && job.reload && CJ_PHASE === null) {
    let reloadedFor = null; try { reloadedFor = sessionStorage.getItem('vfse-cj-reloaded'); } catch (e) { /* */ }
    if (reloadedFor === String(job.time) || Date.now() / 1000 - job.time > 120) {
      CJ_PHASE = 'done'; api('certjob/seen', {}).catch(() => {});
    } else {
      CJ_PHASE = 'scheduled';
      try { sessionStorage.setItem('vfse-cj-reloaded', String(job.time)); } catch (e) { /* */ }
      setTimeout(async () => { try { await api('certjob/seen', {}); } catch (e) { /* */ } location.reload(); }, 12000);
    }
  }
  bar.classList.toggle('run', run); bar.classList.toggle('ok', job.state === 'ok'); bar.classList.toggle('ng', job.state === 'failed');
  let title;
  if (run) title = t(job.mode === 'letsencrypt' ? 'cj_run_le' : 'cj_run_own') + SP() + t(job.mode === 'letsencrypt' ? 'elapsed_le' : 'elapsed', { t: fmtElapsed(Math.max(0, Date.now() - (job.started || job.time) * 1000)) });
  else if (job.state === 'ok') title = t(job.action === 'renew' ? 'cj_ok_renew' : 'cj_ok_switch', { m: certModeName(job.mode) });
  else title = t(job.action === 'renew' ? 'cj_ng_renew' : 'cj_ng_switch', { m: certModeName(job.mode) });
  if (job.state === 'ok' && CJ_PHASE === 'scheduled') title += ' ' + t('cj_reload');
  if (CJ_LOST) title = t('lost_conn');
  $('#certjob-title').textContent = title;
  $('#certjob-reload').classList.toggle('hidden', !CJ_LOST);
  const inl = $('#cert-job-inline');
  inl.textContent = title; inl.classList.toggle('hidden', false); inl.className = 'job-inline ' + (run ? 'run' : job.state === 'ok' ? 'ok' : 'ng');
  const err = $('#certjob-err');
  err.textContent = job.state === 'failed' ? t('cj_reason') + (job.error === 'interrupted' ? t('cj_interrupted') : job.error) : '';
  err.classList.toggle('hidden', job.state !== 'failed');
  $('#certjob-spin').classList.toggle('hidden', !run);
  $('#certjob-close').classList.toggle('hidden', run);
  $('#cert-apply').disabled = run; $('#cert-renew').disabled = run;
  if (run && !certJobTimer) certJobTimer = setInterval(pollCertJob, 1000);
  if (!run && certJobTimer) { clearInterval(certJobTimer); certJobTimer = null; }
}
async function pollCertJob() {
  // 1 秒ごとに経過時間を出し、3 秒ごとにサーバーに尋ねる
  if (STATE && STATE.cert_job && Date.now() - CJ_LAST < 3000) { drawCertJob(STATE.cert_job); return; }
  CJ_LAST = Date.now();
  try {
    const r = await fetch('api/certjob', { credentials: 'same-origin' });
    if (!r.ok) throw new Error('http');
    const j = await r.json();
    CJ_FAILS = 0; CJ_LOST = false;
    const was = STATE && STATE.cert_job && STATE.cert_job.state;
    if (STATE) STATE.cert_job = j.job;
    drawCertJob(j.job);
    if (was === 'running' && j.job && j.job.state !== 'running') { certSel = null; if (!j.job.reload) loadState(); }
  } catch (e) {
    // Web 画面が入れ直されている間はつながらない。1 分たってもつながらなければ、再読み込みを案内する
    if (++CJ_FAILS >= 20 && !CJ_LOST) { CJ_LOST = true; if (STATE && STATE.cert_job) drawCertJob(STATE.cert_job); }
  }
}
$('#certjob-reload').addEventListener('click', () => location.reload());
$('#certjob-close').addEventListener('click', async () => {
  try { await api('certjob/clear', {}); } catch (e) { /* */ }
  if (STATE) STATE.cert_job = null;
  drawCertJob(null);
});

// ---------- ライセンス(設定の画面の一番下) ----------
let LIC = null;
async function renderLicenses() {
  if (!LIC) { try { LIC = await api('licenses'); } catch (e) { LIC = {}; } }
  const v = LIC, tb = $('#lic-body'); tb.textContent = '';
  const link = (href, txt) => el('a', { href, target: '_blank', rel: 'noopener' }, txt);
  const rows = [
    ['VPN Frost SE', v.vfse ? 'v' + v.vfse : '', 'lic_u_vfse', 'MIT License(Copyright (c) compact)', 'licenses/LICENSE-vpn-frost-se.txt'],
    ['SoftEther VPN', v.softether ? v.softether + '(' + t('lic_built') + ')' : '', 'lic_u_se', 'Apache License 2.0', 'https://github.com/SoftEtherVPN/SoftEtherVPN_Stable/blob/master/LICENSE'],
    ['strongSwan', v.strongswan ? v.strongswan + '(' + t('lic_os') + ')' : t('lic_os'), 'lic_u_sw', t('lic_gpl2p'), 'https://github.com/strongswan/strongswan/blob/master/COPYING'],
    ['dnsmasq', v.dnsmasq ? v.dnsmasq + '(' + t('lic_os') + ')' : t('lic_os'), 'lic_u_dnsmasq', 'GNU GPL v2 / v3', 'https://thekelleys.org.uk/dnsmasq/doc.html'],
    ['nftables', t('lic_os'), 'lic_u_nft', 'GNU GPL v2', 'https://netfilter.org/projects/nftables/'],
    ['Certbot', t('lic_os'), 'lic_u_certbot', 'Apache License 2.0', 'https://github.com/certbot/certbot/blob/main/LICENSE.txt'],
    ['Python 3', t('lic_os'), 'lic_u_py', 'PSF License', 'https://docs.python.org/3/license.html'],
    ['xterm.js', '6.0.0', 'lic_u_xterm', 'MIT License', 'vendor/LICENSE-xterm.txt'],
    ['@xterm/addon-fit', '0.11.0', 'lic_u_xterm', 'MIT License', 'vendor/LICENSE-xterm-addon-fit.txt'],
  ];
  for (const [name, ver, use, lic, href] of rows) {
    tb.append(el('tr', {}, el('td', {}, name, ver ? el('span', { class: 'ver' }, ver) : null), el('td', {}, t(use)),
      el('td', {}, lic, el('span', { class: 'ver' }, link(href, t('lic_text'))))));
  }
}

// ---------- ダイナミック DNS の入力欄(初期設定と「設定」で共通) ----------
const DD_LABEL = { mydns: 'MyDNS', duckdns: 'DuckDNS', cloudflare: 'Cloudflare', dyndns2: 'dyndns2', url: 'URL', none: '-' };
const DD_DNS01 = ['mydns', 'duckdns', 'cloudflare'];
const DD_PRESET = { noip: 'dynupdate.no-ip.com', dynu: 'api.dynu.com' };
const DD_HINTS = [['mydns.jp', 'mydns', ''], ['duckdns.org', 'duckdns', ''],
  ['.ddns.net', 'dyndns2', 'noip'], ['.hopto.org', 'dyndns2', 'noip'], ['.zapto.org', 'dyndns2', 'noip'], ['.sytes.net', 'dyndns2', 'noip'],
  ['.myftp.org', 'dyndns2', 'noip'], ['.servebeer.com', 'dyndns2', 'noip'],
  ['.dynu.net', 'dyndns2', 'dynu'], ['.freeddns.org', 'dyndns2', 'dynu'], ['.mywire.org', 'dyndns2', 'dynu']];
const DD_BOX = {};
let DD_DIRTY = false, DD_LAST = {};
function ddGuess(fqdn) {
  const f = (fqdn || '').toLowerCase();
  for (const [suf, svc, pre] of DD_HINTS) if (f.endsWith(suf)) return [svc, pre];
  return ['', ''];
}
function ddMount(p, box) {
  const frag = $('#dd-tpl').content.cloneNode(true);
  frag.querySelectorAll('[id]').forEach(x => { x.id = x.id.replace(/^X-/, p + '-'); });
  box.append(frag);
  DD_BOX[p] = box;
  box.querySelectorAll('[data-t]').forEach(x => { x.textContent = t(x.dataset.t); });
  const q = id => $('#' + p + '-' + id);
  q('svc').addEventListener('change', () => { q('svc').dataset.touched = '1'; ddDraw(p); if (p === 'su') drawSetup(); });
  q('d2pre').addEventListener('change', () => ddDraw(p));
  q('v6').addEventListener('change', () => ddDraw(p));
  if (p === 'dd') box.addEventListener('input', () => { DD_DIRTY = true; });
  if (p === 'dd') box.addEventListener('change', () => { DD_DIRTY = true; });
}
function ddDraw(p) {
  const q = id => $('#' + p + '-' + id), svc = q('svc').value;
  DD_BOX[p].querySelectorAll('[data-svc]').forEach(x => x.classList.toggle('hidden', x.dataset.svc !== svc));
  q('svc-hint').textContent = t('dd_h_' + svc);
  q('d2srv-l').classList.toggle('hidden', q('d2pre').value !== 'other');
  q('v6-l').classList.toggle('hidden', !['mydns', 'duckdns', 'cloudflare', 'url'].includes(svc));
  q('url6-l').classList.toggle('hidden', !(svc === 'url' && q('v6').checked));
  if (p === 'dd') {
    const d = DD_LAST, have = { mydns: d.mydns_has_password, duckdns: d.duckdns_has_token, cloudflare: d.cloudflare_has_token, dyndns2: d.dyndns2_has_password, url: d.url4_set };
    $('#dd-secret-hint').classList.toggle('hidden', !have[svc]);
  }
}
function ddHave() {
  const d = DD_LAST;
  return { mydns: d.mydns_has_password, duckdns: d.duckdns_has_token, cloudflare: d.cloudflare_has_token, dyndns2: d.dyndns2_has_password, url: d.url4_set };
}
function ddSetServer(p, host) {
  const pre = Object.keys(DD_PRESET).find(k => DD_PRESET[k] === host);
  $('#' + p + '-d2pre').value = pre || (host ? 'other' : 'noip');
  if (!pre) $('#' + p + '-d2srv').value = host || '';
}
function ddRead(p) {
  const q = id => $('#' + p + '-' + id), pre = q('d2pre').value;
  return { service: q('svc').value, ipv6: q('v6').checked,
    mydns_id: q('mdid').value.trim(), mydns_password: q('mdpw').value,
    duckdns_token: q('dktok').value.trim(), cloudflare_token: q('cftok').value.trim(),
    dyndns2_server: pre === 'other' ? q('d2srv').value.trim() : DD_PRESET[pre],
    dyndns2_user: q('d2user').value.trim(), dyndns2_password: q('d2pw').value,
    url4: q('url4').value.trim(), url6: q('url6').value.trim() };
}
// 足りないものがあればエラーの文言を返す(have: 保存済みの秘密の値がある項目)
function ddCheck(r, fqdn, have) {
  have = have || {};
  if (r.service === 'mydns' && (!r.mydns_id || !(r.mydns_password || have.mydns))) return t('su_need_dd');
  if (r.service === 'duckdns') {
    if (!/\.duckdns\.org$/.test(fqdn)) return t('duck_name');
    if (!(r.duckdns_token || have.duckdns)) return t('su_need_dd');
  }
  if (r.service === 'cloudflare') {
    if (!fqdn || /^[0-9.]+$/.test(fqdn) || fqdn.indexOf('.') < 0) return t('cf_name');
    if (!(r.cloudflare_token || have.cloudflare)) return t('su_need_dd');
  }
  if (r.service === 'dyndns2' && (!r.dyndns2_server || !r.dyndns2_user || !(r.dyndns2_password || have.dyndns2))) return t('su_need_dd');
  if (r.service === 'url') {
    if (!(r.url4 || have.url)) return t('su_need_dd');
    if ([r.url4, r.url6].some(u => u && !/^https?:\/\//.test(u))) return t('bad_url');
  }
  return '';
}
function ddFill(d) {
  const q = id => $('#dd-' + id);
  DD_LAST = d;
  if (!DD_DIRTY) {
    q('svc').value = d.service || 'none';
    q('mdid').value = d.mydns_id || '';
    q('d2user').value = d.dyndns2_user || '';
    ddSetServer('dd', d.dyndns2_server || '');
    q('v6').checked = !!d.ipv6;
  }
  // 保存済みのパスワード・トークンは「入力済み」と出す(値そのものは画面に来ない)
  q('mdpw').placeholder = d.mydns_has_password ? t('secret_set') : '';
  q('dktok').placeholder = d.duckdns_has_token ? t('secret_set') : '';
  q('cftok').placeholder = d.cloudflare_has_token ? t('secret_set') : '';
  q('d2pw').placeholder = d.dyndns2_has_password ? t('secret_set') : '';
  q('url4').placeholder = d.url4_mask || 'https://example.com/update?token=...&ip={ip}';
  q('url6').placeholder = d.url6_mask || 'https://example.com/update?token=...&ipv6={ipv6}';
  const st = d.status;
  $('#md-state').textContent = st && d.service !== 'none' ? t('mydns_last', { t: fmtDate(st.time), ip: st.ip || '-' }) + ' — ' + (st.ok ? 'OK' : 'NG') : '';
  $('#md-now').classList.toggle('hidden', d.service === 'none');
  ddDraw('dd');
}
ddMount('su', $('#su-dd'));
ddMount('dd', $('#dd-box'));

// ---------- 設定 ----------
function renderSettings() {
  const s = STATE; if (!s) return;
  ddFill(s.dyndns || {});
  if (document.activeElement !== $('#dns')) $('#dns').value = (s.dns || []).join(', ');
  $('#dns-hint').textContent = t('dns_hint', { d: (s.dhcp_dns || []).join(', ') || '-' });
  renderDdns(s.ddns || {});
  if (s.mode === 'add' && !ENV_LOADED) {
    ENV_LOADED = true;
    api('env').then(j => {
      const ul = $('#env-lines'); ul.textContent = '';
      for (const line of j.explain || []) ul.append(el('li', {}, line));
      $('#env-panel').classList.remove('hidden');
    }).catch(() => { ENV_LOADED = false; });
  }
  renderUpdate(s);
  $('#web-allow').value = s.web_allow || 'private';
  $('#term-en').checked = !!s.term_enabled;
  if (document.activeElement !== $('#term-user')) $('#term-user').value = s.term_user || '';
  $('#tab-term-btn').classList.toggle('hidden', !s.term_enabled);
  const kv = $('#about'); kv.textContent = '';
  const add = (k, v) => kv.append(el('div', { class: 'k' }, k), el('div', { class: 'v' }, v));
  add(t('version'), 'v' + s.version);
  add(t('mode'), s.mode === 'new' ? t('mode_new') : t('mode_add'));
  add(t('host'), s.fqdn);
  add(t('hub'), s.hub);
  add(t('pool'), s.pool);
  if (s.tap_subnet) add(t('tap'), s.tap_subnet);
}
$('#md-save').addEventListener('click', async () => {
  const r = ddRead('dd'), bad = ddCheck(r, (STATE && STATE.fqdn) || '', ddHave());
  if (bad) return toast(bad, true);
  try {
    await api('settings', { dyndns: r });
    ['mdpw', 'dktok', 'cftok', 'd2pw', 'url4', 'url6'].forEach(k => { $('#dd-' + k).value = ''; });
    DD_DIRTY = false; toast(t('saved')); loadState();
  } catch (e) { toast(e.message, true); }
});
$('#md-now').addEventListener('click', async () => {
  try { const r = await api('mydns', {}); toast(r.status && r.status.ok ? t('done') : t('dd_ng'), !(r.status && r.status.ok)); loadState(); } catch (e) { toast(e.message, true); }
});
$('#set-save').addEventListener('click', async () => {
  try { await api('settings', { dns: $('#dns').value, web_allow: $('#web-allow').value, term_enabled: $('#term-en').checked, term_user: $('#term-user').value }); toast(t('saved')); loadState(); } catch (e) { toast(e.message, true); }
});
$('#pw-save').addEventListener('click', async () => {
  if ($('#pw-new').value !== $('#pw-new2').value) return toast(t('pw_mismatch'), true);
  try {
    await api('password', { current: $('#pw-cur').value, new: $('#pw-new').value });
    ['#pw-cur', '#pw-new', '#pw-new2'].forEach(x => { $(x).value = ''; });
    toast(t('pw_done'));
  } catch (e) { toast(e.message, true); }
});
$('#ports-go').addEventListener('click', () => showTab('vpn'));

// ---------- ネットワーク変更の確定待ち(どの画面でも出す) ----------
let PEND_LEFT = 0, PEND_TIMER = null, AUTHED = false;
function setPending(left) {
  PEND_LEFT = left || 0;
  clearInterval(PEND_TIMER);
  drawPending();
  if (PEND_LEFT > 0) PEND_TIMER = setInterval(() => {
    PEND_LEFT--; drawPending();
    if (PEND_LEFT <= 0) { clearInterval(PEND_TIMER); setTimeout(checkPending, 5000); }
  }, 1000);
}
function drawPending() {
  const on = PEND_LEFT > 0, bar = $('#net-pending');
  bar.classList.toggle('hidden', !on);
  if (on) {
    $('#net-pending-text').textContent = t(AUTHED ? 'net_pending' : 'net_pending_login', { s: PEND_LEFT });
    $('#net-pending-btns').classList.toggle('hidden', !AUTHED);
  }
  // 上に固定したお知らせの下に、メニューが隠れないようにする
}
window.addEventListener('resize', () => drawPending());
async function checkPending() {
  try { const j = await (await fetch('api/session', { credentials: 'same-origin' })).json(); setPending(j.net_pending_left); } catch (e) { /* */ }
}

// ---------- ネットワーク ----------
let NET = null;
async function loadNet() {
  try { NET = await api('net'); } catch (e) { if (e.message !== 'login') toast(e.message, true); return; }
  renderNet();
}
// ネットワークの画面: 実物のアダプターを「有線 LAN」「Wi-Fi」のまとまりに分け、閉じたカードに要約を出す。
// 変えるときだけ欄を開く。Multi Frost Server があるときは、そちらが受け持つアダプター(eth0・wlan0)は見せるだけ
const NET_OPEN = new Set();          // 開いている欄(読み直しても開いたまま)
const ICON_ETH = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="7" width="16" height="11" rx="2"/><path d="M8 18v-3M12 18v-3M16 18v-3M9 7V4h6v3"/></svg>';
const ICON_WIFI = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M2.5 9a14 14 0 0 1 19 0M5.5 12.5a9.5 9.5 0 0 1 13 0M8.6 15.8a5 5 0 0 1 6.8 0"/><circle cx="12" cy="19" r="1.2" fill="currentColor"/></svg>';
function netSection(dev, key, title, body, openByDefault) {
  const id = dev + ':' + key;
  const d = el('details', { class: 'nic-sec' }, el('summary', {}, title), body);
  d.open = NET_OPEN.has(id) || (!!openByDefault && !NET_OPEN.has('closed:' + id));
  d.addEventListener('toggle', () => {
    if (d.open) { NET_OPEN.add(id); NET_OPEN.delete('closed:' + id); } else { NET_OPEN.delete(id); NET_OPEN.add('closed:' + id); }
  });
  return d;
}
function renderNet() {
  const box = $('#net-devs'); box.textContent = '';
  if (!NET.available) { box.append(el('p', { class: 'sub' }, t('net_unavailable'))); return; }
  const sec = NET.rollback_sec || 120;
  document.querySelector('[data-t="net_hint"]').textContent = t('net_hint', { s: sec });
  setPending(NET.pending_left);
  const mf = NET.mfs || {};
  if (mf.present) {
    box.append(el('div', { class: 'note mfs-note' },
      el('p', {}, el('b', {}, t('mfs_net_title')), ' ', t('mfs_net_body', { d: (mf.managed || []).join('・') })),
      el('a', { class: 'primary small', href: 'http://' + location.hostname + (mf.port && mf.port !== 80 ? ':' + mf.port : '') + '/', target: '_blank', rel: 'noopener' }, t('mfs_open'))));
  }
  const groups = [['ethernet', t('dev_ethernet'), ICON_ETH], ['wifi', t('dev_wifi'), ICON_WIFI]];
  let any = false;
  for (const [type, label, icon] of groups) {
    const devs = NET.devices.filter(d => d.type === type);
    if (!devs.length) continue;
    any = true;
    const grid = el('div', { class: 'nic-grid' });
    for (const d of devs) grid.append(nicCard(d, icon, sec, mf));
    const h = el('div', { class: 'panel-h' }, el('h3', { class: 'nic-gh' }, el('span', { class: 'nic-ic' }), label),
      el('span', { class: 'sub' }, t('nic_count', { n: devs.length })));
    h.querySelector('.nic-ic').innerHTML = icon;
    box.append(el('div', { class: 'panel glass nic-group' }, h, grid));
  }
  if (!any) box.append(el('p', { class: 'sub' }, t('nic_none')));
}
function nicCard(d, icon, sec, mf) {
  const c = d.config || {};
  const locked = !!(mf.present && (mf.managed || []).includes(d.device));
  const st = d.state.startsWith('connected') ? 'connected' : d.state;
  const stLabel = T.ja['st_' + st] ? t('st_' + st) : d.state;
  const card = el('div', { class: 'nic' + (locked ? ' locked' : '') + (st === 'connected' ? '' : ' off') });
  // 見出し: 名前・状態・使うスイッチ(または鍵)
  const on = el('input', { type: 'checkbox' }); on.checked = c.autoconnect !== false && d.managed_auto !== false;
  on.disabled = locked;
  on.addEventListener('change', async () => {
    const msg = on.checked ? t('net_confirm_change', { d: d.device }) : t('net_confirm_off', { d: d.device, s: sec });
    if (!await confirmBox(msg)) { on.checked = !on.checked; return; }
    try { await api('net/enable', { device: d.device, on: on.checked }); toast(t('done')); setTimeout(loadNet, 4000); } catch (e) { on.checked = !on.checked; toast(e.message, true); }
  });
  const head = el('div', { class: 'nic-h' },
    el('span', { class: 'nic-ic' }), el('b', {}, d.device), el('span', { class: 'pill ' + (st === 'connected' ? 'ok' : 'ng') }, stLabel),
    el('label', { class: 'check nic-use', title: locked ? t('mfs_locked') : '' }, on, el('span', {}, t('use_short'))));
  head.querySelector('.nic-ic').innerHTML = icon;
  card.append(head);
  // 1 行の要約
  const addr = (d.addresses || [])[0] || '';
  const method = c.method === 'manual' ? t('static') : (c.method ? t('dhcp') : '');
  const sum = [addr || t('no_addr'), method, d.type === 'wifi' && c.ssid ? c.ssid : '', d.gateway ? 'GW ' + d.gateway : ''].filter(Boolean).join(' ・ ');
  card.append(el('p', { class: 'nic-sum' }, sum));
  if (NET.client_device === d.device) card.append(el('p', { class: 'nic-here' }, t('in_use_here')));
  if (locked) {
    const lk = el('p', { class: 'nic-lock' }, el('span', {}), t('mfs_locked'));
    lk.firstChild.innerHTML = '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>';
    card.append(lk);
  }
  // IP アドレス(DHCP / 固定)
  const bD = el('button', { type: 'button', class: 'ss-l', role: 'radio' }, t('dhcp'));
  const bS = el('button', { type: 'button', class: 'ss-r', role: 'radio' }, t('static'));
  const knob = el('button', { type: 'button', class: 'ss-track', 'aria-label': t('ip_method') }, el('span', { class: 'ss-knob' }));
  const seg = el('div', { class: 'seesaw', role: 'radiogroup' }, bD, knob, bS);
  const curMode = c.method === 'manual' ? 'manual' : 'auto';
  const nowLine = el('p', { class: 'ip-now' });
  const cur = (c.addresses || '').split(',')[0] || addr;
  const [ip0, pf0] = cur.split('/');
  const fIp = el('input', { value: ip0 || '' }), fPf = el('input', { value: pf0 || '24', inputmode: 'numeric' });
  const fGw = el('input', { value: c.gateway || d.gateway || '' }), fDns = el('input', { value: (c.dns || '').replace(/ /g, '') });
  const stat = el('div', { class: 'static-box' },
    el('div', { class: 'grid4' },
      el('label', {}, el('span', {}, t('ip_addr')), fIp), el('label', {}, el('span', {}, t('prefix')), fPf),
      el('label', {}, el('span', {}, t('gw')), fGw), el('label', {}, el('span', {}, t('dns_opt')), fDns)),
    el('p', { class: 'hint' }, t('static_hint')));
  let mode = curMode;
  const sync = () => {
    seg.classList.toggle('right', mode === 'manual');
    bD.classList.toggle('on', mode === 'auto'); bS.classList.toggle('on', mode === 'manual');
    bD.setAttribute('aria-checked', mode === 'auto'); bS.setAttribute('aria-checked', mode === 'manual');
    stat.classList.toggle('hidden', mode !== 'manual');
    nowLine.textContent = t('ip_now_is', { m: t(curMode === 'manual' ? 'static' : 'dhcp') }) + SP() +
      (mode === curMode && mode === 'auto' ? t('ip_same') : (mode !== curMode ? t('ip_unsaved') : ''));
    nowLine.classList.toggle('changed', mode !== curMode);
  };
  bD.onclick = () => { mode = 'auto'; sync(); }; bS.onclick = () => { mode = 'manual'; sync(); };
  knob.onclick = () => { mode = mode === 'auto' ? 'manual' : 'auto'; sync(); };
  sync();
  const apply = el('button', { class: 'primary small', type: 'button', onclick: async () => {
    if (!await confirmBox(t('net_confirm_change', { d: d.device }))) return;
    try {
      const r = await api('net/ipv4', { device: d.device, method: mode, address: fIp.value, prefix: fPf.value, gateway: fGw.value, dns: fDns.value });
      if (r.new_address && r.new_address !== location.hostname) {
        const u = location.protocol + '//' + r.new_address + ':' + (location.port || 443) + '/';
        toast(t('net_moved', { u, s: r.rollback_sec }));
        setTimeout(() => { location.href = u + '#net'; }, 6000);
      } else { toast(t('done')); setTimeout(loadNet, 6000); }
    } catch (e) { toast(e.message, true); }
  } }, t('net_apply'));
  const ipBody = el('fieldset', { class: 'nic-fs' }, seg, nowLine, stat, locked ? null : el('div', { class: 'row left' }, apply));
  ipBody.disabled = locked;
  card.append(netSection(d.device, 'ip', t('sec_ip'), ipBody));
  // つなぐ Wi-Fi(Wi-Fi のカードだけ)
  if (d.type === 'wifi') {
    const list = el('div', { class: 'list' });
    const scan = el('button', { class: 'ghost small', type: 'button', onclick: () => wifiScan(list, locked) }, t('wifi_scan'));
    scan.disabled = locked;
    card.append(netSection(d.device, 'wifi', t('wifi_choose'), el('div', {}, el('div', { class: 'row left' }, scan), list)));
  }
  // 詳しい情報
  const kv = el('div', { class: 'kv' });
  const add = (k, v) => { if (v) kv.append(el('div', { class: 'k' }, k), el('div', { class: 'v' }, v)); };
  add(t('addr_now'), (d.addresses || []).join(', ') || '-');
  add(t('gw'), d.gateway); add(t('dns'), (d.dns_now || []).join(', '));
  if (d.type === 'wifi') add(t('ssid_now'), c.ssid);
  add(t('mac'), d.mac); add(t('profile'), d.connection);
  card.append(netSection(d.device, 'info', t('sec_info'), kv));
  return card;
}
async function wifiScan(box, locked) {
  box.textContent = ''; box.append(el('div', { class: 'item empty' }, t('wifi_scanning')));
  let r;
  try { r = await api('net/scan', {}); } catch (e) { box.textContent = ''; toast(e.message, true); return; }
  box.textContent = '';
  if (!r.networks.length) box.append(el('div', { class: 'item empty' }, t('wifi_none')));
  for (const n of r.networks) {
    const b = el('button', { class: 'ghost small', onclick: async () => {
      let pw = '';
      if (n.security) {
        const v = await dialog(n.ssid, [{ name: 'pw', label: t('wifi_pw', { s: n.ssid }), type: 'password', ac: 'off' }], t('wifi_connect'));
        if (!v) return; pw = v.pw;
      }
      try { await api('net/wifi', { ssid: n.ssid, password: pw }); toast(t('done')); setTimeout(loadNet, 8000); } catch (e) { toast(e.message, true); }
    } }, t('wifi_connect'));
    b.disabled = locked || n.in_use;
    box.append(el('div', { class: 'item' },
      el('b', {}, n.ssid + (n.in_use ? ' ✓' : '')), el('span', { class: 'sub' }, n.signal + '% / ch' + n.channel + ' / ' + (n.security || t('wifi_open'))), b));
  }
}
$('#net-confirm').addEventListener('click', async () => { try { await api('net/confirm', {}); setPending(0); toast(t('done')); if (TAB === 'net') loadNet(); } catch (e) { toast(e.message, true); } });
$('#net-revert').addEventListener('click', async () => { try { await api('net/rollback', {}); setPending(0); toast(t('done')); if (TAB === 'net') setTimeout(loadNet, 5000); } catch (e) { toast(e.message, true); } });
// ---------- VPN の方式 ----------
let VPN_SW = null, VPN_SEL = null;
function renderVpn() {
  const s = STATE; if (!s || !s.vpn) return;
  const v = s.vpn;
  if (VPN_SEL === null) VPN_SEL = v.mode;
  if (!VPN_SW) {
    VPN_SW = seesaw(['ikev2', t('vpn_ikev2')], ['ipsec', t('vpn_ipsec')], VPN_SEL, x => { VPN_SEL = x; drawVpnSel(); });
    $('#vpn-mode-sw').append(VPN_SW.el);
  }
  VPN_SW.set(VPN_SEL, true);
  $('#vpn-l2tp').checked = !!v.l2tp; $('#vpn-etherip').checked = !!v.etherip;
  $('#vpn-psk').value = ''; $('#vpn-psk').placeholder = v.has_psk ? t('secret_set') : '';
  $('#vpn-psk-hint').textContent = v.has_psk ? t('secret_keep') : '';
  const hub = $('#vpn-hub'); hub.textContent = '';
  for (const h of (s.hubs || [])) hub.append(el('option', { value: h }, h));
  hub.value = v.l2tp_hub || s.hub;
  if (hub.value !== (v.l2tp_hub || s.hub)) {     // 選べる一覧にない仮想 HUB が設定されている
    const h = v.l2tp_hub || s.hub;
    hub.append(el('option', { value: h }, h)); hub.value = h;
  }
  drawHubWarn();
  if (document.activeElement !== $('#mss-val')) $('#mss-val').value = s.mss || 1300;
  $('#vpn-openvpn').checked = !!v.openvpn; $('#vpn-ovports').value = v.openvpn_ports || '1194';
  $('#vpn-sstp').checked = !!v.sstp;
  $('#vpn-psk-show').classList.toggle('hidden', !v.has_psk);
  drawVpnSel();
  renderRanges();
  renderPorts();
}
function drawHubWarn() {
  const s = STATE, h = $('#vpn-hub').value, users = s.hub_users || {};
  let msg = '';
  if (!(h in users)) msg = t('vpn_hub_none', { h: s.hub });
  else if (!users[h] && h !== s.hub) msg = t('vpn_hub_empty', { h: s.hub });
  $('#vpn-hub-warn').textContent = msg;
  $('#vpn-hub-warn').classList.toggle('hidden', !msg);
}
$('#vpn-hub').addEventListener('change', drawHubWarn);
$('#mss-save').addEventListener('click', async () => {
  const v = $('#mss-val').value.trim();
  if (!/^\d+$/.test(v) || +v < 1200 || +v > 1460) return toast(t('bad_mss'), true);
  try { await api('settings', { mss: +v }); toast(t('saved')); loadState(); } catch (e) { toast(e.message, true); }
});
function drawVpnSel() {
  const v = STATE.vpn;
  const name = m => m === 'ikev2' ? t('vpn_ikev2') : t('vpn_ipsec');
  $('#vpn-mode-now').textContent = t('vpn_now', { m: name(v.mode) }) + (VPN_SEL !== v.mode ? SP() + t('vpn_unsaved') : '');
  $('#vpn-mode-now').classList.toggle('changed', VPN_SEL !== v.mode);
  $('#vpn-ipsec-opts').classList.toggle('hidden', VPN_SEL !== 'ipsec');
  $('#vpn-ikev2-note').classList.toggle('hidden', VPN_SEL !== 'ikev2');
}
let DHCP_SW = null, ENV_LOADED = false;
function renderRanges() {
  const s = STATE; if (!s) return;
  const d = s.dhcp || {};
  document.querySelectorAll('.rg-se').forEach(x => x.classList.toggle('hidden', !d.available));
  $('#rg-used').textContent = t('rg_used', { n: (s.used_networks || []).join(', ') || '-' });
  const set = (id, val) => { if (document.activeElement !== $(id)) $(id).value = val || ''; };
  set('#rg-pool', s.pool); set('#rg-tap', d.subnet); set('#rg-lease', d.lease_hours || 12);
  set('#rg-pstart', (s.pool_range || [])[0]); set('#rg-pend', (s.pool_range || [])[1]);
  if (document.activeElement !== $('#rg-lan')) $('#rg-lan').checked = !!s.ike_lan;
  drawLanMode();
  set('#rg-start', (d.range || [])[0]); set('#rg-end', (d.range || [])[1]);
  if (d.available) {
    if (!DHCP_SW) {
      DHCP_SW = seesaw(['on', t('dhcp_use')], ['off', t('dhcp_nouse')], d.enabled ? 'on' : 'off', async x => {
        const on = x === 'on';
        if (!await confirmBox(t(on ? 'dhcp_confirm_on' : 'dhcp_confirm_off'))) { DHCP_SW.set(on ? 'off' : 'on', true); return; }
        try { await api('dhcp', { enabled: on }); toast(t('done')); loadState(); }
        catch (e) { toast(e.message, true); DHCP_SW.set(on ? 'off' : 'on', true); }
      });
      $('#dhcp-sw').append(DHCP_SW.el);
    }
    DHCP_SW.set(d.enabled ? 'on' : 'off', true);
  }
}
function drawLanMode() {
  // IKEv2 の端末を LAN に置くときは、範囲は LAN そのもの(変えられない)。振る範囲は必ず決める
  const on = $('#rg-lan').checked, s = STATE || {}, lan = s.lan || {};
  $('#rg-pool').disabled = on;
  $('#rg-lan-hint').classList.toggle('hidden', !on);
  if (on) {
    $('#rg-pool').value = lan.network || '';
    $('#rg-lan-hint').textContent = t('rg_lan_hint', { n: lan.network || '-', me: lan.me || '-' });
    if (!$('#rg-pstart').value && (s.lan_suggest || [])[0]) { $('#rg-pstart').value = s.lan_suggest[0]; $('#rg-pend').value = s.lan_suggest[1]; }
  } else if (s.ike_lan && $('#rg-pool').value === (lan.network || '')) {
    $('#rg-pool').value = ''; $('#rg-pstart').value = ''; $('#rg-pend').value = '';
  }
}
$('#rg-lan').addEventListener('change', drawLanMode);
$('#rg-suggest').addEventListener('click', async () => {
  try {
    const r = await api('ranges/suggest', {});
    const sg = r.suggest || [];
    if (sg[1] && !$('#rg-lan').checked) { $('#rg-pool').value = sg[1]; $('#rg-pstart').value = ''; $('#rg-pend').value = ''; }
    if (sg[0] && STATE.dhcp && STATE.dhcp.available) { $('#rg-tap').value = sg[0]; $('#rg-start').value = ''; $('#rg-end').value = ''; }
    toast(t('rg_suggested'));
  } catch (e) { toast(e.message, true); }
});
$('#rg-save').addEventListener('click', async () => {
  if (!await confirmBox(t('rg_confirm'))) return;
  try {
    await api('ranges', { ike_lan: $('#rg-lan').checked, pool: $('#rg-pool').value, pool_start: $('#rg-pstart').value, pool_end: $('#rg-pend').value, tap_subnet: $('#rg-tap').value, dhcp_start: $('#rg-start').value,
      dhcp_end: $('#rg-end').value, dhcp_lease_hours: $('#rg-lease').value });
    toast(t('done')); await loadState(); renderVpn();
  } catch (e) {
    const k = e.data && String(e.data.error || '');
    toast(k && k.startsWith('range_overlap_lan') ? t('range_overlap_lan') + ' (' + k.split(':')[1] + ')' : e.message, true);
  }
});
$('#secert-on').addEventListener('change', async () => {
  try { await api('cert/softether', { on: $('#secert-on').checked }); toast(t('done')); loadState(); }
  catch (e) { toast(e.message, true); $('#secert-on').checked = !$('#secert-on').checked; }
});
function drawUpnp(u) {
  const ul = $('#upnp-result'); ul.textContent = '';
  if (!u) return;
  for (const r of u.results || u.mappings || []) {
    ul.append(el('li', {}, r.proto + ' ' + r.port + '(' + r.label + '): ' + (r.ok === false ? t('upnp_ng') + ' ' + (r.error || '') : t('upnp_ok', { ip: u.to || '' }))));
  }
}
function drawLine(l) {
  const ul = $('#line-result'); ul.textContent = '';
  if (!l) return;
  ul.append(el('li', {}, el('b', {}, t('line_' + l.kind))));
  if (l.public_v4) ul.append(el('li', {}, t('line_pub4', { ip: l.public_v4 })));
  if (l.router_v4) ul.append(el('li', {}, t('line_router4', { ip: l.router_v4 })));
  ul.append(el('li', {}, l.server_v6 ? t('line_v6', { ip: l.server_v6 }) : t('line_no_v6')));
}
function drawV6(s) {
  $('#v6-on').checked = !!s.ipv6_in;
  $('#v6-hint').textContent = s.server_v6 ? t('v6_hint', { ip: s.server_v6 }) : t('v6_none');
  $('#v6-on').disabled = !s.server_v6 && !s.ipv6_in;
}
$('#upnp-add').addEventListener('click', async () => {
  const b = $('#upnp-add'); b.disabled = true;
  try { const r = await api('upnp/add', {}); drawUpnp(r); toast(t('done')); }
  catch (e) { toast(e.message.includes('not_found') ? t('upnp_notfound') : e.message, true); } finally { b.disabled = false; }
});
$('#upnp-remove').addEventListener('click', async () => {
  try { const r = await api('upnp/remove', {}); drawUpnp(null); toast(t('upnp_removed', { n: r.removed })); }
  catch (e) { toast(e.message.includes('not_found') ? t('upnp_notfound') : e.message, true); }
});
$('#line-check').addEventListener('click', async () => {
  const b = $('#line-check'); b.disabled = true;
  try { drawLine(await api('linecheck', {})); } catch (e) { toast(e.message, true); } finally { b.disabled = false; }
});
$('#v6-on').addEventListener('change', async () => {
  try { await api('ipv6', { on: $('#v6-on').checked }); toast(t('done')); loadState(); }
  catch (e) { toast(e.message, true); $('#v6-on').checked = !$('#v6-on').checked; }
});
function renderPorts() {
  const s = STATE; if (!s || !s.vpn) return;
  const v = s.vpn, list = $('#ports-list'); list.textContent = '';
  $('#ports-to').textContent = t('ports_to', { ip: s.lan_ip || '-' });
  const add = (k, v2) => list.append(el('div', { class: 'k' }, k), el('div', { class: 'v' }, v2));
  if (v.mode === 'ikev2') add(t('p_ikev2'), 'UDP 500, UDP 4500');
  else if (v.l2tp || v.etherip) add(t('p_ipsec'), 'UDP 500, UDP 4500');
  if (v.openvpn) add(t('p_openvpn'), (v.openvpn_ports || '1194').split(',').map(p => 'UDP ' + p.trim()).join(', '));
  const lst = (s.listeners || []).slice().sort((a, b) => a - b);
  if (v.sstp) add(t('p_sstp'), lst.includes(443) ? 'TCP 443' : 'TCP ' + (lst[0] || 443));
  if (lst.length) add(t('p_softether'), lst.map(p => 'TCP ' + p).join(', '));
  if (s.cert && s.cert.mode === 'letsencrypt' && s.le_challenge === 'http') add(t('p_le'), 'TCP 80');
  if (s.web_allow === 'any') add(t('p_web'), 'TCP 9443');
  const notes = $('#ports-notes'); notes.textContent = '';
  for (const k of (s.web_allow === 'any' ? [] : ['pn_web']).concat(['pn_softether', 'pn_router_vpn', 'pn_hairpin'])) notes.append(el('li', {}, t(k)));
  drawUpnp(s.upnp); drawLine(s.linecheck); drawV6(s);
}
$('#vpn-psk-show').addEventListener('click', async () => {
  const v = await dialog(t('psk_show'), [{ text: t('psk_ask') }, { name: 'password', label: t('admin_password'), type: 'password', ac: 'current-password' }]);
  if (!v) return;
  try { const r = await api('psk', { password: v.password }); await dialog(t('vpn_psk'), [{ text: t('psk_is', { k: r.psk }) }]); }
  catch (e) { toast(e.message, true); }
});
$('#vpn-save').addEventListener('click', async () => {
  // この画面を VPN の中から開いていて、その方式を止める切り替えなら、はっきり知らせる
  const via = STATE.client_via, cut = VPN_SEL !== STATE.vpn.mode &&
    ((via === 'ikev2' && VPN_SEL === 'ipsec') || (via === 'softether' && VPN_SEL === 'ikev2'));
  if (!await confirmBox(t(cut ? 'vpn_cut_' + via : 'vpn_confirm'))) return;
  const btn = $('#vpn-save'); btn.disabled = true;
  const body = { mode: VPN_SEL, l2tp: $('#vpn-l2tp').checked, etherip: $('#vpn-etherip').checked,
    l2tp_hub: $('#vpn-hub').value, openvpn: $('#vpn-openvpn').checked, openvpn_ports: $('#vpn-ovports').value,
    sstp: $('#vpn-sstp').checked };
  if ($('#vpn-psk').value) {
    body.psk = $('#vpn-psk').value;
    // 短いキーは止めずに、知らせるだけ(前の環境の「vpn」などをそのまま使えるように)
    if (body.psk.length < 8 && !await confirmBox(t('psk_short'))) { btn.disabled = false; return; }
  }
  try { await api('vpn', body); toast(t('done')); VPN_SEL = null; await loadState(); renderVpn(); checkNotice(); }
  catch (e) { toast(e.message, true); } finally { btn.disabled = false; }
});

// ---------- Web 画面以外から変えられたときの知らせ(どの画面でも出す) ----------
function fmtVal(item, v) {
  if (typeof v === 'boolean') return item === 'ikev2' ? (v ? t('v_running') : t('v_stopped')) : (v ? t('v_on') : t('v_off'));
  return v === '' || v === null || v === undefined ? '-' : String(v);
}
function drawNotice(vpn) {
  const bar = $('#guard-note'), items = $('#guard-items');
  const n = vpn && vpn.notice, err = vpn && vpn.error;
  items.textContent = '';
  if (n && (n.items || []).length) {
    $('#guard-title').textContent = t('guard_title', { t: fmtDate(n.time) });
    for (const c of n.items) {
      if (c.item === 'psk') { items.append(el('li', {}, t('guard_psk_changed'))); continue; }
      if (c.item === 'ikev2') { items.append(el('li', {}, t('g_ikev2') + ': ' + t('v_running') + ' → ' + t('v_stopped'))); continue; }
      items.append(el('li', {}, t('g_' + c.item) + ': ' + fmtVal(c.item, c.found) + ' → ' + fmtVal(c.item, c.restored)));
    }
    $('#guard-ack').classList.remove('hidden');
  } else if (err) {
    $('#guard-title').textContent = t(err.reason === 'auth' ? 'guard_err_auth' : 'guard_err_connect');
    $('#guard-ack').classList.add('hidden');
  }
  const on = AUTHED && !!((n && (n.items || []).length) || err);
  bar.classList.toggle('hidden', !on);
}
async function checkNotice() {
  if (!AUTHED) return drawNotice(null);
  try { const j = await api('notice'); drawNotice(j.vpn); } catch (e) { /* */ }
}
$('#guard-ack').addEventListener('click', async () => {
  try { await api('vpn/ack', {}); drawNotice(null); } catch (e) { toast(e.message, true); }
});

// ---------- SoftEther のダイナミック DNS ----------
let DDNS_SW = null;
function renderDdns(d) {
  const kv = $('#ddns-info'); kv.textContent = '';
  const add = (k, v) => { if (v) kv.append(el('div', { class: 'k' }, k), el('div', { class: 'v' }, v)); };
  if (d.disabled) add(t('ddns_name_now'), t('ddns_off_state'));
  else { add(t('ddns_name_now'), d.fqdn || '-'); add(t('ddns_ip'), d.ipv4); add(t('ddns_err'), d.error); }
  const on = !d.disabled;
  if (!DDNS_SW) {
    DDNS_SW = seesaw(['on', t('ddns_use')], ['off', t('ddns_nouse')], on ? 'on' : 'off', async v => {
      const want = v === 'on';
      if (!await confirmBox(t(want ? 'ddns_confirm_on' : 'ddns_confirm_off'))) { DDNS_SW.set(want ? 'off' : 'on', true); return; }
      try { await api('ddns/' + (want ? 'enable' : 'disable'), {}); toast(t('done')); loadState(); }
      catch (e) { toast(e.message, true); DDNS_SW.set(want ? 'off' : 'on', true); }
    });
    $('#ddns-sw').append(DDNS_SW.el);
  }
  DDNS_SW.set(on ? 'on' : 'off', true);
  $('#ddns-sw').classList.toggle('hidden', !d.can_toggle);
  $('#ddns-no-toggle').classList.toggle('hidden', !!d.can_toggle || d.can_toggle === undefined);
  $('#ddns-rename').classList.toggle('hidden', !!d.disabled);
  if (document.activeElement !== $('#ddns-name')) $('#ddns-name').value = d.hostname || '';
}
$('#ddns-rename-btn').addEventListener('click', async () => {
  try { await api('ddns/rename', { name: $('#ddns-name').value }); toast(t('done')); loadState(); }
  catch (e) {
    if (e.data && e.data.error === 'need_new_ca') {
      if (await confirmBox(t('need_new_ca'))) { try { await api('ddns/rename', { name: $('#ddns-name').value, recreate_ca: true }); toast(t('done')); loadState(); } catch (e2) { toast(e2.message, true); } }
      return;
    }
    toast(e.message, true);
  }
});

// ---------- 更新 ----------
function renderUpdate(s) {
  const l = s.latest ? t('upd_latest', { v: s.latest }) : t('upd_unknown');
  $('#upd-state').textContent = t('upd_state', { v: s.version, l }) + (s.latest && cmpVer(s.latest, s.version) <= 0 ? ' — ' + t('upd_is_latest') : '');
}
$('#upd-check').addEventListener('click', async () => {
  try { const j = await api('update/check'); STATE.latest = j.latest; renderUpdate(STATE); renderStatus(); }
  catch (e) { toast(e.message, true); }
});
$('#upd-run').addEventListener('click', () => runUpdate(STATE && STATE.latest));
async function runUpdate(latest) {
  const newer = latest && STATE && cmpVer(latest, STATE.version) > 0;
  if (!await confirmBox(newer ? t('upd_confirm', { v: latest }) : t('upd_confirm_same'))) return;
  const from = STATE ? STATE.version : '';
  try { await api('update', {}); } catch (e) { toast(e.message, true); return; }
  $('#upd').classList.remove('hidden'); $('#upd-close').classList.add('hidden');
  $('#upd-msg').textContent = t('upd_running'); $('#upd-log').textContent = '';
  const started = Date.now();
  let seenDown = false;
  for (;;) {
    await new Promise(r => setTimeout(r, 2500));
    let j = null;
    try {
      const r = await fetch('api/update', { credentials: 'same-origin' });
      if (r.ok) j = await r.json();
    } catch (e) { seenDown = true; }
    if (!j) { $('#upd-msg').textContent = t('upd_restarting'); if (Date.now() - started > 20 * 60000) break; continue; }
    $('#upd-log').textContent = j.log || ''; $('#upd-log').scrollTop = $('#upd-log').scrollHeight;
    if (!j.running && j.result) {
      if (j.result.exit === 0) {
        $('#upd-msg').textContent = t('upd_done', { v: j.result.to || j.version });
        // 新しい画面を読み込み直す
        setTimeout(() => location.reload(), 2500);
      } else $('#upd-msg').textContent = t('upd_failed');
      break;
    }
    if (!j.running && !j.result && (seenDown || Date.now() - started > 60000) && j.version !== from) {
      $('#upd-msg').textContent = t('upd_done', { v: j.version }); setTimeout(() => location.reload(), 2500); break;
    }
  }
  $('#upd-close').classList.remove('hidden');
}
$('#upd-close').addEventListener('click', () => { $('#upd').classList.add('hidden'); loadState(); });

// ---------- ターミナル(上級者向け。SSH と同じように使える) ----------
let XT = null, XFIT = null, WS = null;
function loadScript(src) {
  return new Promise((ok, ng) => { const sc = document.createElement('script'); sc.src = src; sc.onload = ok; sc.onerror = ng; document.head.append(sc); });
}
async function ensureXterm() {
  if (XT) return;
  if (!window.Terminal) { await loadScript('vendor/xterm.js'); await loadScript('vendor/addon-fit.js'); }
  XT = new window.Terminal({ cursorBlink: true, fontSize: 14, scrollback: 5000, convertEol: false,
    fontFamily: '"Cascadia Mono", "Consolas", "Menlo", "DejaVu Sans Mono", "Noto Sans Mono CJK JP", monospace',
    theme: { background: '#06101c', foreground: '#e6f1ff', cursor: '#8fdcff', selectionBackground: 'rgba(143,220,255,.35)' } });
  XFIT = new window.FitAddon.FitAddon();
  XT.loadAddon(XFIT);
  XT.open($('#term-screen'));
  XT.onData(d => { if (WS && WS.readyState === 1) WS.send(JSON.stringify({ i: d })); });
  // コピー・貼り付け: Ctrl+Shift+C / Ctrl+Shift+V(Mac は ⌘C / ⌘V)。
  // Ctrl+C は、文字を選んでいるときはコピー、選んでいないときはふつうどおり中断(^C)。Ctrl+V は貼り付け。
  XT.attachCustomKeyEventHandler(ev => {
    if (ev.type !== 'keydown') return true;
    const k = ev.key.toLowerCase(), mod = IS_MAC ? ev.metaKey : ev.ctrlKey;
    if (!mod || ev.altKey) return true;
    if (k === 'c' && (ev.shiftKey || IS_MAC || XT.hasSelection())) { ev.preventDefault(); termCopy(); return false; }
    if (k === 'v') return false;   // ブラウザの貼り付け(paste)に任せる。下の paste で受け取る
    if (k === 'a' && IS_MAC) { XT.selectAll(); return false; }
    return true;
  });
  // 貼り付け(キー・右クリック・ブラウザのメニュー)は、ここでまとめて受け取る。複数行なら確かめる
  $('#term-screen').addEventListener('paste', ev => {
    ev.preventDefault(); ev.stopPropagation();
    termPasteText((ev.clipboardData || window.clipboardData).getData('text'));
  }, true);
  $('#term-screen').addEventListener('contextmenu', ev => {
    ev.preventDefault();
    const m = $('#term-menu');
    m.classList.remove('hidden');
    m.style.left = Math.min(ev.clientX, innerWidth - m.offsetWidth - 8) + 'px';
    m.style.top = Math.min(ev.clientY, innerHeight - m.offsetHeight - 8) + 'px';
    m.querySelector('[data-act="copy"]').disabled = !XT.hasSelection();
  });
  XT.onResize(sz => { if (WS && WS.readyState === 1) WS.send(JSON.stringify({ r: [sz.cols, sz.rows] })); });
  window.addEventListener('resize', () => { if (TAB === 'term' && XFIT) try { XFIT.fit(); } catch (e) { /* */ } });
}
async function termConnect() {
  try { await ensureXterm(); } catch (e) { toast(t('term_failed'), true); return; }
  if (WS) { try { WS.close(); } catch (e) { /* */ } WS = null; }
  try { XFIT.fit(); } catch (e) { /* */ }
  XT.reset();
  $('#term-state').textContent = t('term_connecting');
  const ws = new WebSocket('wss://' + location.host + '/api/term/ws?c=' + XT.cols + '&r=' + XT.rows);
  ws.binaryType = 'arraybuffer';
  WS = ws;
  ws.onopen = () => { $('#term-state').textContent = t('term_connected'); XT.focus(); };
  ws.onmessage = ev => { XT.write(typeof ev.data === 'string' ? ev.data : new Uint8Array(ev.data)); };
  ws.onclose = () => { if (WS === ws) { WS = null; $('#term-state').textContent = t('term_closed'); } };
  ws.onerror = () => { $('#term-state').textContent = t('term_failed'); };
}
$('#term-reconnect').addEventListener('click', () => termConnect());
const IS_MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch (e) { /* 下の方法で */ }
  const ta = el('textarea', { style: 'position:fixed;left:-9999px;top:0' }); ta.value = text;
  document.body.append(ta); ta.select();
  let ok = false; try { ok = document.execCommand('copy'); } catch (e) { /* */ }
  ta.remove(); return ok;
}
async function termCopy() {
  if (!XT || !XT.hasSelection()) { toast(t('term_nosel')); return; }
  const ok = await copyText(XT.getSelection());
  toast(ok ? t('copied') : t('term_copy_ng'), !ok);
  XT.clearSelection(); XT.focus();
}
async function termPasteText(text) {
  if (!text || !WS || WS.readyState !== 1) return;
  text = text.replace(/\r\n/g, '\n');
  const lines = text.replace(/\n$/, '').split('\n').length;
  if (lines > 1 && !await confirmBox(t('term_paste_multi', { n: lines }))) { XT.focus(); return; }
  XT.paste(text); XT.focus();
}
async function termPaste() {
  let text = null;
  try { text = await navigator.clipboard.readText(); } catch (e) { /* ブラウザが許さないとき */ }
  if (text === null) {
    // クリップボードを読めないときは、貼り付ける欄を出す
    const v = await dialog(t('term_paste'), [{ text: t('term_paste_here', { k: IS_MAC ? '⌘V' : 'Ctrl+V' }) }, { name: 'p', label: '', type: 'textarea' }], t('term_paste'));
    if (!v) { XT && XT.focus(); return; }
    text = v.p;
  }
  termPasteText(text);
}
$('#term-copy').addEventListener('click', termCopy);
$('#term-paste').addEventListener('click', termPaste);
$('#term-menu').addEventListener('click', ev => {
  const b = ev.target.closest('button'); if (!b) return;
  $('#term-menu').classList.add('hidden');
  if (b.dataset.act === 'copy') termCopy();
  else if (b.dataset.act === 'paste') termPaste();
  else if (XT) { XT.selectAll(); XT.focus(); }
});
document.addEventListener('click', ev => { if (!ev.target.closest('#term-menu')) $('#term-menu').classList.add('hidden'); });
document.addEventListener('keydown', ev => { if (ev.key === 'Escape') $('#term-menu').classList.add('hidden'); });
$('#term-lock-btn').addEventListener('click', async () => {
  try { await api('term/lock', {}); } catch (e) { /* */ }
  if (WS) { try { WS.close(); } catch (e) { /* */ } WS = null; }
  $('#term-state').textContent = t('term_closed');
});

// ---------- コピーのボタン ----------
document.addEventListener('click', async ev => {
  const b = ev.target.closest('[data-copy]'); if (!b) return;
  const text = $('#' + b.dataset.copy).textContent;
  try { await navigator.clipboard.writeText(text); toast(t('copied')); }
  catch (e) {
    // 証明書の警告を越えて開いた画面などでクリップボードが使えないときは、文字を選んでおく
    const r = document.createRange(); r.selectNodeContents($('#' + b.dataset.copy));
    const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
  }
});

// ---------- ブラウザでの初期設定 ----------
let SU = { mode: 'new', info: null, probed: false, cert: 'ownca', sw: null };
function showSetup(mode) {
  SU.mode = mode || 'new';
  $('#login').classList.add('hidden'); $('#app').classList.add('hidden'); $('#setup').classList.remove('hidden');
  setTimeout(() => $('#su-code').focus(), 50);
}
async function setupApi(path, body) {
  const opt = { credentials: 'same-origin', headers: {} };
  if (body !== undefined) { opt.method = 'POST'; opt.headers['Content-Type'] = 'application/json'; opt.headers['X-VFSE'] = '1'; opt.body = JSON.stringify(body); }
  const r = await fetch('api/setup/' + path, opt);
  let j = null; try { j = await r.json(); } catch (e) { /* */ }
  if (!r.ok) { const e = new Error(errText(j)); e.data = j; e.status = r.status; throw e; }
  return j;
}
$('#su-code-form').addEventListener('submit', async ev => {
  ev.preventDefault();
  try {
    await setupApi('code', { code: $('#su-code').value });
    SU.info = await setupApi('info');
    fillSetupForm();
  } catch (e) { $('#su-code-err').textContent = e.message; }
});
function fillSetupForm() {
  const i = SU.info;
  $('#su-code-form').classList.add('hidden'); $('#su-form').classList.remove('hidden');
  $('#su-add').classList.toggle('hidden', i.mode !== 'add'); $('#su-new').classList.toggle('hidden', i.mode !== 'new');
  // SoftEther VPN にすでに管理パスワードがある(取り外して入れ直したときなど)ときは、いまのパスワードを聞く
  const keep = i.mode === 'new' && !!i.has_password;
  $('#su-pw-hint').dataset.t = keep ? 'su_pw_hint_keep' : 'su_pw_hint';
  $('#su-pw-label').dataset.t = keep ? 'su_pw_current' : 'pw_new';
  $('#su-pw-hint').textContent = t($('#su-pw-hint').dataset.t); $('#su-pw-label').textContent = t($('#su-pw-label').dataset.t);
  $('#su-pw').autocomplete = keep ? 'current-password' : 'new-password';
  $('#su-pw2-l').classList.toggle('hidden', keep);
  $('#su-ranges-new').classList.toggle('hidden', i.mode !== 'new'); $('#su-ranges-add').classList.toggle('hidden', i.mode !== 'add');
  $('#su-tap').value = (i.suggest || [])[0] || '10.210.0.0/24';
  $('#su-pool').value = (i.suggest || [])[1] || '10.211.0.0/24';
  $('#su-pool2').value = (i.suggest || [])[0] || '10.211.0.0/24';
  $('#su-pstart').value = (i.lan_suggest || [])[0] || ''; $('#su-pend').value = (i.lan_suggest || [])[1] || '';
  $('#su-dns').value = (i.dhcp_dns || []).join(', ');
  if (!SU.sw) {
    SU.sw = seesaw(['ownca', t('ownca')], ['letsencrypt', "Let's Encrypt"], 'ownca', v => { SU.cert = v; drawSetup(); });
    $('#su-cert-sw').append(SU.sw.el);
  }
  drawSetup();
}
function drawSetup() {
  const ip = /^[0-9.]+$/.test($('#su-fqdn').value.trim());
  $('#su-dd').classList.toggle('hidden', ip);
  ddDraw('su');
  const svc = $('#su-svc').value, dns01 = !ip && DD_DNS01.includes(svc);
  $('#su-le-dns-t').textContent = t('le_dns_of', { s: DD_LABEL[svc] });
  $('#su-le-dns-l').classList.toggle('hidden', !dns01);
  $('#su-le-http-note').classList.toggle('hidden', dns01);
  $('#su-le-http-note').textContent = t(SU.info && SU.info.mfs ? 'le_http_mfs' : 'le_http_only');
  if (ip && SU.cert !== 'ownca') { SU.cert = 'ownca'; SU.sw.set('ownca', true); }
  $('#su-le').classList.toggle('hidden', SU.cert !== 'letsencrypt');
  $('#su-lan-box').classList.toggle('hidden', !$('#su-lan').checked);
  $('#su-pool2-l').classList.toggle('hidden', $('#su-lan').checked);
}
['#su-lan'].forEach(x => $(x).addEventListener('change', drawSetup));
$('#su-fqdn').addEventListener('input', () => {
  const v = $('#su-fqdn').value.trim().toLowerCase();
  const [svc, pre] = ddGuess(v);
  if (svc && !$('#su-svc').dataset.touched) {
    $('#su-svc').value = svc;
    if (pre) $('#su-d2pre').value = pre;
  }
  drawSetup();
});
$('#su-probe').addEventListener('click', async () => {
  try {
    const r = await setupApi('probe', { admin_password: $('#su-oldpw').value });
    SU.probed = r;
    const sel = $('#su-hub'); sel.textContent = '';
    for (const h of r.hubs) sel.append(el('option', { value: h }, h));
    $('#su-hub-l').classList.remove('hidden');
    const draw = () => {
      const h = sel.value, ul = $('#su-explain'); ul.textContent = '';
      for (const line of (r.explain || {})[h] || []) ul.append(el('li', {}, line));
      $('#su-lan').checked = !!(r.bridged || {})[h]; drawSetup();
      if (!$('#su-fqdn').value && r.report && r.report.ddns) $('#su-fqdn').value = r.report.ddns;
    };
    sel.onchange = draw; draw();
  } catch (e) { toast(e.message, true); }
});
$('#su-form').addEventListener('submit', async ev => {
  ev.preventDefault();
  const i = SU.info, err = $('#su-err'); err.textContent = '';
  const a = { fqdn: $('#su-fqdn').value.trim().toLowerCase(), cert: SU.cert,
    dns: $('#su-dns').value, first_user: $('#su-user').value.trim(), first_password: $('#su-upw').value };
  const dd = ddRead('su');
  if (/^[0-9.]+$/.test(a.fqdn)) dd.service = 'none';
  const ddErr = ddCheck(dd, a.fqdn);
  if (ddErr) return (err.textContent = ddErr);
  Object.assign(a, { ddns_service: dd.service, mydns: dd.service === 'mydns', ddns_ipv6: dd.ipv6 });
  if (dd.service === 'mydns') Object.assign(a, { mydns_id: dd.mydns_id, mydns_password: dd.mydns_password });
  if (dd.service === 'duckdns') a.duckdns_token = dd.duckdns_token;
  if (dd.service === 'cloudflare') a.cloudflare_token = dd.cloudflare_token;
  if (dd.service === 'dyndns2') Object.assign(a, { dyndns2_server: dd.dyndns2_server, dyndns2_user: dd.dyndns2_user, dyndns2_password: dd.dyndns2_password });
  if (dd.service === 'url') Object.assign(a, { ddns_url: dd.url4, ddns_url6: dd.ipv6 ? dd.url6 : '' });
  if (a.cert === 'letsencrypt') { a.le_dns = $('#su-le-dns').checked && DD_DNS01.includes(dd.service); a.le_email = $('#su-le-email').value.trim(); }
  if (i.mode === 'new') {
    if (i.has_password) {
      if (!$('#su-pw').value) return (err.textContent = t('su_need_pw'));
    } else {
      if ($('#su-pw').value.length < 8) return (err.textContent = t('short_password'));
      if ($('#su-pw').value !== $('#su-pw2').value) return (err.textContent = t('pw_mismatch'));
    }
    Object.assign(a, { admin_password: $('#su-pw').value, hub: $('#su-hubname').value.trim() || 'VPN', tap_subnet: $('#su-tap').value.trim(), pool: $('#su-pool').value.trim() });
  } else {
    if (!SU.probed) return (err.textContent = t('su_need_probe'));
    Object.assign(a, { admin_password: $('#su-oldpw').value, hub: $('#su-hub').value, ike_lan: $('#su-lan').checked });
    if (a.ike_lan) Object.assign(a, { pool_start: $('#su-pstart').value.trim(), pool_end: $('#su-pend').value.trim() });
    else a.pool = $('#su-pool2').value.trim();
  }
  if (a.first_user && a.first_password.length < 8) return (err.textContent = t('short_password'));
  if (!a.first_user) { delete a.first_user; delete a.first_password; }
  try { await setupApi('run', { answers: a }); } catch (e) { err.textContent = e.message; return; }
  $('#su-form').classList.add('hidden'); $('#su-progress').classList.remove('hidden');
  $('#su-msg').textContent = t('su_running'); $('#su-done').classList.add('hidden'); $('#su-back').classList.add('hidden');
  $('#su-reload').classList.add('hidden'); $('#su-spin').classList.remove('hidden');
  const started = Date.now();
  let fails = 0;
  const tick = setInterval(() => { $('#su-elapsed').textContent = t('elapsed', { t: fmtElapsed(Date.now() - started) }); }, 1000);
  for (;;) {
    await new Promise(r => setTimeout(r, 2500));
    let j = null;
    try { const r = await fetch('api/setup/status', { credentials: 'same-origin' }); if (r.ok) j = await r.json(); } catch (e) { /* 入れ直し中 */ }
    if (!j) {
      // 返事がないまま 1 分たったら、何をすればよいかを出す(Web 画面の証明書が入れ替わったときなど)
      if (++fails >= 24) { $('#su-msg').textContent = t('lost_conn'); $('#su-reload').classList.remove('hidden'); }
      continue;
    }
    fails = 0; $('#su-reload').classList.add('hidden');
    $('#su-log').textContent = j.log || ''; $('#su-log').scrollTop = $('#su-log').scrollHeight;
    if (j.result) {
      clearInterval(tick); $('#su-spin').classList.add('hidden');
      if (j.result.exit === 0) {
        $('#su-done').classList.remove('hidden');
        // 設定の最後に Web 画面の証明書が入れ替わるので、少し待ってから自動で読み込み直す
        let n = 15;
        const cd = setInterval(() => {
          $('#su-msg').textContent = t('su_ok') + ' ' + t('reload_in', { n });
          if (--n < 0) { clearInterval(cd); location.href = '/'; }
        }, 1000);
      } else { $('#su-msg').textContent = t('su_failed'); $('#su-back').classList.remove('hidden'); }
      break;
    }
  }
});
$('#su-reload').addEventListener('click', () => { location.href = '/'; });
$('#su-done').addEventListener('click', () => { location.href = '/'; });
$('#su-back').addEventListener('click', () => { $('#su-progress').classList.add('hidden'); $('#su-form').classList.remove('hidden'); });

// 上に浮かせた知らせの高さぶん、見出しを下げる
try {
  new ResizeObserver(() => document.body.style.setProperty('--bars-h', $('#topbars').offsetHeight + 'px')).observe($('#topbars'));
} catch (e) { /* 古いブラウザ */ }

// ---------- 起動 ----------
let timer;
function start() {
  $('#login').classList.add('hidden'); $('#app').classList.remove('hidden');
  if (location.hash === '#net') TAB = 'net';
  showTab(TAB);
  clearInterval(timer);
  timer = setInterval(() => { if (!document.hidden && TAB === 'status') loadState(); }, 15000);
  clearInterval(noticeTimer);
  checkNotice();
  noticeTimer = setInterval(() => { if (!document.hidden && TAB !== 'status') checkNotice(); }, 30000);
}
let noticeTimer;
(async () => {
  applyLang();
  try {
    const r = await fetch('api/session', { credentials: 'same-origin' });
    if (r.status === 403) { showLogin(t('forbidden_network')); return; }
    const j = await r.json();
    AUTHED = !!j.authed; setPending(j.net_pending_left);
    if (j.setup) { showSetup(j.setup_mode); return; }
    if (j.authed) start(); else showLogin();
  } catch (e) { showLogin(); }
})();
