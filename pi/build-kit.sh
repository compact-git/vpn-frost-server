#!/bin/bash
# Raspberry Pi キットの配布物を作る(Releases に添付する zip と README)
#   bash pi/build-kit.sh [出力先のフォルダ]   (既定: ./dist)
# 作るもの:
#   vpn-frost-se-pi-kit_v<版>.zip        … add-to-sd.cmd / add-to-sd.ps1 / vfse/firstboot.sh / LICENSE.txt
#   vpn-frost-se-pi-kit_v<版>_README.txt … pi/README.txt(zip の外に置く)
# 版の番号(__VERSION__)は、VERSION の値に置きかえる。Windows で開くファイルは UTF-8(BOM つき)・改行 CRLF にする。
#
# Copyright (c) compact / MIT License
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mkdir -p "${1:-$ROOT/dist}" && cd "${1:-$ROOT/dist}" && pwd)
V=$(tr -d '[:space:]' <"$ROOT/VERSION")
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/vfse"

python3 - "$ROOT" "$WORK" "$OUT" "$V" <<'EOF'
import sys
root, work, out, v = sys.argv[1:5]

def text(path):
    return open(path, encoding="utf-8-sig").read().replace("\r\n", "\n").replace("__VERSION__", v)

def crlf(s, bom):
    return (b"\xef\xbb\xbf" if bom else b"") + s.replace("\n", "\r\n").encode("utf-8")

open(work + "/add-to-sd.ps1", "wb").write(crlf(text(root + "/pi/add-to-sd.ps1"), True))
open(work + "/add-to-sd.cmd", "wb").write(crlf(text(root + "/pi/add-to-sd.cmd"), False))
open(work + "/LICENSE.txt", "wb").write(crlf(text(root + "/LICENSE"), False))
open(work + "/vfse/firstboot.sh", "wb").write(text(root + "/pi/firstboot.sh").encode("utf-8"))   # Pi で動くので LF のまま
open(out + "/vpn-frost-se-pi-kit_v%s_README.txt" % v, "wb").write(crlf(text(root + "/pi/README.txt"), True))
EOF

if grep -rl "__VERSION__" "$WORK" "$OUT/vpn-frost-se-pi-kit_v${V}_README.txt" >/dev/null; then
  echo "版の番号が入っていないファイルがあります / __VERSION__ left" >&2; exit 1
fi
rm -f "$OUT/vpn-frost-se-pi-kit_v$V.zip"
(cd "$WORK" && zip -qrX "$OUT/vpn-frost-se-pi-kit_v$V.zip" add-to-sd.cmd add-to-sd.ps1 vfse LICENSE.txt)
echo "$OUT/vpn-frost-se-pi-kit_v$V.zip"
echo "$OUT/vpn-frost-se-pi-kit_v${V}_README.txt"
