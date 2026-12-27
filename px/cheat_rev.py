# copy the small check files of the finished long to the job folder (gd is seen at once by the connector); args = extra shot times for full-size stills
import subprocess,sys,os
run=lambda c:subprocess.run(c,shell=True,check=True); FI='vbsafe:BUILDS/PX_FINAL_2026-12-31_game_cheated'
run(f'mkdir -p rv && rclone copy {FI} rv -q --include "sh_*.jpg" --include "checks.txt" --include "sums.txt" && rclone copy {FI}/pc rv -q --include "chk480*"')
run(f'rclone copy {FI} pt -q --include "PX_Part_*.mp4" && for i in 1 2 3; do ffmpeg -v error -y -i pt/PX_Part_$i.mp4 -vf "fps=1/5,scale=480:270,tile=5x6" -frames:v 1 -q:v 3 rv/rp_$i.jpg; ffprobe -v error -show_entries format=duration,size -of csv=p=0 pt/PX_Part_$i.mp4 >> rv/parts.txt; ffmpeg -v error -y -sseof -0.05 -i pt/PX_Part_$i.mp4 -frames:v 1 -vf scale=960:540 rv/last_$i.jpg; done')
run(f'ls -la rv; rclone copy rv gdsafe:PX_build/{os.environ["JOB"]}/rev -q')
