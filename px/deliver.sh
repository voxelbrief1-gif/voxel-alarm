#!/bin/bash
# deliver.sh "NAME>AS>cover.jpg>small_mb;..." : finished renders on vb2drive -> delivery folder; the small copy (Instagram, under size_mb) ends on 2 frames of its own cover (cover.jpg = "-": no cover frames)
set -e
SRC="vbpool:BUILDS/PX_$JOB/out"; DST="vbsafe:BUILDS/PX_FINAL_${JOB%%_*}"; mkdir -p c out; Z=covers_final.zip; A0="$1"; case "$A0" in zip=*) Z="${A0%%;*}"; Z="${Z#zip=}"; A0="${A0#*;}";; esac; rclone copyto "gdsafe:PX_build/$JOB/$Z" c.zip -q; unzip -qoj c.zip -d c
IFS=';' read -ra A <<< "$A0"
for q in "${A[@]}"; do IFS='>' read -r N AS CV MB <<< "$q"
  rclone copyto "$SRC/$N.mp4" "out/$AS.mp4" -q; rclone copyto "$SRC/$N.srt" "out/$AS.srt" -q 2>/dev/null || true
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "out/$AS.mp4"); W=$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 "out/$AS.mp4"); H=$(ffprobe -v error -select_streams v -show_entries stream=height -of csv=p=0 "out/$AS.mp4")
  echo "FULL $AS ${W}x$H $D s $(stat -c %s "out/$AS.mp4") bytes $(ffmpeg -nostdin -hide_banner -i "out/$AS.mp4" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):' | tail -2 | awk '{print $2}' | tr '\n' ' ')"
  if [ "${MB:-0}" != 0 ]; then
    VB=$(python3 -c "print(min(12000,int(float('$MB')*.96*8e6/(float('$D')+.1)/1000)-170))")
    F="[1:v]scale=$W:$H,setsar=1,fps=30,trim=duration=0.067,setpts=PTS-STARTPTS,format=yuv420p[c];[0:v]setsar=1,fps=30,format=yuv420p[v];[v][c]concat=n=2:v=1[o]"
    PAD=0.067; if [ "$CV" = - ]; then CV=$(cd c; ls *.jpg | head -1); PAD=0.001; F="[0:v]setsar=1,fps=30,format=yuv420p[o]"; fi   # cover "-" = no cover frames at the end (Shorts loop)
    ffmpeg -nostdin -v error -y -i "out/$AS.mp4" -loop 1 -t 1 -i "c/$CV" -filter_complex "$F" -map "[o]" -c:v libx264 -preset medium -b:v ${VB}k -pass 1 -an -f mp4 /dev/null
    ffmpeg -nostdin -v error -y -i "out/$AS.mp4" -loop 1 -t 1 -i "c/$CV" -filter_complex "$F" -map "[o]" -map 0:a -af apad=pad_dur=$PAD -c:v libx264 -preset medium -b:v ${VB}k -maxrate $((VB*2))k -bufsize $((VB*3))k -pass 2 -c:a aac -b:a 160k -movflags +faststart "out/${AS}_small.mp4"
    echo "SMALL ${AS}_small $(ffprobe -v error -show_entries format=duration -of csv=p=0 "out/${AS}_small.mp4") s $(stat -c %s "out/${AS}_small.mp4") bytes ${VB}k"
  fi
done
rclone copy out "$DST" -q; ls -l out; mkdir -p t; for f in out/*_small.mp4; do [ -f "$f" ] && ffmpeg -nostdin -v error -y -sseof -0.05 -i "$f" -frames:v 1 -vf scale=360:-2 -pix_fmt yuvj420p "t/$(basename "$f" .mp4)_last.jpg" || true; done; rclone copy t "vbsafe:BUILDS/PX_$JOB/last" -q || true; mkdir -p x; for f in out/*_small.mp4; do [ -f "$f" ] && split -b 9000000 -d -a 2 "$f" "x/$(basename "$f" .mp4)_"; done; for y in x/*; do mv "$y" "$y.bin"; done; cp out/*.srt x/ 2>/dev/null || true; (cd out; sha256sum *_small.mp4 > ../x/sums.txt) || true; rclone copy x "gdsafe:PX_build/$JOB/xfer" -q && echo "pieces $(ls x | wc -l)"; echo DELIVERED
