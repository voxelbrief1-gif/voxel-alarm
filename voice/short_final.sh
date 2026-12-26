#!/bin/bash
# short_final.sh <PX_build folder with S.mp3 S.mp4 S.lines.json> : voice check, transcript, marks from Gemini (if any free calls are left) and from free vision models. Log has marks and counts only.
bash voice/check_all.sh "$1"; timeout 700 python3 voice/view_judge2.py c/S.mp4 o/tx_S.json o/marks2_S.json 2 || echo "no second opinion in time"; rclone copy o "gdsafe:PX_build/$1/out" -q; echo done
