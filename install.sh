#!/bin/bash
# VPN Frost SE(VPN Frost Server)インストーラー
#   curl -fsSL https://raw.githubusercontent.com/compact-git/vpn-frost-server/main/install.sh | sudo bash
#
# - SoftEther がなければ新しく入れる(新規モード)、あれば IKEv2 を追加する(追加モード)
# - すでに VPN Frost SE が入っていれば、プログラムだけ新しくする(設定はそのまま)
#
# Copyright (c) compact / MIT License
set -euo pipefail

REPO="compact-git/vpn-frost-server"
KIT_REF="${VFSE_REF:-main}"
APP=/opt/vpn-frost-se
ETC=/etc/vpn-frost-se
SRC_DIR=/usr/local/src/vpn-frost-se
SE_DIR_DEFAULT=/usr/local/vpnserver

# 動作を確認した SoftEther VPN(安定版)
SE_REPO="https://github.com/SoftEtherVPN/SoftEtherVPN_Stable"
SE_TAG="v4.44-9807-rtm"
SE_COMMIT="ed17437af9719ac66acab30faa29e375d613c35f"
SE_MIRROR="softether-src-v4.44-9807-rtm.tar.xz"

c_ok=$'\e[32m'; c_ng=$'\e[31m'; c_dim=$'\e[2m'; c_end=$'\e[0m'
msg()  { echo "${c_ok}==>${c_end} $*"; }
warn() { echo "${c_ng}!!${c_end} $*" >&2; }
die()  { warn "$*"; exit 1; }
ask()  { local a; read -r -p "$1 " a </dev/tty || true; echo "$a"; }
# 答えファイル(VFSE_ANSWERS)があるときは質問しない(Pi キットの初回起動など、端末がないとき)
confirm() { [[ -n "${VFSE_ANSWERS:-}" ]] && return 0; local a; a=$(ask "$1 (Y/n)"); [[ -z "$a" || "$a" =~ ^[Yy] ]]; }

[[ $(id -u) -eq 0 ]] || die "root で実行してください(sudo を付けてください)/ Run as root."

# ---------- 環境の確認 ----------
. /etc/os-release
# OS の系統(パッケージの入れ方が違う)
case " $ID ${ID_LIKE:-} " in
  *" debian "*|*" ubuntu "*|*" raspbian "*) FAMILY=debian ;;
  *" fedora "*|*" rhel "*|*" centos "*|*" almalinux "*|*" rocky "*) FAMILY=redhat ;;
  *" arch "*) FAMILY=arch ;;
  *" suse "*|*" opensuse "*|*" sles "*) FAMILY=suse ;;
  *) die "対応していない OS です: $PRETTY_NAME(Debian / Ubuntu / Raspberry Pi OS / Fedora / AlmaLinux / Rocky Linux / Arch Linux / openSUSE が対象)" ;;
esac
pkg_refresh() {
  case $FAMILY in
    debian) apt-get update -qq ;;
    redhat) dnf -q makecache >/dev/null 2>&1 || true ;;
    arch)   pacman -Sy --noconfirm >/dev/null ;;
    suse)   zypper -n -q refresh >/dev/null 2>&1 || true ;;
  esac
}
pkg_install() {  # 入らなかったら 1 を返す
  case $FAMILY in
    debian) DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$@" >/dev/null ;;
    redhat) dnf install -y -q "$@" >/dev/null ;;
    arch)   pacman -S --noconfirm --needed -q "$@" >/dev/null ;;
    suse)   zypper -n -q install -y "$@" >/dev/null ;;
  esac
}
ARCH=$(uname -m)
case "$ARCH" in
  x86_64|aarch64) ;;
  armv7l|armv6l) warn "32bit の OS です。動作は確認していません / 32-bit OS is untested." ;;
  *) die "対応していない CPU です: $ARCH" ;;
esac
VIRT=$(systemd-detect-virt -c 2>/dev/null || true)
if [[ -n "$VIRT" && "$VIRT" != none && "${VFSE_FORCE:-}" != 1 ]]; then
  die "コンテナ($VIRT)では動きません。KVM 型の VPS か実機を使ってください / Containers are not supported."
