#!/usr/bin/env bash
# Real test of pool.sh with small own files; works on a COPY of rclone.conf; removes only what it made. Report: vb2drive:BUILDS/_space/pool.txt
set -uo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; umask 077
cp "${RCLONE_CONFIG:-$HOME/.config/rclone/rclone.conf}" "$W/c"; export RCLONE_CONFIG="$W/c"; OUT="$W/pool.txt"; ID="pt_${GITHUB_RUN_ID:-local}"; bad=0
head -c 40 /dev/urandom | base64 > "$W/s.txt"; head -c 20000000 /dev/urandom > "$W/b.bin"; mkdir "$W/in"; cp "$W/s.txt" "$W/in/small.txt"; cp "$W/b.bin" "$W/in/big.bin"
where() { local r; for r in $(grep -oE '^\[(gd|vb[2-9]drive)\]' "$W/c" | tr -d '[]'); do [ -n "$(rclone lsf "$r:$1" 2>/dev/null)" ] && printf '%s ' "$r"; done; }
t() { if [ "$3" = ok ]; then echo "ok   $1 -> $2"; else echo "FAIL $1 -> $2"; bad=1; fi >> "$OUT"; }
one() { # name, remote path, file, real path in case of _gd
  local a=no; rclone copyto "$3" "$2" -q 2>"$W/e" && rclone copyto "$2" "$W/back" -q && cmp -s "$3" "$W/back" && a=ok; t "$1" "$(where "$4")$(where "BUILDS/_gd/$4")" $a; rm -f "$W/back"; rclone deletefile "$2" -q --drive-use-trash=false || t "$1 delete" "-" no; }
date -u +'%F %T UTC' > "$OUT"
round() { bash "$H/pool.sh" >> "$OUT" 2>&1 || t "pool.sh $1" "-" no
  one "$1 heavy" "vbpool:BUILDS/_$ID/h.bin" "$W/b.bin" "BUILDS/_$ID/h.bin"; one "$1 final" "vbsafe:BUILDS/_$ID/f.txt" "$W/s.txt" "BUILDS/_$ID/f.txt"; one "$1 gd" "gdsafe:PX_build/_$ID/g.txt" "$W/s.txt" "PX_build/_$ID/g.txt"; }
round now
VB2_MIN=99999999 round "VoxelBrief Drive full"      # acts as if vb2drive had no room
bash "$H/pool.sh" >/dev/null 2>&1; bash "$H/save.sh" "$W/in" "BUILDS/_$ID/s" >/dev/null 2>&1
t "save.sh small" "$(where "BUILDS/_$ID/s/small.txt")" "$([ -n "$(rclone lsf vb2drive:BUILDS/_$ID/s/small.txt 2>/dev/null)" ] && echo ok || echo no)"
t "save.sh big, listed together" "$(where "BUILDS/_$ID/s/big.bin")" "$([ "$(rclone lsf "vbpool:BUILDS/_$ID/s" | wc -l)" = 2 ] && echo ok || echo no)"
for r in $(grep -oE '^\[vb[2-9]drive\]' "$W/c" | tr -d '[]'); do rclone purge "$r:BUILDS/_$ID" -q --drive-use-trash=false 2>/dev/null; rclone rmdir "$r:BUILDS/_gd/PX_build/_$ID" -q 2>/dev/null; done; rclone rmdir "gd:PX_build/_$ID" -q 2>/dev/null
[ $bad = 0 ] && echo "RESULT: ALL OK" >> "$OUT" || echo "RESULT: PROBLEM" >> "$OUT"
rclone copyto "$OUT" vb2drive:BUILDS/_space/pool.txt -q; grep RESULT "$OUT"; [ "${1:-}" = show ] && cat "$OUT"; rm -rf "$W"; exit $bad
