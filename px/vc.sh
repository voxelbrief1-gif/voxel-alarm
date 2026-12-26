# bash px/vc.sh WORK_NAME : how human the finished voice track sounds (mark to pass 0.40), line by line
R=$GITHUB_WORKSPACE; cd ../s; [ -x vq/bin/python ] || { python3 -m venv vq; vq/bin/pip -q install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu; vq/bin/pip -q install "transformers<5" praat-parselmouth soundfile; }
for a in ${2:-vo mix}; do echo "== $a"; vq/bin/python -W ignore $R/voice/voice_check.py w_$1/out/$a.wav --out vc_$1_$a.json --top 6 2>&1 | tail -14; done
