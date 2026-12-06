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
    l2tp_on: 'SoftEther の L2TP/IPsec(または EtherIP)がオンです。IKEv2 と同じポートを使うため、IKEv2 がつながらなくなります。',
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
    cert_now: '現在の証明書', cert_mode: '方式', ownca: '自前CA', host: 'サーバー名', ca_key: 'CA の秘密鍵',
    present: 'このサーバーにあります', absent: '取り外し済み(自動更新できません)',
    cert_renew: '証明書を作り直す',
    cert_switch: '方式の切り替え',
    cert_switch_hint: '自前CA は端末に CA 証明書を一度入れる必要があります。Let\'s Encrypt は端末側の作業が要りませんが、取得に失敗することがあります。切り替えたあとは、端末の設定(特に CA 証明書)を見直してください。',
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
    softether: 'SoftEther エラー', internal: 'サーバーのエラー', login_again: 'もう一度ログインしてください'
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
    l2tp_on: 'SoftEther L2TP/IPsec (or EtherIP) is on. It uses the same ports as IKEv2, so IKEv2 cannot connect.',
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
    cert_now: 'Current certificate', cert_mode: 'Type', ownca: 'Own CA', host: 'Server name', ca_key: 'CA private key',
    present: 'On this server', absent: 'Removed (no automatic renewal)',
    cert_renew: 'Reissue certificate',
    cert_switch: 'Switch type',
    cert_switch_hint: 'Own CA requires installing the CA certificate on each device once. Let\'s Encrypt needs nothing on devices but issuance can fail. After switching, review device settings (especially the CA certificate).',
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
    softether: 'SoftEther error', internal: 'Server error', login_again: 'Please log in again'
  }
};

// ---------- 言語 ----------
function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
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
let toastTimer;
function toast(msg, err) {
  const b = $('#toast');
  b.textContent = msg; b.className = 'toast' + (err ? ' err' : '');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => b.classList.add('hidden'), 3500);
}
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
    start();
  } catch (e) { $('#login-err').textContent = e.message; }
});
$('#logout').addEventListener('click', async () => { try { await api('logout', {}); } catch (e) { /* */ } showLogin(); });
document.querySelectorAll('.lang-btn').forEach(b => b.addEventListener('click', () => {
  LANG = LANG === 'ja' ? 'en' : 'ja'; store('vfse-lang', LANG); applyLang(); if (STATE) renderAll();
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
  if (name === 'status' || name === 'cert' || name === 'settings') loadState();
}

// ---------- 状態 ----------
let STATE = null;
async function loadState() {
  try { STATE = await api('state'); renderAll(); } catch (e) { if (e.message !== 'login') toast(e.message, true); }
}
function renderAll() { renderStatus(); renderCert(); renderSettings(); }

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
  if (s.latest && s.latest !== s.version && cmpVer(s.latest, s.version) > 0) {
    up.textContent = '';
    up.append(el('p', {}, t('update_avail', { v: s.latest })),
      el('code', {}, 'curl -fsSL https://raw.githubusercontent.com/compact-git/vpn-frost-server/main/install.sh | sudo bash'));
    up.classList.remove('hidden');
  } else up.classList.add('hidden');
  $('#l2tp-note').classList.toggle('hidden', !(s.softether.l2tp || s.softether.etherip));

  const g = $('#status-cards'); g.textContent = '';
  const units = Object.keys(s.services);
  const sw = units.find(u => /strongswan/.test(u));
  const se = units.find(u => u !== sw && u !== 'vfse-web' && u !== 'vfse-dnsmasq');
  if (sw) g.append(svcTile(t('s_ikev2'), sw));
  if (se) g.append(svcTile(t('s_softether'), se));
  else g.append(tile(t('s_softether'), s.softether.ok ? t('running') : t('stopped'), 'build ' + (s.softether.build || '-'), s.softether.ok ? 'ok' : 'ng'));
  if (units.includes('vfse-dnsmasq')) g.append(svcTile(t('s_dhcp'), 'vfse-dnsmasq'));
  if (s.wifi && s.wifi.wlan) {
    const w = s.wifi;
    const sub = [w.ssid, t('wifi_rej', { n: w.rejects_boot }), w.fix ? t('wifi_fix') : '', w.watch === 'wiresx' ? t('wifi_by_wx') : ''].filter(Boolean).join(' / ');
    g.append(tile(t('wifi'), w.connected ? t('wifi_ok') : t('wifi_ng'), sub, w.connected ? (w.rejects_boot >= 3 && !w.fix ? 'wn' : 'ok') : 'ng'));
  }
  if (units.includes('vfse-wifi-watch')) g.append(svcTile(t('s_wifiwatch'), 'vfse-wifi-watch'));
  g.append(tile(t('ikev2_now'), String((s.ikev2 || []).length) + ' ' + t('devices'), s.fqdn, (s.ikev2 || []).length ? 'ok' : ''));
  const c = s.cert, warn = c.days_left !== null && c.days_left < 30;
  g.append(tile(t('cert'), c.mode === 'ownca' ? t('ownca') : "Let's Encrypt",
    c.days_left === null ? '-' : t('days_left', { d: c.days_left }) + ' (' + fmtDate(c.not_after) + ')', warn ? 'ng' : 'ok'));
  const m = s.mydns;
  if (!m.enabled) g.append(tile(t('mydns'), t('mydns_off'), '', ''));
  else {
    const ok = m.status && m.status.ok;
    g.append(tile(t('mydns'), ok ? t('mydns_ok') : t('mydns_ng'), m.status ? t('mydns_last', { t: ago(m.status.time), ip: m.status.ip || '-' }) : '', ok ? 'ok' : 'ng'));
  }
  const sy = s.sync || {};
  g.append(tile(t('sync'), t('sync_users', { n: sy.users === undefined ? '-' : sy.users }), ago(sy.time), sy.time ? 'ok' : 'wn',
    el('div', { class: 'row left' }, el('button', { class: 'ghost small', onclick: async () => {
      try { await api('sync', {}); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); }
    } }, t('sync_now')))));

  const ev = $('#events'); ev.textContent = '';
  if (!(s.events || []).length) ev.append(el('li', { class: 'empty' }, t('no_events')));
  for (const e of s.events || []) ev.append(el('li', {}, el('span', {}, e.event), el('span', { class: 'sub' }, fmtDate(e.time))));
}
function cmpVer(a, b) {
  const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number);
  for (let i = 0; i < 3; i++) { if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0); }
  return 0;
}
$('#l2tp-off').addEventListener('click', async () => {
  try { await api('l2tp', {}); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); }
});

