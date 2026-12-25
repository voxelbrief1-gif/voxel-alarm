#!/usr/bin/env bash
# Adds rclone remote [vb2drive] = the VoxelBrief account's own Drive, NEXT TO the old remote. Changes nothing in the old one.
# Needs: rclone + the old remote already in rclone.conf (named gd or vbdrive), env YT_CLIENT_ID, YT_CLIENT_SECRET.
# The remote only sees files our own app made there (scope drive.file). Prints no secrets.
set -euo pipefail
CONF="${RCLONE_CONFIG:-$HOME/.config/rclone/rclone.conf}"
grep -q '^\[vb2drive\]' "$CONF" && { echo "VB: vb2drive already set"; exit 0; }
OLD="$(grep -oE '^\[(gd|vbdrive)\]' "$CONF" | head -1 | tr -d '[]')"
[ -n "$OLD" ] || { echo "VB STOP: old Drive remote missing"; exit 1; }
[ -n "${YT_CLIENT_ID:-}" ] && [ -n "${YT_CLIENT_SECRET:-}" ] || { echo "VB STOP: YT_CLIENT_ID / YT_CLIENT_SECRET not passed to this step"; exit 1; }
RT="$(rclone cat "$OLD:VB_keys/vb_drive_token.json" 2>/dev/null | python3 -c 'import json,sys;print(json.load(sys.stdin)["refresh_token"])' 2>/dev/null || true)"
[ -n "$RT" ] || { echo "VB STOP: VoxelBrief Drive not connected yet"; exit 1; }
[ -n "${GITHUB_ACTIONS:-}" ] && echo "::add-mask::$RT"
clean() { printf '%s' "$1" | tr -d '"'"'"' \r\n'; }
umask 077
printf '\n[vb2drive]\ntype = drive\nscope = drive.file\nclient_id = %s\nclient_secret = %s\ntoken = {"access_token":"x","token_type":"Bearer","refresh_token":"%s","expiry":"2020-01-01T00:00:00Z"}\n' \
  "$(clean "$YT_CLIENT_ID")" "$(clean "$YT_CLIENT_SECRET")" "$RT" >> "$CONF"
echo "VB: vb2drive ready"
