#!/usr/bin/env bash
# one step of short.yml on a free runner: run.sh reads SHARD | pick | render SHARD | finish. Private Drive only; the log has numbers, no texts.
set -euo pipefail
S="$PWD/short"; W="$PWD/w"; mkdir -p "$W"; STEP=$1; I=${2:-0}
bash px/drive.sh; bash drive2/setup.sh; SRC="gdsafe:PX_build/$JOB"; export DEST="$SRC/$NAME"
free=$(rclone about gd: --json 2>/dev/null | jq -r '.free // 0' || echo 0); if [ "${free:-0}" -gt 650000000 ]; then SEE="gd:PX_build/$JOB/$NAME"; else SEE="vb2drive:BUILDS/_gd/PX_build/$JOB/$NAME"; fi   # results go where the Drive connector can open them
FROM="$DEST"; BASE=""   # <job>/<NAME>.over.json with "base": "<job>/<name>" = a new version of a finished Short: reads, picture and timeline come from the base, only what the file names changes, results go to NAME
if rclone copyto "$SRC/$NAME.over.json" "$W/over.json" -q 2>/dev/null; then BASE=$(jq -r .base "$W/over.json"); FROM="gdsafe:PX_build/$BASE"; fi
rclone copyto "$FROM/day.json" "$W/day.json" -q 2>/dev/null || rclone copyto "gdsafe:PX_build/${BASE:-$JOB/$NAME}.day.json" "$W/day.json" -q
[ -z "$BASE" ] || { jq -s '.[0]*.[1]' "$W/day.json" "$W/over.json" > "$W/d2.json"; mv "$W/d2.json" "$W/day.json"; }
P="python -W ignore"; PIP="pip -q install"; ids() { rclone lsjson "$1" --files-only | jq -r '.[]|"ID \(.ID) \(.Size) \(.Name)"'; }   # open these with the Drive connector
get() { rclone copy "$FROM" "$W" --include "$1" -q; }
reads() { F=$(jq -r '.voice.reads_from // ""' "$W/day.json"); [ -d "$W/reads" ] || if [ -n "$F" ]; then rclone copy "gdsafe:PX_build/$F" "$W/reads" -q; else get "reads/**"; fi; }
plan() { [ -f "$W/plan.json" ] || for q in "gdsafe:PX_build/$(jq -r '.voice.plan_from // "none"' "$W/day.json")" "$FROM/plan.json" "gd:PX_build/${BASE:-none}/plan.json" "vb2drive:BUILDS/_gd/PX_build/${BASE:-none}/plan.json" "$DEST/plan.json" "$SRC/$NAME.plan.json" "gd:PX_build/$JOB/$NAME/plan.json" "vb2drive:BUILDS/_gd/PX_build/$JOB/$NAME/plan.json"; do rclone copyto "$q" "$W/plan.json" -q 2>/dev/null && break; done; }
retake() { reads; plan; bash "$S/../voice/listen/setup.sh" >/dev/null; (cd "$W"; $P "$S/retake.py" "$S/../voice/voice_check.py" "$@"); }   # takes of all lines picked together: no jumps between high and low
[ "$STEP" = render ] || { command -v ffmpeg >/dev/null || (sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg) >/dev/null; }
case $STEP in
reads) $PIP torch torchaudio --index-url https://download.pytorch.org/whl/cpu; $PIP qwen-tts faster-whisper soundfile librosa; sudo apt-get -qq install -y sox libsox-dev >/dev/null
  cd "$W"; $P "$S/short.py" job; mkdir -p refs; rclone copy "gdsafe:PX_build/${VOICE_FROM:-vb_pro_1228}/refs" refs --include 'cole.wav' -q; $P "$S/reads.py" job.json reads "$I";;
pick) $PIP torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu; $PIP "transformers<5" praat-parselmouth soundfile librosa scipy; F=$(jq -r '.voice.reads_from // ""' "$W/day.json"); if [ -n "$F" ]; then rclone copy "gdsafe:PX_build/$F" "$W/reads" -q; else get "reads/**"; fi
  $P voice/voice_check.py "$W/reads" --out "$W/rep.json" --top 3 | grep -E "^LINES|^FILE"; cd "$W"; $P "$S/short.py" pick | grep -E "PICK|WARN|^T "; [ "$(jq -r '.retake' day.json)" = false ] || { cp vo_only.wav vo_before.wav; retake | tee retake.txt; cp retake.txt vo_before.wav up/ 2>/dev/null || true; }; mkdir -p up; cp -L tl_use.json plan.json lines.json rep.json vo.npz vo_only.wav up/; ffmpeg -v error -y -i vo_only.wav -b:a 160k up/voice.mp3; rclone copy up "$SEE" -q; ids "$SEE";;
