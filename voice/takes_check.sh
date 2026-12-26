#!/bin/bash
# takes_check.sh <job>/<folder> : voice check of a folder of line takes that the reads job left on whichever Drive had room; takes + report are copied to PX_build/<job>/<folder>.
bash drive2/setup.sh; mkdir -p t; for r in vbsafe vb2drive vb3drive vb4drive; do rclone copy "$r:BUILDS/VB_build/$1" t -q 2>/dev/null; [ -n "$(ls t)" ] && break; done; ls t | wc -l
rclone copy t "gdsafe:PX_build/$1" -q; for f in t/*.flac; do ffmpeg -v error -y -i "$f" "${f%.flac}.wav" && rm "$f"; done
python -W ignore voice/voice_check.py t --out rep.json --top 20 && rclone copyto rep.json "gdsafe:PX_build/$1/voice_check.json" -q
