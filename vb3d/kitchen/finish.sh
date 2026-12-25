#!/bin/bash
# finish.sh <final name> <judge rounds> <crf> <frames> : frames (this job) + counter + sound -> finished Short in 6 MB pieces on private Drive, plus marks from a cold free viewer
set -eo pipefail
NAME=$1; RD=${2:-0}; CRF=${3:-14}; NF=${4:-360}; X="vb2drive:BUILDS/PX_build/$JOB"
(sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg) >/dev/null 2>&1 & (python3 -m pip -q install pillow numpy 2>&1 | tail -1) & bash px/drive.sh; bash drive2/setup.sh; wait
rclone copy "$X/frames/" t/ -q --transfers 8; mkdir -p w/f w/o; for x in t/*.tar; do tar xf $x -C w/f; done; n=$(ls w/f | wc -l); echo "frames $n"; [ $n = $NF ] || { ls t; exit 1; }
cp vb3d/kitchen/src/{synth,audiog,hudg}.py vb3d/kitchen/src/cut.sh vb3d/kitchen/fonts/bc8.ttf w/; cd w; python3 hudg.py; python3 audiog.py; bash cut.sh f $NAME.mp4 $CRF; ls -la $NAME.mp4; sha256sum $NAME.mp4
rm -f $NAME.mp4.*; split -b 6M -d $NAME.mp4 $NAME.mp4.; rclone copy . "$X/" --include "$NAME.mp4*" --max-depth 1 -q; echo SAVED
if [ $RD -gt 0 ]; then ffmpeg -v error -y -i $NAME.mp4 -vf scale=720:-2 -c:v libx264 -crf 24 -c:a aac -b:a 128k j.mp4; python3 ../vb3d/kitchen/judge.py j.mp4 $RD marks.json || true; rclone copyto marks.json "$X/marks_$NAME.json" -q || true; fi
