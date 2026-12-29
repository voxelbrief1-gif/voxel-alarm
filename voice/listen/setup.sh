#!/usr/bin/env bash
# Gets the models of listen.py (about 600 MB, under a minute): bash setup.sh   -> /tmp/listen_models (or $LISTEN_MODELS). Checked by sha256. Free, commercial use allowed (licences: listen.py).
set -euo pipefail; D="${LISTEN_MODELS:-/tmp/listen_models}"; [ -f "$D/ok" ] && { echo "ready: $D"; exit 0; }
python3 -m pip install -q "sherpa-onnx==2.0.4" "onnxruntime==1.29.0" kaldi-native-fbank "praat-parselmouth==0.4.7" numpy scipy 2>&1 | grep -v WARN || true
command -v ffmpeg >/dev/null || { sudo apt-get -qq update; sudo apt-get -qq install -y ffmpeg; } >/dev/null
U=https://github.com/k2-fsa/sherpa-onnx/releases/download; mkdir -p "$D"/{asr,spk,split,t}; cd "$D/t"
get() { curl -fsSL --retry 3 -o "$2" "$U/$1"; echo "$3  $2" | sha256sum -c --quiet; }
get asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 a.tb 32138e576b4f074155bb3c51f3a7c242c741948b5fce2c6e670cfbf43ccd4775 &
get source-separation-models/sherpa-onnx-spleeter-2stems.tar.bz2 s.tb e26401d9c1801f43c0229731d78d32c2e80085e3aceedeb25f29d2de5fa68ca2 &
get speaker-recongition-models/3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx ../spk/campplus.onnx 98daf9bcf1c8abf3db374fec4c27a5eda7c58705bb3f180d057b085a72a88bb5 &
get speaker-recongition-models/3dspeaker_speech_eres2net_sv_en_voxceleb_16k.onnx ../spk/eres2net.onnx c4947caf150b8502fdd75bbe4089b971ab1ec42e90ee3ba547faca2cde44d9ee &
for j in $(jobs -p); do wait "$j"; done
tar xjf a.tb --strip-components=1 -C ../asr; tar xjf s.tb --strip-components=1 -C ../split; cd ..; rm -rf t; touch ok; echo "ready: $D"
