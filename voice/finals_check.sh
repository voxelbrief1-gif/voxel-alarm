#!/bin/bash
# finals_check.sh <folder in BUILDS> <PX_build folder with <L|S>.lines.json> : voice check, transcript and cold-viewer marks of the finished files (VB_Long*.mp4 = L, VB_Short*.mp4 = S). Log has marks and counts only.
bash drive2/setup.sh; mkdir -p f c o; for i in $(seq 1 20); do rclone copy "vb2drive:BUILDS/$1" f --include "VB_Long*.mp4" --include "VB_Short*.mp4" -q; [ "$(ls f | wc -l)" -ge 2 ] && break; sleep 20; done; ls f | wc -l
rclone copy "gdsafe:PX_build/$2" f --include "*.lines.json" --max-depth 1 -q
L=$(ls f/VB_Long*.mp4 | head -1); S=$(ls f/VB_Short*.mp4 | head -1)
[ -n "$L" ] && { ffmpeg -v error -y -i "$L" -vn -b:a 160k c/L.mp3; cp f/L.lines.json c/; ffmpeg -v error -y -i "$L" -vf scale=640:-2 -c:v libx264 -preset fast -crf 28 -b:a 96k c/L.mp4; }
[ -n "$S" ] && ffmpeg -v error -y -i "$S" -vf scale=540:-2 -c:v libx264 -preset fast -crf 26 -b:a 128k c/S.mp4
sed 's#^mkdir -p c o; rclone copy.*#mkdir -p c o#' voice/check_all.sh > /tmp/ca.sh; bash /tmp/ca.sh "$2/final"