fi
modprobe tun 2>/dev/null || true
[[ -e /dev/net/tun ]] || die "/dev/net/tun がありません(tap が使えません)"
msg "$PRETTY_NAME / $ARCH"

# ---------- 必要なパッケージ ----------
msg "パッケージを入れています / Installing packages ..."
export DEBIAN_FRONTEND=noninteractive
case $FAMILY in
  redhat)
    # AlmaLinux / Rocky Linux では、strongSwan と certbot は EPEL にある
    if [[ "$ID" != fedora ]]; then
      dnf install -y -q epel-release >/dev/null 2>&1 || true
      command -v crb >/dev/null && crb enable >/dev/null 2>&1 || true
    fi ;;
esac
pkg_refresh
case $FAMILY in
  debian) pkg_install python3 git curl ca-certificates openssl iproute2 nftables certbot ;;
  redhat) pkg_install python3 git curl ca-certificates openssl iproute nftables; pkg_install certbot || warn "certbot を入れられませんでした(Let's Encrypt は使えません)" ;;
  arch)   pkg_install python git curl ca-certificates openssl iproute2 nftables certbot ;;
  suse)   pkg_install python3 git curl ca-certificates openssl iproute2 nftables; pkg_install certbot || pkg_install python3-certbot || warn "certbot を入れられませんでした(Let's Encrypt は使えません)" ;;
esac

# ---------- キット本体を取得 ----------
HERE=$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)
if [[ -n "$HERE" && -f "$HERE/lib/vfse/cli.py" ]]; then
  KIT="$HERE"
else
  KIT=$(mktemp -d)
  trap 'rm -rf "$KIT"' EXIT
  msg "キットを取得しています / Fetching kit ($KIT_REF) ..."
  git clone -q --depth 1 --branch "$KIT_REF" --filter=blob:none --sparse "https://github.com/$REPO" "$KIT"
  git -C "$KIT" sparse-checkout set lib web systemd system
fi
# 最初に取得したこのスクリプトが古い(GitHub の raw はしばらくキャッシュされる)ときは、
# 取得したキットの中の install.sh に切り替えて、最初からやり直す
if [[ -z "${VFSE_REEXEC:-}" && -f "$KIT/install.sh" && "$KIT" != "$HERE" ]]; then
  trap - EXIT
  # 標準入力は curl から届いたスクリプトの残りなので、端末につなぎ直す(端末があるときだけ)
  if [[ -z "${VFSE_ANSWERS:-}" ]] && ( : </dev/tty ) 2>/dev/null; then
    VFSE_REEXEC=1 VFSE_KIT_TMP="$KIT" exec bash "$KIT/install.sh" "$@" </dev/tty
  fi
  VFSE_REEXEC=1 VFSE_KIT_TMP="$KIT" exec bash "$KIT/install.sh" "$@"
fi
if [[ -n "${VFSE_KIT_TMP:-}" ]]; then
  trap 'rm -rf "$VFSE_KIT_TMP"' EXIT
fi
VERSION=$(cat "$KIT/VERSION")

