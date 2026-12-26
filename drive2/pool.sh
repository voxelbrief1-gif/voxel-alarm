#!/usr/bin/env bash
# Called by setup.sh. Joins the connected Drives into three extra remotes, so a build never stops because ONE Drive is full.
# Reading looks on every Drive; only the place for a NEW file differs:
#   vbpool:  heavy pieces    -> the Drive with the most free space, chosen again for each file
#   vbsafe:  finals, previews -> vb2drive (the Google Drive connector sees it) while it has 3 GiB free, else the emptiest other one
#   gdsafe:  instead of gd:   -> the old Drive while it has 0.6 GiB free, else vb2drive:BUILDS/_gd (or the emptiest other one)
# A Drive that does not answer is left out. An existing file is overwritten where it lies. Prints no secrets.
set -euo pipefail
CONF="${RCLONE_CONFIG:-$HOME/.config/rclone/rclone.conf}"
OLD="$(grep -oE '^\[(gd|vbdrive)\]' "$CONF" | head -1 | tr -d '[]' || true)"
T="$(mktemp)"; trap 'rm -f "$T"' EXIT
free() { timeout 60 rclone about "$1:" --json 2>/dev/null | python3 -I -c 'import json,sys; print(int(json.load(sys.stdin)["free"]/2**20))' 2>/dev/null; }
for r in $(grep -oE '^\[vb[2-9]drive\]' "$CONF" | tr -d '[]'); do f="$(free "$r")" || f=""; [ -n "$f" ] && echo "$f $r" >> "$T" || echo "VB: $r does not answer, left out"; done
[ -s "$T" ] || { echo "VB STOP: no Drive answers"; exit 1; }
G=0; [ -z "$OLD" ] || { G="$(free "$OLD")" || G=0; G="${G:-0}"; }
sort -rn -o "$T" "$T"; ALL="$(awk '{print $2}' "$T")"
V2="$(awk '$2=="vb2drive"{print $1}' "$T")"; REST="$(grep -v '^vb2drive$' <<< "$ALL" || true)"
if [ -z "$V2" ]; then VIS="$ALL"; elif [ "$V2" -ge "${VB2_MIN:-3072}" ]; then VIS="vb2drive $REST"; else VIS="$REST vb2drive"; fi
python3 -I - "$CONF" "$OLD" "$G" "${GD_MIN:-614}" "$(echo $ALL)" "$(echo $VIS)" <<'P'
import os, re, sys
conf, old, g, gmin, al, vis = sys.argv[1:]; al, vis = al.split(), vis.split()
s = open(conf).read(); s = re.sub(r"\n?\[(?:vbpool|vbsafe|gdsafe)\]\n(?:[^\n\[][^\n]*\n)*", "\n", s).rstrip("\n") + "\n"
def sec(name, ups, policy):
    if len(ups) == 1: return f"\n[{name}]\ntype = alias\nremote = {ups[0]}\n"
    return f"\n[{name}]\ntype = union\nupstreams = {' '.join(ups)}\ncreate_policy = {policy}\naction_policy = epall\nsearch_policy = ff\ncache_time = 60\n"
s += sec("vbpool", [r + ":" for r in al], "mfs") + sec("vbsafe", [r + ":" for r in vis], "ff")
o = [old + ":"] if old else []; f = [r + ":BUILDS/_gd" for r in vis]
s += sec("gdsafe", o + f if int(g) >= int(gmin) else f + o, "ff")
t = conf + ".new"; fd = os.open(t, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as h: h.write(s)
os.replace(t, conf)
P
echo "VB: pool ready: heavy -> $(head -1 <<< "$ALL"), finals -> $(set -- $VIS; echo $1), old Drive $([ "$G" -ge "${GD_MIN:-614}" ] && echo 'has room' || echo 'full, new files go to BUILDS/_gd')"
