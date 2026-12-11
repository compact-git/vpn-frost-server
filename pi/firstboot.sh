#!/bin/bash
# VPN Frost SE Pi キット: 初回起動の自動セットアップ
#   add-to-sd が SD カードの bootfs に置き、cloud-init(user-data の runcmd)から1回だけ動く。
#   1) ネットにつながるまで待つ(Wi-Fi の立て直しつき)
#   2) VPN Frost SE を答えファイルで導入する(アドレスは DHCP のまま。固定 IP はあとで Web UI の「ネットワーク」から)
#   3) 答えファイル(パスワード入り)を消す
# やり直すとき: sudo bash /boot/firmware/vfse/firstboot.sh
#
# Copyright (c) compact / MIT License
set -uo pipefail
BOOT=/boot/firmware/vfse
[[ -d "$BOOT" ]] || BOOT=/boot/vfse
ANS="$BOOT/answers.json"
NETCONF="$BOOT/network.env"
LOGDIR=/var/log/vpn-frost-se; LOG="$LOGDIR/firstboot.log"
STATE=/var/lib/vpn-frost-se
mkdir -p "$LOGDIR" "$STATE"
exec > >(tee -a "$LOG") 2>&1

say() {
  local line="$(date '+%F %T') [VPN Frost SE] $*"
  echo "$line"
  # モニターがつながっていれば画面にも出す
  [[ -w /dev/tty1 ]] && echo "$line" >/dev/tty1 2>/dev/null || true
}

[[ -f "$STATE/firstboot.done" && "${1:-}" != "--force" ]] && { say "初回セットアップは完了済みです(やり直すときは --force)"; exit 0; }
[[ -f "$ANS" ]] || { say "答えファイルがありません: $ANS"; exit 1; }

# shellcheck disable=SC1090
WIFI_FIX=0
[[ -f "$NETCONF" ]] && . "$NETCONF"

# ---------- Wi-Fi の部品の設定(SD 作成時に選んだとき) ----------
rejects() { journalctl -b -u wpa_supplicant --no-pager 2>/dev/null | grep -c 'ASSOC-REJECT bssid=00:00:00:00:00:00 status_code=16'; }
brcm_fix() {
  grep -qs 'feature_disable=0x82000' /etc/modprobe.d/*.conf && return 1
  lsmod | grep -q '^brcmfmac' || return 1
  printf '# vpn-frost-se: Wi-Fi の部品が認証の途中で時間切れになる症状(status_code=16)の対策\noptions brcmfmac roamoff=1 feature_disable=0x82000\n' \
    >/etc/modprobe.d/vfse-brcmfmac.conf
  local vend; vend=$(lsmod | awk '$1 ~ /^brcmfmac_(cyw|bca|wcc)$/ {print $1}')
  # shellcheck disable=SC2086
  modprobe -r $vend brcmfmac 2>&1 && sleep 2 && modprobe brcmfmac 2>&1
  say "Wi-Fi の部品の設定を入れて、読み込み直しました"
  sleep 15
  return 0
}
if [[ "$WIFI_FIX" == 1 ]]; then brcm_fix || true; fi

# ---------- ネットにつながるまで待つ ----------
online() { curl -fsS -m 8 -o /dev/null https://github.com 2>/dev/null; }
wifi_con() { nmcli -t -f NAME,TYPE con show 2>/dev/null | awk -F: '$2 ~ /wireless/ {print $1; exit}'; }
say "ネットにつながるのを待っています"
start=$(date +%s); last_kick=$start
until online; do
  now=$(date +%s); waited=$((now - start))
  if (( waited > 1800 )); then
    say "30 分待ってもネットにつながりませんでした。LAN ケーブルをつなぐか、Wi-Fi の設定を確かめてから、電源を入れ直してください"
    exit 1
  fi
  c=$(wifi_con)
  if [[ -n "$c" ]] && ! nmcli -t -f DEVICE,STATE dev | grep -q '^wlan0:connected'; then
    # 部品の時間切れが続いていれば、部品の設定を入れる(SD 作成時に選ばなかったときも)
    if (( $(rejects) >= 3 )); then brcm_fix || true; fi
    # NetworkManager は失敗が続くと自動の接続をやめるので、約 2 分ごとにつなぎ直す
    if (( now - last_kick >= 120 )); then
      say "Wi-Fi につなぎ直します($c。待ち ${waited} 秒、部品の時間切れ $(rejects) 回)"
      nmcli con reload >/dev/null 2>&1 || true
      timeout 60 nmcli con up "$c" >/dev/null 2>&1 || true
      last_kick=$(date +%s)
    fi
  fi
  sleep 10
done
say "ネットにつながりました($(( $(date +%s) - start )) 秒)"

# ---------- VPN Frost SE の導入 ----------
say "VPN Frost SE を導入しています(SoftEther のビルドを含め、Pi 5 で約 10 分、Pi 4 で約 20 分)"
cp "$ANS" "$STATE/answers.json"; chmod 600 "$STATE/answers.json"
URL="https://raw.githubusercontent.com/compact-git/vpn-frost-server/main/install.sh"
ok=0
for try in 1 2 3; do
  if curl -fsSL "$URL" -o /tmp/vfse-install.sh && VFSE_ANSWERS="$STATE/answers.json" bash /tmp/vfse-install.sh </dev/null; then
    ok=1; break
  fi
  say "導入に失敗しました(${try} 回目)。1 分後にもう一度試します"
  sleep 60
done

# 答えファイル(パスワード入り)を消す
shred -u "$STATE/answers.json" 2>/dev/null || rm -f "$STATE/answers.json"
if [[ $ok == 1 ]]; then
  shred -u "$ANS" 2>/dev/null || rm -f "$ANS"
  touch "$STATE/firstboot.done"
  ip4=$(hostname -I | awk '{print $1}')
  say "完了しました。PC のブラウザで https://${ip4}:9443/ を開いてください(ログインは SD 作成時に決めた Web 管理画面のパスワード)"
else
  say "導入できませんでした。記録: $LOG と /usr/local/src/vpn-frost-se/build.log。やり直すときは: sudo bash $BOOT/firstboot.sh"
  exit 1
fi
