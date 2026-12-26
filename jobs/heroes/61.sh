H=PX_build/$JOB; R=$PWD; cd ../s; sudo apt-get -qq install -y sox libsox-dev >/dev/null 2>&1; python3 -m venv q; q/bin/pip -q install torch torchaudio --index-url https://download.pytorch.org/whl/cpu; q/bin/pip -q install qwen-tts faster-whisper soundfile
rclone copyto "gd:$H/retake3.json" job3.json -q; mkdir -p refs rt3; rclone copy "gd:$H/design" refs --include "ref_*.wav" -q; date -u +%T
q/bin/python -W ignore $R/voice/qwen_reads.py job3.json rt3 0 2>&1 | grep -v Warn | tail -30; date -u +%T
python3 $R/px/lucia.py rt3; mkdir -p rt3m; for f in rt3/*.wav; do ffmpeg -nostdin -v error -y -i $f -b:a 64k rt3m/$(basename $f .wav).mp3; done; rclone copy rt3 "gd:$H/reads" -q; rclone copy rt3m "gd:$H/w/rt3m" -q
