#!/bin/bash
# final.sh <final name> <final folder in BUILDS> : renders the cover (cov.py + mkcov.py), makes the Instagram/Facebook copy (cover = last 2 frames) and puts both videos + cover in the final folder on private Drive
set -eo pipefail
NAME=$1; FD=$2; mkdir -p w/con
(sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1) >/dev/null 2>&1 &
(python3 -m pip -q install bpy==5.3.1 pillow 2>&1 | tail -1) &
(git clone -q --depth 1 -b px-fleas-assets "https://github.com/${GITHUB_REPOSITORY}" w/a) &
(curl -sfL --retry 6 --retry-all-errors --retry-delay 5 https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb -o w/con/CarConcept.glb) &
bash px/drive.sh; bash drive2/setup.sh; wait
cp vb3d/kitchen/src/*.py vb3d/kitchen/fonts/bc8.ttf w/; cd w; rclone copyto "vb2drive:BUILDS/PX_build/$JOB/$NAME.mp4" $NAME.mp4 -q
python3 cov.py 1.0 40 cov.png 2>&1 | tail -1; python3 mkcov.py
ffmpeg -v error -y -i $NAME.mp4 -framerate 30 -loop 1 -t 12 -i PX_cover.jpg -filter_complex "[1]scale=1080:1920,format=yuv420p,setsar=1[c];[0]setsar=1[v];[v][c]overlay=enable='gte(t,11.92)',format=yuv420p[o]" -map "[o]" -map 0:a -frames:v 360 -c:v libx264 -preset medium -crf 15 -maxrate 24M -bufsize 40M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart ${NAME}_IG_FB.mp4
mkdir fin; cp $NAME.mp4 ${NAME}_IG_FB.mp4 fin/; cp PX_cover.jpg fin/${NAME}_cover.jpg; ls -la fin; rclone copy fin "vb2drive:BUILDS/$FD/" -q; rclone lsl "vb2drive:BUILDS/$FD/"; echo SAVED
