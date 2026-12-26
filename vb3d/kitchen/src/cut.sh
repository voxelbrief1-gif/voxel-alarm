#!/bin/bash
# cut.sh <frames dir or video> <out.mp4> <crf> [fps of the input] : grade + counter + sound -> finished Short
set -eo pipefail; IN=$1; OUT=$2; CRF=${3:-15}; FR=${4:-30}
C="acompressor=threshold=-18dB:ratio=2:attack=8:release=140:makeup=1"
L=$(ffmpeg -hide_banner -nostats -i o/g2.wav -af "$C,ebur128=framelog=quiet" -f null - 2>&1 | awk '/ I:/{print $2}' | tail -1); g=$(python3 -c "print(round(-14.0-($L)+0.2,2))"); echo "in $L gain $g"
ffmpeg -v error -y -i o/g2.wav -af "$C,volume=${g}dB,aresample=192000,alimiter=limit=0.79:attack=1.5:release=70:level=0,aresample=48000,atrim=12:24,asetpts=PTS-STARTPTS" o/a.wav
G="scale=1080:1920:flags=lanczos,eq=gamma=1.06:saturation=${SAT:-1.12}:contrast=1.03,unsharp=5:5:.28:5:5:0"
[ -d $IN ] && I="-framerate $FR -i $IN/%04d.png" || I="-i $IN"
ffmpeg -v error -y $I -framerate 30 -i o/hud/%04d.png -i o/a.wav -filter_complex "[0]fps=30,$G,format=gbrp[b];[b][1]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -map 2:a -frames:v 360 -c:v libx264 -preset slow -crf $CRF -maxrate 24M -bufsize 40M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart $OUT
ffmpeg -hide_banner -nostats -i $OUT -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:"; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv $OUT
