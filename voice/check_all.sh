#!/bin/bash
# check_all.sh <PX_build folder> : every <name>.mp3 there gets the voice check (with <name>.lines.json) and a word-timed transcript; every <name>.mp4 the cold-viewer marks. Results go to <folder>/out. The log has marks and counts only.
mkdir -p c o; rclone copy "gdsafe:PX_build/$1" c -q --max-depth 1; ls c | wc -l
pip -q install -U faster-whisper >/dev/null 2>&1
for f in c/*.mp3; do n=$(basename "$f" .mp3); L=""; [ -f "c/$n.lines.json" ] && L="--lines c/$n.lines.json"; echo "=== $n"; python -W ignore voice/voice_check.py "$f" $L --out "o/voice_$n.json" --top 12 || echo "VB: voice check failed $n"; done
python - <<'PY'
import glob,json,os
from faster_whisper import WhisperModel
m=WhisperModel("medium.en",device="cpu",compute_type="int8")
for f in sorted(glob.glob("c/*.mp3")):
    s,_=m.transcribe(f,beam_size=5,word_timestamps=True); n=os.path.basename(f)[:-4]; W=[[w.word.strip(),round(w.start,2),round(w.end,2),round(w.probability,2)] for q in s for w in q.words]; json.dump(W,open(f"o/tx_{n}.json","w")); print("transcript",n,len(W),"words")
PY
rclone copy o "gdsafe:PX_build/$1/out" -q
for f in c/*.mp4; do [ -f "$f" ] || continue; n=$(basename "$f" .mp4); echo "=== view $n"; python3 voice/view_judge.py "$f" 3 "o/marks_$n.json" || echo "VB: view marks failed $n"; done
rclone copy o "gdsafe:PX_build/$1/out" -q; echo done
