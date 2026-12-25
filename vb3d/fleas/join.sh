#!/bin/bash
# join.sh <fps> <crf> <maxparts MB> ; frames on Drive -> one silent high-quality mp4 -> Drive (split copy for the reader)
set -eo pipefail
(sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg) >/dev/null 2>&1 & bash px/drive.sh; bash drive2/setup.sh; wait
rclone dedupe --by-hash=false --dedupe-mode skip "vb2drive:BUILDS/PX_build/$JOB" -q || true; rclone copy "vb2drive:BUILDS/PX_build/$JOB/frames/" t/ -q --transfers 8; mkdir f; for x in t/*.tar; do tar xf $x -C f; done; ls f | wc -l; [ "$(ls f | wc -l)" = "${4:-240}" ] || { echo "MISSING FRAMES"; ls t; exit 1; }
ffmpeg -v error -y -framerate $1 -i f/%04d.png -c:v libx264 -preset slow -crf $2 -pix_fmt yuv444p -color_primaries bt709 -color_trc bt709 -colorspace bt709 m.mp4
split -b ${3:-6}M -d m.mp4 m.mp4.; ls -la m.mp4*; rclone copy . "vb2drive:BUILDS/PX_build/$JOB/" --include "m.mp4*" --max-depth 1 -q; sha256sum m.mp4
