#!/bin/bash
# finish.sh <final name> <judge rounds> <x264 crf> : frames (this job, private Drive) + counter + sound -> finished Short on Drive
set -eo pipefail
NAME=$1; RD=${2:-0}; CRF=${3:-15}; X="vb2drive:BUILDS/PX_build/$JOB"
(sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg) >/dev/null 2>&1 & (python3 -m pip -q install pillow numpy 2>&1 | tail -1) & bash px/drive.sh; bash drive2/setup.sh; wait
rclone copy "$X/frames/" t/ -q --transfers 8; mkdir -p f w/o; for x in t/*.tar; do tar xf $x -C f; done; n=$(ls f | wc -l); echo "frames $n"; [ $n = 495 ] || { ls t; exit 1; }
python3 - <<'P'
import os
os.makedirs('g',exist_ok=True)
for k,f in enumerate([*range(0,375),*range(405,495)]): os.link(f'f/{f:04d}.png',f'g/{k:04d}.png')   # one second of the song left out, same beat phase
P
rclone copy gd:PX_build/loop_kit_b_v2.tgz kit/ -q; tar xzf kit/loop_kit_b_v2.tgz -C w; cp vb3d/fleas/src/{hud,audio_full}.py w/; cd w; FD=$GITHUB_WORKSPACE/vb3d/fleas/fonts python3 hud.py; python3 audio_full.py
L=$(ffmpeg -hide_banner -nostats -i o/full2.wav -af "acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160:makeup=1,ebur128=framelog=quiet" -f null - 2>&1 | awk '/ I:/{print $2}' | tail -1)
g=$(python3 -c "print(round(-14.0-($L)+0.1,2))"); echo "in $L gain $g"
A="acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160:makeup=1,volume=${g}dB,aresample=192000,alimiter=limit=0.79:attack=1.5:release=70:level=0,aresample=48000"
ffmpeg -v error -y -i o/full2.wav -af "$A,atrim=15.5:31,asetpts=PTS-STARTPTS" a.wav
G="scale=1080:1920:flags=lanczos,eq=gamma=1.07:saturation=1.08:contrast=1.02,unsharp=5:5:.32:5:5:0"
ffmpeg -v error -y -framerate 30 -i ../g/%04d.png -framerate 30 -i o/hud/%04d.png -i a.wav -filter_complex "[0]$G,format=gbrp[b];[b][1]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -map 2:a -frames:v 465 -c:v libx264 -preset slow -crf $CRF -maxrate 24M -bufsize 40M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart $NAME.mp4
ffmpeg -hide_banner -nostats -i $NAME.mp4 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:"; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv $NAME.mp4; ls -la $NAME.mp4; sha256sum $NAME.mp4
split -b 6M -d $NAME.mp4 $NAME.mp4.; rclone copy . "$X/" --include "$NAME.mp4*" --max-depth 1 -q; [ -n "$4" ] && rclone copyto $NAME.mp4 "vb2drive:BUILDS/$4/$NAME.mp4" -q; echo SAVED
if [ $RD -gt 0 ]; then ffmpeg -v error -y -i $NAME.mp4 -vf scale=720:-2 -c:v libx264 -crf 24 -c:a aac -b:a 128k -fs 13M j.mp4; python3 ../vb3d/fleas/judge.py j.mp4 $RD marks.json || true; rclone copyto marks.json "$X/marks_$NAME.json" -q || true; fi
