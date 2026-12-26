R=$PWD; pip -q install transformers huggingface_hub torch --extra-index-url https://download.pytorch.org/whl/cpu 2>&1 | tail -1; mkdir -p ../s/fc; cd ../s/fc; D=vb2drive:BUILDS/PX_FINAL_2026-12-27
rclone copy "$D" . --include "PX_L_Every*" --include "PX_Part*" --include "PX_Short_GTA6_Boat*" -q; ls -l
for f in *.mp4; do echo "== $f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)"; ffmpeg -nostdin -hide_banner -i $f -vf "blackdetect=d=0.15:pix_th=0.06,freezedetect=n=0.0006:d=1.2" -an -f null - 2>&1 | grep -oE "black_start:[0-9.]+|black_duration:[0-9.]+|freeze_(start|duration): [0-9.]+|Error.*" | paste -sd' '; done
python3 $R/px/final_check.py PX_L_Every_GTA_Hero.mp4 ../w_long_v5 L 2 384
cp ../w_long_v5/out/qc_transcript.txt L_words.txt 2>/dev/null; python3 $R/px/qc_speech.py ../w_long_v5 PX_L_Every_GTA_Hero.mp4; cp ../w_long_v5/out/qc_transcript.txt L_words.txt
rclone copy . "gd:PX_build/$JOB/w/fc" --include "L_*" -q