// ---------- ユーザー ----------
const OSES = ['ios', 'mac', 'windows', 'android', 'linux'];
async function loadUsers() {
  let d;
  try { d = await api('users'); } catch (e) { if (e.message !== 'login') toast(e.message, true); return; }
  $('#hub-name').textContent = d.hub;
  const box = $('#users'); box.textContent = '';
  if (!d.users.length) box.append(el('p', { class: 'sub' }, t('no_users')));
  for (const u of d.users) {
    const badge = u.ikev2 ? el('span', { class: 'pill ok' }, t('ikev2_ok')) :
      el('span', { class: 'pill ng', title: t('r_' + u.reason) }, t('ikev2_ng'));
    const sub = [u.realname, u.note].filter(Boolean).join(' / ');
    const dl = el('div', { class: 'dl' });
    for (const o of OSES) {
      dl.append(el('a', { class: 'ghost small btn', href: 'api/profile/' + encodeURIComponent(u.name) + '/' + o + (LANG === 'en' ? '?lang=en' : ''), download: true }, t('os_' + o)));
    }
    box.append(el('div', { class: 'user' },
      el('div', { class: 'who' }, el('b', {}, u.name), ' ', badge,
        el('div', { class: 'sub' }, sub || ' '),
        !u.ikev2 && u.reason ? el('div', { class: 'sub' }, t('r_' + u.reason)) : null),
      el('div', { class: 'acts' },
        el('button', { class: 'ghost small', onclick: () => changePw(u.name) }, t('change_pw')),
        el('button', { class: 'ghost small', onclick: () => editUser(u) }, t('edit')),
        el('button', { class: 'ghost small danger', onclick: () => delUser(u.name) }, t('del'))),
      u.ikev2 ? dl : null));
  }
  if (d.users.some(u => u.ikev2)) box.append(el('p', { class: 'hint' }, t('dl_hint')));
}
$('#user-add-btn').addEventListener('click', async () => {
  const v = await dialog(t('add_user'), [
    { name: 'name', label: t('user_name'), ac: 'off' },
    { name: 'password', label: t('password'), type: 'password', ac: 'new-password' },
    { name: 'password2', label: t('password_again'), type: 'password', ac: 'new-password' },
    { name: 'realname', label: t('realname') }, { name: 'note', label: t('note') }]);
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
    { name: 'realname', label: t('realname'), value: u.realname }, { name: 'note', label: t('note'), value: u.note }]);
  if (!v) return;
  try { await api('users/' + encodeURIComponent(u.name) + '/update', v); toast(t('saved')); loadUsers(); } catch (e) { toast(e.message, true); }
}
async function delUser(name) {
  if (!await confirmBox(t('confirm_del', { u: name }))) return;
  try { await api('users/' + encodeURIComponent(name) + '/delete', {}); toast(t('done')); loadUsers(); } catch (e) { toast(e.message, true); }
}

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
let certSel = null;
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
  document.querySelectorAll('#cert-mode button').forEach(b => b.classList.toggle('on', b.dataset.mode === certSel));
  $('#le-opts').classList.toggle('hidden', certSel !== 'letsencrypt');
  $('#le-challenge').value = s.le_challenge || 'mydns';
  if (!$('#le-email').value) $('#le-email').value = s.le_email || '';
  $('#cakey-state').textContent = c.ca_key_present ? t('present') : t('absent');
  $('#cakey-dl').classList.toggle('hidden', !c.ca_key_present);
  $('#cakey-rm').classList.toggle('hidden', !c.ca_key_present);
  $('#cakey-import').classList.toggle('hidden', c.ca_key_present);
}
document.querySelectorAll('#cert-mode button').forEach(b => b.addEventListener('click', () => { certSel = b.dataset.mode; renderCert(); }));
$('#cert-apply').addEventListener('click', async () => {
  if (!await confirmBox(t('confirm_switch'))) return;
  const btn = $('#cert-apply'); btn.disabled = true;
  try {
    await api('cert/mode', { mode: certSel, challenge: $('#le-challenge').value, email: $('#le-email').value });
    toast(t('done')); loadState();
  } catch (e) { toast(e.message, true); } finally { btn.disabled = false; }
});
$('#cert-renew').addEventListener('click', async () => {
  const btn = $('#cert-renew'); btn.disabled = true;
  try { await api('cert/renew', {}); toast(t('done')); loadState(); } catch (e) { toast(e.message, true); } finally { btn.disabled = false; }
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

// ---------- 設定 ----------
function renderSettings() {
  const s = STATE; if (!s) return;
  const m = s.mydns;
  $('#md-en').checked = !!m.enabled;
  if (document.activeElement !== $('#md-id')) $('#md-id').value = m.master_id || '';
  $('#md-v6').checked = !!m.ipv6;
  $('#md-state').textContent = m.status ? t('mydns_last', { t: fmtDate(m.status.time), ip: m.status.ip || '-' }) + ' — ' + (m.status.ok ? 'OK' : 'NG') : '';
  if (document.activeElement !== $('#dns')) $('#dns').value = (s.dns || []).join(', ');
  $('#web-allow').value = s.web_allow || 'private';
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
  try {
    await api('settings', { mydns: { enabled: $('#md-en').checked, master_id: $('#md-id').value, password: $('#md-pw').value, ipv6: $('#md-v6').checked } });
    $('#md-pw').value = ''; toast(t('saved')); loadState();
  } catch (e) { toast(e.message, true); }
});
$('#md-now').addEventListener('click', async () => {
  try { const r = await api('mydns', {}); toast(r.status && r.status.ok ? t('done') : t('mydns_ng'), !(r.status && r.status.ok)); loadState(); } catch (e) { toast(e.message, true); }
});
$('#set-save').addEventListener('click', async () => {
  try { await api('settings', { dns: $('#dns').value, web_allow: $('#web-allow').value }); toast(t('saved')); loadState(); } catch (e) { toast(e.message, true); }
});

// ---------- 起動 ----------
let timer;
function start() {
  $('#login').classList.add('hidden'); $('#app').classList.remove('hidden');
  showTab(TAB);
  clearInterval(timer);
  timer = setInterval(() => { if (!document.hidden && TAB === 'status') loadState(); }, 15000);
}
(async () => {
  applyLang();
  try {
    const r = await fetch('api/session', { credentials: 'same-origin' });
    if (r.status === 403) { showLogin(t('forbidden_network')); return; }
    const j = await r.json();
    if (j.authed) start(); else showLogin();
  } catch (e) { showLogin(); }
})();
