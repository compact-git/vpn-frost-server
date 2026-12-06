#!/bin/bash
# VPN Frost SE のアンインストール
#   sudo /opt/vpn-frost-se/uninstall.sh          … VPN Frost SE を外す(設定・証明書は残す)
#   sudo /opt/vpn-frost-se/uninstall.sh --purge  … 設定・証明書も消す
# SoftEther VPN 本体とそのユーザーは消しません(Server Manager などで引き続き使えます)。
#
# Copyright (c) compact / MIT License
set -u
[[ $(id -u) -eq 0 ]] || { echo "root で実行してください / Run as root." >&2; exit 1; }

for u in vfse-wifi-watch.service vfse-web.service vfse-net.service vfse-dnsmasq.service vfse-sync.timer vfse-watchdog.timer vfse-mydns.timer \
         vfse-sync.service vfse-watchdog.service vfse-mydns.service; do
  systemctl disable --now "$u" >/dev/null 2>&1 || true
  rm -f "/etc/systemd/system/$u"
done
systemctl daemon-reload

rm -f /etc/swanctl/conf.d/vfse.conf /etc/swanctl/conf.d/vfse-secrets.conf \
      /etc/swanctl/x509/vfse-server.pem /etc/swanctl/x509ca/vfse-ca.pem /etc/swanctl/private/vfse-server.key \
      /etc/strongswan.d/charon/vfse.conf /etc/sysctl.d/90-vpn-frost-se.conf
swanctl --load-all --clear --noprompt >/dev/null 2>&1 || true
nft delete table inet vfse >/dev/null 2>&1 || true

rm -rf /opt/vpn-frost-se /usr/local/sbin/vfse /usr/local/sbin/vfse-wifi-watch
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
