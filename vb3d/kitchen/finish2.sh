#!/bin/bash
# finish2.sh <er|fo> <hud module> <audio module> <final name> <final folder in BUILDS> <crf> [judge rounds]: frames of this job + counter + sound + cover -> YouTube file, Instagram/Facebook file (cover = last 2 frames), cover, on private Drive
set -eo pipefail
export SAT=1.12; [ "$1" = fo ] && export SAT=1.22; M=$1; HU=$2; AU=$3; NAME=$4; FD=$5; CRF=${6:-14}; RD=${7:-0}; X="vb2drive:BUILDS/PX_build/$JOB"; mkdir -p w/f w/o t
(sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1) >/dev/null 2>&1 &
(python3 -m pip -q install bpy==5.3.1 pillow numpy 2>&1 | tail -1) &
(git clone -q --depth 1 -b px-fleas-assets "https://github.com/${GITHUB_REPOSITORY}" w/a) &
bash px/drive.sh; bash drive2/setup.sh; wait
for d in kc/main_*; do cp $d/*.png w/f/; done; for d in kc/fix_*; do if [ -d $d ]; then cp $d/*.png w/f/; fi; done; n=$(ls w/f | wc -l); echo "frames $n"; [ $n = 360 ] || exit 1
cp vb3d/kitchen/src/* vb3d/kitchen/fonts/*.ttf w/; FN=$PWD/px/fonts/Anton-Regular.ttf; J=$PWD/vb3d/kitchen/judge.py; cd w
rclone copyto "$X/cov.png" cov.png -q 2>/dev/null || (python3 cov2.py $M 1.0 64 cov.png 2>&1 | tail -1; rclone copyto cov.png "$X/cov.png" -q); python3 mkcov2.py $M cov.png ${NAME}_cover.jpg $FN
python3 $HU.py; python3 $AU.py; bash cut.sh f $NAME.mp4 $CRF
ffmpeg -v error -y -i $NAME.mp4 -framerate 30 -loop 1 -t 12 -i ${NAME}_cover.jpg -filter_complex "[1]scale=1080:1920,format=yuv420p,setsar=1[c];[0]setsar=1[v];[v][c]overlay=enable='gte(t,11.92)',format=yuv420p[o]" -map "[o]" -map 0:a -frames:v 360 -c:v libx264 -preset medium -crf 15 -maxrate 24M -bufsize 40M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart ${NAME}_IG_FB.mp4
mkdir -p fin; cp $NAME.mp4 ${NAME}_IG_FB.mp4 ${NAME}_cover.jpg fin/; sha256sum fin/*; rclone copy fin "vb2drive:BUILDS/$FD/" -q --ignore-times
rm -f p.*; for f in $NAME.mp4 ${NAME}_IG_FB.mp4; do split -b 6M -d $f p.$f.; done; rclone delete "$X/pieces" -q 2>/dev/null || true; mkdir -p pc; mv p.* pc/; rclone copy pc "$X/pieces/" -q; rclone lsl "vb2drive:BUILDS/$FD/"; echo SAVED
if [ $RD -gt 0 ]; then ffmpeg -v error -y -i $NAME.mp4 -vf scale=720:-2 -c:v libx264 -crf 24 -c:a aac -b:a 128k j.mp4; python3 $J j.mp4 $RD marks.json || true; rclone copyto marks.json "$X/marks.json" -q || true; fi
