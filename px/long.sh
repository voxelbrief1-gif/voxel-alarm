# bash px/long.sh SPECNAME : own scenes from the Drive, render, parts, pictures of the part ends, voice check
K=$1; R=$GITHUB_WORKSPACE; mkdir -p ../s/c; rclone copy "vb2drive:BUILDS/PX_$JOB/fb" ../s/c -q --transfers 8
bash px/wr.sh $K.json; cd ../s; python3 $R/px/cutparts.py w_$K PX_HEROES_long.mp4; rclone copy w_$K/out "vb3drive:BUILDS/PX_$JOB/out" --include "PX_Part*.mp4" -q
for k in 1 2 3; do ffmpeg -nostdin -v error -y -sseof -2.6 -i w_$K/out/PX_Part$k.mp4 -vf "fps=2.5,scale=480:-2,tile=6x1" -frames:v 1 pe$k.jpg; done; rclone copy . "vb2drive:BUILDS/PX_$JOB/look_$K" --include "pe?.jpg" --max-depth 1 -q; cd $R; bash px/vc.sh $K "vo mix"
