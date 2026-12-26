# two more lines, same voice; the reads r00..r04 as one file
H=PX_build/$JOB; cd ../s; ls rt/L__r03_0.wav 2>/dev/null || { rclone copyto "gd:$H/retake2.json" job2.json -q; python3 - <<'PY'
import json; d = json.load(open('job2.json')); d['reads'][0]['only'] = ['r03', 'r04']; json.dump(d, open('job2.json', 'w'))
PY
q/bin/python -W ignore $GITHUB_WORKSPACE/voice/qwen_reads.py job2.json rt 0 2>&1 | grep -v Warn | tail -12; }
cp rt/L__r* rr/; python3 $GITHUB_WORKSPACE/px/assemble.py rr read_r 0.7 - 2.7 0.55; ffmpeg -v error -y -i read_r.wav -b:a 96k read_r.mp3; rclone copy . "gd:$H" --include "read_r.*" --max-depth 1 -q; rclone copy rt "gd:$H/reads" -q