# Web 画面の「ターミナル」から動かしたとき: 更新の途中で Web 画面を入れ直すと、ターミナルの回線が切れて
# このスクリプトも止まってしまう。そのため Web 画面の外(別のサービス)で動かし、進み具合をここに表示する
from_web_terminal() {
  local p=$$
  while [[ -n "$p" && "$p" -gt 1 ]]; do
    grep -qs "vfse-web" "/proc/$p/cgroup" && return 0
    p=$(awk '/^PPid:/{print $2}' "/proc/$p/status" 2>/dev/null)
  done
  return 1
}
if [[ -z "${VFSE_INSTALL_DETACHED:-}" && -z "${VFSE_ANSWERS:-}" ]] && from_web_terminal; then
  [[ "${VFSE_CLI:-}" == 1 ]] && die "VFSE_CLI=1 は SSH で実行してください / Run VFSE_CLI=1 over SSH."
  run_kit=$(mktemp -d /var/tmp/vfse-kit.XXXXXX)
  cp -a "$KIT/." "$run_kit/"
  log=/var/log/vpn-frost-se/install.log
  mkdir -p /var/log/vpn-frost-se; : >"$log"
  envs=(--setenv=HOME=/root --setenv=VFSE_INSTALL_DETACHED=1 --setenv=VFSE_REEXEC=1 --setenv=VFSE_KIT_TMP="$run_kit")
  [[ -n "${VFSE_REF:-}" ]] && envs+=(--setenv=VFSE_REF="$VFSE_REF")
  [[ -n "${VFSE_PINNED:-}" ]] && envs+=(--setenv=VFSE_PINNED="$VFSE_PINNED")
  systemctl reset-failed vfse-install.service >/dev/null 2>&1 || true
  systemd-run --unit=vfse-install --collect "${envs[@]}" \
    --property=StandardOutput=append:"$log" --property=StandardError=append:"$log" \
    /bin/bash "$run_kit/install.sh" >/dev/null || die "導入を始められませんでした。SSH で実行してください / Could not start. Run over SSH."
  msg "Web 画面の外で導入を進めます。途中で Web 画面が入れ直されると、このターミナルは切れます"
  echo "   (切れても導入は続きます。結果は SSH で journalctl -u vfse-install か $log で見られます)"
  echo "   The install continues even if this terminal disconnects."
  trap '' HUP
  tail -n +1 -f "$log" & tp=$!
  while systemctl is-active -q vfse-install.service 2>/dev/null; do sleep 2; done
  sleep 1; kill "$tp" 2>/dev/null || true
  exit 0
fi
trap '' HUP

# ---------- strongSwan と dnsmasq ----------
# まず OS のパッケージから入れる。取れないとき(公開が終わった・版が消えた)や、VFSE_PINNED=1 のときは、
# 動作を確認した版の控え(mirror/debian-13)から入れる(Debian 13 の arm64 / amd64 のみ)
VPN_PKGS=(charon-systemd strongswan-swanctl strongswan-pki strongswan-libcharon libstrongswan libstrongswan-standard-plugins
          libcharon-extauth-plugins libcharon-extra-plugins libstrongswan-extra-plugins dnsmasq-base)
