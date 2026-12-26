#!/usr/bin/env bash
# Adds the extra Drives as rclone remotes NEXT TO the old one: [vb2drive] = VoxelBrief account, [vb3drive]..[vb9drive] = more
# accounts of the user, each only if it is connected. Changes nothing in the old remote.
# Needs: rclone + the old remote already in rclone.conf (named gd or vbdrive), env YT_CLIENT_ID, YT_CLIENT_SECRET.
# Each remote only sees files our own app made there (scope drive.file). Prints no secrets.
set -euo pipefail
HERE="$(dirname "${BASH_SOURCE[0]}")"
CONF="${RCLONE_CONFIG:-$HOME/.config/rclone/rclone.conf}"
OLD="$(grep -oE '^\[(gd|vbdrive)\]' "$CONF" | head -1 | tr -d '[]')" || true
[ -n "$OLD" ] || { echo "VB STOP: old Drive remote missing"; exit 1; }
[ -n "${YT_CLIENT_ID:-}" ] && [ -n "${YT_CLIENT_SECRET:-}" ] || { echo "VB STOP: YT_CLIENT_ID / YT_CLIENT_SECRET not passed to this step"; exit 1; }
clean() { printf '%s' "$1" | tr -d '"'"'"' \r\n'; }
umask 077
add() {   # slot number -> remote vb<n>drive
  grep -q "^\[vb$1drive\]" "$CONF" && { echo "VB: vb$1drive already set"; return 0; }
  local RT; RT="$(python3 "$HERE/keep.py" get "$1" 2>/dev/null || true)"
  [ -n "$RT" ] || return 1
  [ -n "${GITHUB_ACTIONS:-}" ] && echo "::add-mask::$RT"
  printf '\n[vb%sdrive]\ntype = drive\nscope = drive.file\nclient_id = %s\nclient_secret = %s\ntoken = {"access_token":"x","token_type":"Bearer","refresh_token":"%s","expiry":"2020-01-01T00:00:00Z"}\n' \
    "$1" "$(clean "$YT_CLIENT_ID")" "$(clean "$YT_CLIENT_SECRET")" "$RT" >> "$CONF"
  echo "VB: vb$1drive ready"
}
add 2 || { echo "VB STOP: VoxelBrief Drive not connected yet"; exit 1; }
for n in $(python3 "$HERE/keep.py" slots 2>/dev/null || true); do add "$n" || echo "VB: slot $n has no usable token, skipped"; done
bash "$HERE/pool.sh" || echo "VB: pool not ready, vbpool vbsafe gdsafe are missing"
