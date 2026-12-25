#!/bin/bash
# pull.sh <fps> <crf> <frames> ; frames on Drive -> one mp4 in 6 MB pieces on Drive (for the build sandbox)
set -eo pipefail
(sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg) >/dev/null 2>&1 & bash px/drive.sh; bash drive2/setup.sh; wait
X="vb2drive:BUILDS/PX_build/$JOB"; rclone copy "$X/frames/" t/ -q --transfers 8; mkdir f; for x in t/*.tar; do tar xf $x -C f; done; n=$(ls f | wc -l); echo frames $n; [ $n = $3 ] || { ls t; exit 1; }
ffmpeg -v error -y -framerate $1 -i f/%04d.png -c:v libx264 -preset slow -crf $2 -pix_fmt yuv444p -color_primaries bt709 -color_trc bt709 -colorspace bt709 m.mp4
rm -f m.mp4.*; split -b 6M -d m.mp4 m.mp4.; ls -la m.mp4*; rclone copy . "$X/" --include "m.mp4*" --max-depth 1 -q; sha256sum m.mp4