install_from_mirror() {
  local dist="" arch
  [[ "${ID:-}" == debian || "${ID:-}" == raspbian || " ${ID_LIKE:-} " == *" debian "* ]] && [[ "${VERSION_ID:-}" == 13 ]] && dist=debian-13
  arch=$(dpkg --print-architecture 2>/dev/null || true)
  [[ -n "$dist" && ( "$arch" == arm64 || "$arch" == amd64 ) ]] || return 1
  if [[ ! -d "$KIT/mirror/$dist/$arch" && -d "$KIT/.git" ]]; then
    git -C "$KIT" sparse-checkout add mirror >/dev/null 2>&1 || true
  fi
  [[ -d "$KIT/mirror/$dist/$arch" ]] || return 1
  (cd "$KIT/mirror/$dist" && sha256sum --quiet -c SHA256SUMS) \
    || die "控えのファイルが壊れています(SHA-256 不一致)/ Mirror checksum mismatch: mirror/$dist"
  msg "動作を確認した版の控えから入れます / Installing verified packages from mirror/$dist/$arch"
  apt-get install -y -qq --allow-downgrades "$KIT/mirror/$dist/$arch"/*.deb >/dev/null
}
if [[ $FAMILY != debian ]]; then
  # Debian 系以外: OS のパッケージから入れる(控えは Debian 13 用のみ)
  case $FAMILY in
    redhat) VPN_PKGS=(strongswan dnsmasq) ;;
    arch)   VPN_PKGS=(strongswan dnsmasq) ;;
    suse)   VPN_PKGS=(strongswan dnsmasq) ;;
  esac
  pkg_install "${VPN_PKGS[@]}" || die "strongSwan / dnsmasq を入れられませんでした / Could not install strongSwan."
elif [[ "${VFSE_PINNED:-}" == 1 ]]; then
  install_from_mirror || die "控えがこの OS に対応していません / No mirror for this OS."
elif ! apt-get install -y -qq "${VPN_PKGS[@]}" >/dev/null 2>&1; then
  warn "OS のパッケージから strongSwan を入れられませんでした / Could not install strongSwan from the OS."
  install_from_mirror || die "控えもこの OS に対応していません / No mirror for this OS."
fi
# 古い形式の strongSwan(ipsec.conf)が動いていると UDP 500/4500 が重なるので止める
if systemctl list-unit-files strongswan-starter.service >/dev/null 2>&1; then
  systemctl disable --now strongswan-starter.service >/dev/null 2>&1 || true
fi
ip xfrm state >/dev/null 2>&1 || die "カーネルの IPsec(xfrm)が使えません / Kernel IPsec (xfrm) is not available."
# 入った版を記録(動作確認の記録と、控えの版との照合に使う)
mkdir -p /var/lib/vpn-frost-se
case $FAMILY in
  debian) dpkg-query -W -f '${Package} ${Version} ${Architecture}\n' "${VPN_PKGS[@]}" ;;
  redhat|suse) rpm -q "${VPN_PKGS[@]}" ;;
  arch) pacman -Q "${VPN_PKGS[@]}" ;;
esac >/var/lib/vpn-frost-se/packages.txt 2>/dev/null || true

# 控え(mirror)から取り出す。公式から取れないときだけ使う
mirror_get() {  # $1 = ファイル名, $2 = 置き場所
  if [[ ! -f "$KIT/mirror/$1" ]]; then
    if [[ -d "$KIT/.git" ]]; then
      git -C "$KIT" sparse-checkout add mirror >/dev/null 2>&1 || true
    fi
  fi
  [[ -f "$KIT/mirror/$1" ]] || return 1
  local want got
  want=$(awk -v f="$1" '$2==f{print $1}' "$KIT/mirror/SHA256SUMS")
  got=$(sha256sum "$KIT/mirror/$1" | awk '{print $1}')
  [[ -n "$want" && "$want" == "$got" ]] || die "控えのファイルが壊れています(SHA-256 不一致)/ Mirror checksum mismatch: $1"
  cp "$KIT/mirror/$1" "$2"
}

# ---------- 既存の SoftEther を探す ----------
SE_DIR=""; SE_SVC=""
for pid in $(pgrep -x vpnserver 2>/dev/null || true); do
  exe=$(readlink -f "/proc/$pid/exe" 2>/dev/null || true)
  [[ -n "$exe" ]] && SE_DIR=$(dirname "$exe") && break
done
if [[ -z "$SE_DIR" ]]; then
  for d in /usr/local/vpnserver /opt/vpnserver /usr/vpnserver /usr/local/softether/vpnserver /opt/softether/vpnserver; do
    [[ -x "$d/vpnserver" ]] && SE_DIR="$d" && break
  done
fi
if [[ -n "$SE_DIR" ]]; then
  for f in /etc/systemd/system/*.service /lib/systemd/system/*.service /usr/lib/systemd/system/*.service; do
    [[ -f "$f" ]] && grep -q "$SE_DIR/vpnserver" "$f" && SE_SVC=$(basename "$f" .service) && break
  done
fi

UPGRADE=0
[[ -f "$ETC/config.json" ]] && UPGRADE=1
# このキットが入れた SoftEther か(セットアップの途中で止まったあとのやり直しを「追加」と間違えないため)
KIT_SE=0
[[ -f "$ETC/softether.kit" ]] && KIT_SE=1
# v0.1.5 までの途中で止まった場合(印がない): キットのビルド場所が残っていて、同じ場所に入っていれば、このキットが入れたもの
[[ $KIT_SE == 0 && -d "$SRC_DIR/softether" && "$SE_DIR" == "$SE_DIR_DEFAULT" ]] && KIT_SE=1

if [[ $UPGRADE == 1 ]]; then
  MODE=$(python3 -c 'import json;print(json.load(open("/etc/vpn-frost-se/config.json")).get("mode","new"))')
  msg "VPN Frost SE を v$VERSION に更新します(設定はそのまま)/ Upgrading to v$VERSION"
elif [[ $KIT_SE == 1 ]]; then
  MODE=new
  msg "以前このキットで入れた SoftEther VPN を使って設定します / Using the SoftEther VPN installed by this kit"
elif [[ -n "$SE_DIR" ]]; then
  MODE=add
  msg "既存の SoftEther が見つかりました / Found SoftEther: $SE_DIR ${SE_SVC:+(service: $SE_SVC)}"
  echo "   この SoftEther に IKEv2 を追加します(SoftEther の設定・ユーザーはそのまま使います)。"
  confirm "続けますか / Continue?" || exit 1
else
  MODE=new
  msg "SoftEther VPN を新しく入れます / Installing SoftEther VPN ($SE_TAG)"
fi

# ---------- 新規: SoftEther をソースから入れる ----------
build_softether() {
  case $FAMILY in
    debian) pkg_install build-essential libreadline-dev libssl-dev libncurses-dev zlib1g-dev ;;
    redhat) pkg_install gcc make readline-devel openssl-devel ncurses-devel zlib-devel ;;
    arch)   pkg_install base-devel readline openssl ncurses zlib ;;
    suse)   pkg_install gcc make readline-devel libopenssl-devel ncurses-devel zlib-devel ;;
  esac || die "ビルドに要るパッケージを入れられませんでした / Could not install build tools."
  rm -rf "$SRC_DIR/softether"; mkdir -p "$SRC_DIR"
  local ok=0
  if git clone -q --depth 1 --branch "$SE_TAG" "$SE_REPO" "$SRC_DIR/softether" 2>/dev/null; then
    if [[ "$(git -C "$SRC_DIR/softether" rev-parse HEAD)" == "$SE_COMMIT" ]]; then ok=1
    else warn "公式の $SE_TAG の中身が変わっています。控えを使います / Upstream tag changed, using mirror."; fi
  else
    warn "公式から取得できません。控えを使います / Upstream unavailable, using mirror."
  fi
  if [[ $ok == 0 ]]; then
    rm -rf "$SRC_DIR/softether"; mkdir -p "$SRC_DIR/softether"
    mirror_get "$SE_MIRROR" "$SRC_DIR/$SE_MIRROR" || die "控えも取得できません / Mirror unavailable."
    tar -xJf "$SRC_DIR/$SE_MIRROR" -C "$SRC_DIR/softether" --strip-components=1
  fi
  msg "SoftEther をビルドしています(Raspberry Pi では 10 分ほどかかります)/ Building SoftEther ..."
  # GCC 14 以降(Debian 13 / Ubuntu 24.10 など)は、古い C のコードの型の食い違いをエラーにするので、警告に戻す
  local relax="-Wno-error=incompatible-pointer-types -Wno-error=implicit-function-declaration -Wno-error=int-conversion"
  (cd "$SRC_DIR/softether" && ./configure </dev/null >/dev/null && make CC="gcc $relax" -j"$(nproc)" >"$SRC_DIR/build.log" 2>&1) \
    || die "ビルドに失敗しました / Build failed. See $SRC_DIR/build.log"
  mkdir -p "$SE_DIR_DEFAULT"
  local b="$SRC_DIR/softether/bin"
  install -m 700 "$b/vpnserver/vpnserver" "$SE_DIR_DEFAULT/vpnserver"
  install -m 600 "$b/vpnserver/hamcore.se2" "$SE_DIR_DEFAULT/hamcore.se2"
  install -m 700 "$b/vpncmd/vpncmd" "$SE_DIR_DEFAULT/vpncmd"
  cat >/etc/systemd/system/vpnserver.service <<EOF
[Unit]
Description=SoftEther VPN Server
After=network-online.target
Wants=network-online.target

[Service]
Type=forking
ExecStart=$SE_DIR_DEFAULT/vpnserver start
ExecStop=$SE_DIR_DEFAULT/vpnserver stop
Restart=on-failure
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF
  systemctl daemon-reload
  systemctl enable --now vpnserver.service >/dev/null
  SE_DIR="$SE_DIR_DEFAULT"; SE_SVC=vpnserver
  for _ in $(seq 30); do
    curl -sk -o /dev/null https://127.0.0.1:5555/ && break; sleep 1
  done
}

if [[ $UPGRADE == 0 && $MODE == new && ( $KIT_SE == 0 || ! -x "$SE_DIR_DEFAULT/vpnserver" ) ]]; then
  build_softether
  mkdir -p "$ETC"; chmod 700 "$ETC"
  echo "$SE_TAG" >"$ETC/softether.kit"
elif [[ $UPGRADE == 0 && $MODE == new ]]; then
  SE_DIR="$SE_DIR_DEFAULT"; SE_SVC=vpnserver
  systemctl start vpnserver.service >/dev/null 2>&1 || true
fi

# ---------- 追加: JSON-RPC が止められていたら有効にする ----------
if [[ $UPGRADE == 0 && $MODE == add ]]; then
  CONF="$SE_DIR/vpn_server.config"
  if grep -q "bool DisableJsonRpcWebApi true" "$CONF" 2>/dev/null; then
    warn "SoftEther の JSON-RPC API が無効になっています。VPN Frost SE はこれを使って SoftEther を操作します。"
    confirm "有効にしますか(SoftEther を一度止めます)/ Enable it (restarts SoftEther)?" || exit 1
    if [[ -n "$SE_SVC" ]]; then systemctl stop "$SE_SVC"; else "$SE_DIR/vpnserver" stop; fi
    sleep 2
    cp -a "$CONF" "$CONF.vfse-backup"
    sed -i 's/bool DisableJsonRpcWebApi true/bool DisableJsonRpcWebApi false/' "$CONF"
    if [[ -n "$SE_SVC" ]]; then systemctl start "$SE_SVC"; else "$SE_DIR/vpnserver" start; fi
    sleep 3
  fi
  if [[ -z "$SE_SVC" ]]; then
    warn "SoftEther のサービス名が分かりませんでした。死活監視では SoftEther を再起動しません。"
    SE_SVC=""
  fi
fi

# ---------- キット本体を配置 ----------
msg "VPN Frost SE v$VERSION を配置しています / Installing files ..."
mkdir -p "$APP" "$ETC" /var/lib/vpn-frost-se
chmod 700 "$ETC" /var/lib/vpn-frost-se
rm -rf "$APP/lib" "$APP/web"
cp -r "$KIT/lib" "$KIT/web" "$APP/"
cp "$KIT/VERSION" "$APP/VERSION"
[[ -f "$KIT/uninstall.sh" ]] && install -m 755 "$KIT/uninstall.sh" "$APP/uninstall.sh"
cat >/usr/local/sbin/vfse <<'EOF'
#!/bin/sh
exec /usr/bin/python3 -c 'import sys; sys.path.insert(0, "/opt/vpn-frost-se/lib"); from vfse.cli import main; main()' "$@"
EOF
chmod 755 /usr/local/sbin/vfse
install -m 644 "$KIT"/systemd/*.service "$KIT"/systemd/*.timer /etc/systemd/system/
mkdir -p /etc/swanctl/conf.d /etc/swanctl/x509 /etc/swanctl/x509ca /etc/swanctl/private
systemctl daemon-reload
SW_SVC=strongswan
# SoftEther の IPsec(L2TP など)を選んでいるときは、strongSwan は止めたままにする(同じポートを使うため)
VPN_MODE=$(python3 -c 'import json;print((json.load(open("/etc/vpn-frost-se/config.json")).get("vpn") or {}).get("mode","ikev2"))' 2>/dev/null || echo ikev2)
# 既存の SoftEther に追加するとき(初回)は、セットアップで方式を決めてから動かす
if [[ "$VPN_MODE" != ipsec && ! ( "$MODE" == add && $UPGRADE == 0 ) ]]; then
  systemctl enable --now "$SW_SVC.service" >/dev/null 2>&1 || true
fi

# Raspberry Pi で無線 LAN を使うとき: Wi-Fi の見張りと、Wi-Fi の省電力オフ(WIRES-X Pi キットと同じ対策)
if grep -qs "Raspberry Pi" /proc/device-tree/model && [[ -d /sys/class/net/wlan0 ]] && command -v nmcli >/dev/null; then
  install -m 755 "$KIT/system/vfse-wifi-watch" /usr/local/sbin/vfse-wifi-watch
  install -m 644 "$KIT/system/vfse-wifi-watch.service" /etc/systemd/system/vfse-wifi-watch.service
  if ! grep -qs "wifi.powersave = 2" /etc/NetworkManager/conf.d/*.conf; then
    mkdir -p /etc/NetworkManager/conf.d
    printf '# vpn-frost-se: Wi-Fi の省電力をオフ(2 = 無効。常時稼働の VPN サーバー向け)\n[connection]\nwifi.powersave = 2\n' \
      >/etc/NetworkManager/conf.d/50-vfse-wifi-powersave.conf
    systemctl reload NetworkManager >/dev/null 2>&1 || true
  fi
  systemctl daemon-reload
  systemctl enable --now vfse-wifi-watch.service >/dev/null 2>&1 || true
  msg "Wi-Fi の見張りを入れました(切れたままなら1分ごとにつなぎ直す。Wi-Fi の省電力はオフ)"
fi

# ファイアウォール(ufw)が有効なら穴を開ける
if command -v ufw >/dev/null && ufw status 2>/dev/null | grep -q "Status: active"; then
  msg "ufw に IKEv2 と Web UI の許可を追加します / Adding ufw rules"
  ufw allow 500/udp >/dev/null; ufw allow 4500/udp >/dev/null; ufw allow 9443/tcp >/dev/null
  ufw route allow from 10.211.0.0/24 >/dev/null 2>&1 || true
  ufw route allow from 10.210.0.0/24 >/dev/null 2>&1 || true
fi
if command -v firewall-cmd >/dev/null && firewall-cmd --state >/dev/null 2>&1; then
  # Fedora / AlmaLinux / Rocky Linux / openSUSE などの firewalld
  msg "firewalld に VPN と Web UI の許可を追加します / Adding firewalld rules"
  for p in 500/udp 4500/udp 9443/tcp 443/tcp 1194/udp; do firewall-cmd -q --permanent --add-port=$p >/dev/null 2>&1 || true; done
  # VPN の端末からの通信を通す(このサーバーで中継するため)
  POOLS=$(python3 -c 'import json;c=json.load(open("/etc/vpn-frost-se/config.json"));print(c.get("pool","10.211.0.0/24"),c.get("tap_subnet","10.210.0.0/24"))' 2>/dev/null || echo "10.211.0.0/24 10.210.0.0/24")
  for n in $POOLS; do firewall-cmd -q --permanent --zone=trusted --add-source="$n" >/dev/null 2>&1 || true; done
  firewall-cmd -q --permanent --zone=trusted --add-interface=tap_vfse >/dev/null 2>&1 || true
  firewall-cmd -q --reload >/dev/null 2>&1 || true
fi

if [[ $UPGRADE == 1 ]]; then
  systemctl restart vfse-web.service >/dev/null 2>&1 || true
  /usr/local/sbin/vfse apply || true
  msg "更新しました / Upgraded to v$VERSION"
  exit 0
fi

# 初期設定:
# - 答えファイルがあるとき(Pi キット)・VFSE_CLI=1 のときは、この画面で質問に答える
# - それ以外は、ブラウザで答える(設定コードを表示して、Web 画面を設定用に開く)
if [[ -n "${VFSE_ANSWERS:-}" || "${VFSE_CLI:-}" == 1 ]]; then
  /usr/local/sbin/vfse setup --mode "$MODE" --softether-dir "$SE_DIR" --service "${SE_SVC:-}" ${VFSE_ANSWERS:+--answers "$VFSE_ANSWERS"}
  exit $?
fi
mkdir -p "$ETC"
if [[ ! -f "$ETC/web.pem" || ! -f "$ETC/web.key" ]]; then
  # 設定が終わるまでの仮の証明書(終わると本番の証明書に入れ替わる)
  openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=VPN Frost SE setup" \
    -keyout "$ETC/web.key" -out "$ETC/web.pem" >/dev/null 2>&1
  chmod 600 "$ETC/web.key" "$ETC/web.pem"
fi
/usr/local/sbin/vfse setup-wait --mode "$MODE" --softether-dir "$SE_DIR" --service "${SE_SVC:-}"
systemctl enable vfse-web.service >/dev/null 2>&1 || true
systemctl restart vfse-web.service >/dev/null 2>&1 || true
