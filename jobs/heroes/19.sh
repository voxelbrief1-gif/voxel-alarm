R=$PWD; bash px/wr.sh long_v8.json 2>&1 | grep -vE "read line|frame="; cd $R
R=$PWD; cd ../s; ls -l w_long_v8/out | awk '{print $5,$9}'
f=w_long_v8/out/PX_HEROES_long.mp4; [ -f $f ] || f=$(ls PX_HEROES_long.mp4); for s in v a; do ffprobe -v error -select_streams $s -show_entries stream=duration,nb_frames -of csv=p=0 $f; done
rm -f w_long_v8/l2.png; python3 $R/px/cutparts.py w_long_v8 PX_HEROES_long.mp4 3
ffmpeg -nostdin -v error -y -sseof -2.6 -i w_long_v8/out/PX_Part3.mp4 -vf "fps=2.5,scale=480:-2,tile=6x1" -frames:v 1 pe3v8.jpg; rclone copy . "gd:PX_build/$JOB/w/fc" --include "pe3v8.jpg" --max-depth 1 -q
mkdir -p dl_v8; cd dl_v8
LOCAL=../w_long_v8/out bash $R/px/deliver.sh "zip=covers_wide.zip;PX_Part3>PX_Part3_GTA_Heroes>wide3.jpg>95"
python3 $R/px/final_check.py out/PX_Part3_GTA_Heroes_small.mp4 ../w_long_v8 P3 2 384 || true; rclone copy . "gd:PX_build/$JOB/w/fc" --include "P3_*" -q