render) KIT=$(jq -r .render.kit "$W/day.json"); CMD=$(jq -r .render.command "$W/day.json"); sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1 >/dev/null; $PIP bpy==5.3.1 pillow numpy scipy opencv-python-headless
  mkdir -p k/models k/out; rclone copyto "$SRC/$KIT" kit.tgz -q; tar -xzf kit.tgz -C k; rclone copyto "$DEST/tl_use.json" k/tl_use.json -q; [ -f k/models.txt ] && python vb3d/get_models.py k/models.txt k/models; cd k; SHARD=$I NSHARDS=$N PUSH="$DEST/raw" python $CMD 2>&1 | grep -vE "INFO: (Blender create|Data are)|Saved:" || true; rclone copy out "$DEST/raw" -q;;
dry) $PIP torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu; $PIP "transformers<5" soundfile librosa scipy; for f in tl_use.json vo.npz; do rclone copyto "$FROM/$f" "$W/$f" -q || rclone copyto "$SEE/$f" "$W/$f" -q; done; retake dry;;
finish) $PIP torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu; $PIP "transformers<5" praat-parselmouth faster-whisper "av<15" soundfile librosa scipy opencv-python-headless pillow
  for f in tl_use.json vo.npz vo_only.wav lines.json; do rclone copyto "$FROM/$f" "$W/$f" -q || [ $f = vo_only.wav ]; done
  U=$(jq -r '.inputs.raw_url // ""' "$GITHUB_EVENT_PATH"); if [ -n "$U" ]; then echo "::add-mask::$U"; curl -fsS -o "$W/raw.mp4" "$U"; else RF=$(jq -r '.render.raw_from // ""' "$W/day.json"); if [ -n "$RF" ]; then rclone copy "gdsafe:PX_build/$RF" "$W/raw" -q; else get "raw/**"; fi; fi   # render.raw_from = "<job>/<name>/raw": pieces of an earlier run
  rclone copyto "gdsafe:PX_build/$(jq -r .music "$W/day.json")" "$W/music.mp3" -q 2>/dev/null || ffmpeg -nostdin -v error -y -i "$W/raw.mp4" -vn -q:a 0 "$W/music.mp3"   # not on the Drive: the film at raw_url may carry the music as its sound track
  if [ "$(jq -r '.retake // "" | if .=="" then "no" else "yes" end' "$W/day.json")" = yes ]; then retake; mkdir -p "$W/up"; (cd "$W"; cp vo_only.wav tl_use.json lines.json up/)
  elif jq -e '.swap' "$W/day.json" >/dev/null; then get "reads/**"; rclone copyto "$SRC/$NAME.plan.json" "$W/plan.json" -q || rclone copyto "gd:PX_build/$JOB/$NAME/plan.json" "$W/plan.json" -q || rclone copyto "vb2drive:BUILDS/_gd/PX_build/$JOB/$NAME/plan.json" "$W/plan.json" -q; (cd "$W"; $P "$S/swap.py" "$S/../voice/voice_check.py"; mkdir -p up; cp vo_only.wav tl_use.json lines.json up/); fi
  $P voice/voice_check.py "$W/vo_only.wav" --lines "$W/lines.json" --out "$W/rep_final.json" --top 1 | grep ^LINES; cd "$W"; $P "$S/short.py" frames mix cut cover sizes
  [ "${JUDGE:-0}" = 0 ] || $P "$S/../voice/view_judge.py" JUDGE.mp4 "$JUDGE" marks.json | grep -E "^models/" || true
  bash "$S/../voice/listen/setup.sh" >/dev/null; $P "$S/../voice/listen/listen.py" FINAL.mp4 --voice vo_only.wav --script lines.json --out LISTEN.json > LISTEN.txt 2>&1 || true; sed -E 's/"[^"]*"//g' LISTEN.txt | cut -c1-110; mkdir -p up; cp LISTEN.* up/   # hears the finished file like a viewer; words stay out of this public log
  R=0; $P "$S/short.py" check > check.log || R=$?; grep -E "^- (ok|FAIL)" check.log | cut -d: -f1; mkdir -p up; cp FINAL.part* FINAL.md5 SHEET.jpg COVER.jpg JUDGE.mp4 REPORT.md report.json hear.json mix.wav up/; cp marks.json upload.json up/ 2>/dev/null || true; rclone copy up "$SEE/out" -q; rclone copyto FINAL.mp4 "$SEE/out/FINAL.mp4" -q; ids "$SEE/out"; [ $R = 0 ] || echo "::warning::a check did not pass, read REPORT.md";;
esac
