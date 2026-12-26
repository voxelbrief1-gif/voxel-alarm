R=$PWD; pip -q install transformers huggingface_hub torch --extra-index-url https://download.pytorch.org/whl/cpu 2>&1 | tail -1; mkdir -p ../s/fc; cd ../s/fc; D=vb2drive:BUILDS/PX_FINAL_2026-12-27
rclone copy "$D" . --include "PX_Short_GTA6_Boat*" -q
python3 $R/px/final_check.py PX_Short_GTA6_Boat.mp4 ../w_short_v5 S 2 330
python3 $R/px/qc_speech.py ../w_short_v5 PX_Short_GTA6_Boat.mp4; cp ../w_short_v5/out/qc_transcript.txt S_words.txt; rclone copy . "gd:PX_build/$JOB/w/fc" --include "S_*" -q
cd $R; bash px/vc.sh short_v5 "vo mix"
