#!/bin/bash
# VPN Frost SE のアンインストール
#   sudo /opt/vpn-frost-se/uninstall.sh          … VPN Frost SE を外す(設定・証明書は残す)
#   sudo /opt/vpn-frost-se/uninstall.sh --purge  … 設定・証明書も消す
# SoftEther VPN 本体とそのユーザーは消しません(Server Manager などで引き続き使えます)。
#
# Copyright (c) compact / MIT License
set -u
[[ $(id -u) -eq 0 ]] || { echo "root で実行してください / Run as root." >&2; exit 1; }

# Web 画面の「ターミナル」から動かしたとき: Web 画面を止めるとターミナルの回線が切れて、このスクリプトも止まってしまう。
# そのため、Web 画面の外(別のサービス)で動かし直す。ターミナルではパスワードでログインし直しているので、
# 自分の cgroup ではなく、親をたどって Web 画面のプロセスから動いているかを調べる
from_web_terminal() {
  local p=$$
  while [[ -n "$p" && "$p" -gt 1 ]]; do
    grep -qs "vfse-web" "/proc/$p/cgroup" && return 0
    p=$(awk '/^PPid:/{print $2}' "/proc/$p/status" 2>/dev/null)
  done
  return 1
}
if [[ -z "${VFSE_UNINSTALL_DETACHED:-}" ]] && from_web_terminal; then
  tmp=$(mktemp /var/tmp/vfse-uninstall.XXXXXX.sh)
  cp "$0" "$tmp" && chmod 700 "$tmp"
  systemctl reset-failed vfse-uninstall.service >/dev/null 2>&1 || true
  if ! systemd-run --unit=vfse-uninstall --collect --setenv=VFSE_UNINSTALL_DETACHED=1 /bin/bash "$tmp" "$@"; then
    echo "取り外しを始められませんでした。SSH で同じコマンドを実行してください。" >&2
    echo "Could not start the uninstall. Run the same command over SSH." >&2
    exit 1
  fi
  echo "取り外しを始めました。Web 画面はまもなく使えなくなります(このターミナルも切れます)。"
  echo "結果は SSH で次のコマンドで見られます: journalctl -u vfse-uninstall"
  echo "Uninstall started. The web UI will stop shortly."
  exit 0
fi
# 途中で回線(SSH など)が切れても、最後まで続ける
trap '' HUP

# ルーターに頼んだポート転送(UPnP)があれば、先に取り消す
/usr/local/sbin/vfse upnp remove >/dev/null 2>&1 || true

for u in vfse-wifi-watch.service vfse-web.service vfse-net.service vfse-dnsmasq.service vfse-sync.timer vfse-watchdog.timer vfse-mydns.timer \
         vfse-sync.service vfse-watchdog.service vfse-mydns.service; do
  systemctl disable --now "$u" >/dev/null 2>&1 || true
  rm -f "/etc/systemd/system/$u"
done
systemctl daemon-reload

rm -f /etc/swanctl/conf.d/vfse.conf /etc/swanctl/conf.d/vfse-secrets.conf \
      /etc/swanctl/x509/vfse-server.pem /etc/swanctl/x509ca/vfse-ca.pem /etc/swanctl/private/vfse-server.key \
      /etc/strongswan.d/charon/vfse.conf /etc/sysctl.d/90-vpn-frost-se.conf /etc/sysctl.d/91-vpn-frost-se-lan.conf
rm -f /etc/swanctl/x509ca/vfse-ca-*.pem /etc/swanctl/x509ca/vfse-le-*.pem
swanctl --load-all --clear --noprompt >/dev/null 2>&1 || true
nft delete table inet vfse >/dev/null 2>&1 || true

rm -rf /opt/vpn-frost-se /usr/local/sbin/vfse /usr/local/sbin/vfse-wifi-watch
REINSTALL='curl -fsSL https://raw.githubusercontent.com/compact-git/vpn-frost-server/main/install.sh | sudo bash'
if [[ "${1:-}" == "--purge" ]]; then
  rm -rf /etc/vpn-frost-se /var/lib/vpn-frost-se
  certbot delete --cert-name vfse --non-interactive >/dev/null 2>&1 || true
  # Wi-Fi の対策(部品の設定と省電力オフ)も外す。部品の設定は次の起動から元に戻る
  rm -f /etc/modprobe.d/vfse-brcmfmac.conf /etc/NetworkManager/conf.d/50-vfse-wifi-powersave.conf
  rm -rf /var/log/vpn-frost-se
  echo "設定と証明書も削除しました / Settings and certificates removed."
else
  echo "設定と証明書は /etc/vpn-frost-se と /var/lib/vpn-frost-se に残しています / Settings kept."
fi
echo "VPN Frost SE を外しました。SoftEther VPN はそのまま動いています / Removed. SoftEther VPN is untouched."
echo "もう一度入れるときは、次のコマンドを動かします / To install again:"
echo "  $REINSTALL"
