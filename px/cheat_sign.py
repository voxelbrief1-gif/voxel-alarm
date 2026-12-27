# full-size stills of the finished parts: args = part:second,part:second
import subprocess,sys,os
run=lambda c:subprocess.run(c,shell=True,check=True); FI='vbsafe:BUILDS/PX_FINAL_2026-12-31_game_cheated'; os.makedirs('rv',exist_ok=True)
run(f'rclone copy {FI} pt -q --include "PX_Part_*.mp4"; cd pt && sha256sum *.mp4')
for i,x in enumerate(sys.argv[1].split(',')): p,t=x.split(':'); run(f'ffmpeg -v error -y -ss {t} -i pt/PX_Part_{p}.mp4 -frames:v 1 -vf scale=960:540 rv/g{i:02d}.png')
run(f'ffmpeg -v error -y -i rv/g%02d.png -vf tile=2x5 -frames:v 1 -q:v 3 signs.jpg; rclone copy signs.jpg gdsafe:PX_build/{os.environ["JOB"]}/rev2 -q')
