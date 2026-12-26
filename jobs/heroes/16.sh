R=$PWD; pip -q install transformers huggingface_hub torch --extra-index-url https://download.pytorch.org/whl/cpu 2>&1 | tail -1; mkdir -p ../s/fc7; cd ../s/fc7; D=vb2drive:BUILDS/PX_FINAL_2026-12-27
rclone copy "$D" . --include "PX_L_Every*" -q; ls -l
f=PX_L_Every_GTA_Hero.mp4; ffmpeg -nostdin -hide_banner -i $f -vf "blackdetect=d=0.15:pix_th=0.06,freezedetect=n=0.0006:d=1.2" -an -f null - 2>&1 | grep -oE "black_start:[0-9.]+|black_duration:[0-9.]+|freeze_(start|duration): [0-9.]+|Error.*" | paste -sd' '
python3 $R/px/final_check.py $f ../w_long_v7 M 2 384
python3 $R/px/qc_speech.py ../w_long_v7 $f; cp ../w_long_v7/out/qc_transcript.txt M_words.txt; cp ../w_long_v7/out/timing.json M_timing.json; cp PX_L_Every_GTA_Hero.srt M_long.srt
rclone copy . "gd:PX_build/$JOB/w/fc" --include "M_*" -q
