#!/usr/bin/env bash
# free.sh            -> lists every connected Drive with its free space
# free.sh pick 3     -> prints ONE remote name: the emptiest of vb2drive..vb9drive with at least 3 GiB free (exit 1 if none)
set -uo pipefail
MODE="${1:-list}"; NEED="${2:-2}"
rclone listremotes | tr -d ':' | grep -E '^(gd|vbdrive|vb[2-9]drive)$' | while read -r r; do
  f="$(rclone about "$r:" --json 2>/dev/null | python3 -c 'import json,sys;print("%.2f"%(json.load(sys.stdin)["free"]/2**30))' 2>/dev/null)"; echo "${f:-0} $r"
done | { if [ "$MODE" = pick ]; then grep -E ' vb[2-9]drive$' | sort -rn | awk -v n="$NEED" 'NR==1 && $1+0>=n+0 {print $2; ok=1} END{exit !ok}'; else sort -rn | awk '{print "VB: "$2" free "$1" GiB"}'; fi; }
