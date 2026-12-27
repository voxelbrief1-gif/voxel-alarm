#!/bin/bash
# rclone + Drive remote "gd" from env TOK/CID/CSEC (own OAuth client). Prints nothing secret.
curl -sSL https://rclone.org/install.sh | sudo bash >/dev/null 2>&1 || true
T="$(printf '%s' "$TOK" | grep -oE '\{.*\}' | head -1)"; mkdir -p ~/.config/rclone
printf '[gd]\ntype = drive\nscope = drive\ntoken = %s\n' "$T" > ~/.config/rclone/rclone.conf
if [ -n "$CID" ]; then printf 'client_id = %s\nclient_secret = %s\n' "$CID" "$CSEC" >> ~/.config/rclone/rclone.conf; fi
chmod 600 ~/.config/rclone/rclone.conf
# drive2: every connected Drive + the joined remotes vbpool, vbsafe, gdsafe (added by drive2/switch.sh)
R="$(cd "$(dirname "$0")/.." && pwd)"; C=~/.config/rclone/rclone.conf
[ -n "${YT_CLIENT_ID:-}" ] && { bash "$R/drive2/setup.sh" || echo "VB: extra Drives not ready"; }
grep -q '^\[gdsafe\]' $C || printf '\n[gdsafe]\ntype = alias\nremote = gd:\n' >> $C
