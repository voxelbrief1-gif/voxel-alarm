# Instagram file of the full long: 1080p under 100 MB (two passes), own cover as the last 2 frames
import subprocess,os
run=lambda c:subprocess.run(c,shell=True,check=True); FI='vbsafe:BUILDS/PX_FINAL_2026-12-31_game_cheated'; J=os.environ['JOB']; os.makedirs('ig',exist_ok=True); os.makedirs('rv',exist_ok=True)
run(f'rclone copy {FI}/PX_Long_Game_Cheated.mp4 . -q; rclone copy gdsafe:PX_build/{J}/PX_THUMB_A.jpg . -q; sha256sum PX_Long_Game_Cheated.mp4')
VF='-filter_complex "[1:v]scale=1920:1080,setsar=1,format=yuv420p,trim=end_frame=2,setpts=N/30/TB[c];[0:v]setsar=1,format=yuv420p[v];[v][c]concat=n=2:v=1[o]" -map "[o]"'
C='ffmpeg -v error -y -i PX_Long_Game_Cheated.mp4 -loop 1 -framerate 30 -t 1 -i PX_THUMB_A.jpg '+VF+' -c:v libx264 -preset medium -b:v 1850k -maxrate 5M -bufsize 10M -g 60 -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709'
run(C+' -pass 1 -an -f null -'); run(C+' -map 0:a -pass 2 -c:a aac -b:a 128k -movflags +faststart ig/PX_Long_IG_small.mp4')
run('ls -la ig; cd ig && sha256sum *.mp4; ffprobe -v error -show_entries format=duration -of csv=p=0 PX_Long_IG_small.mp4')
i=0
for t in ('41','60','214','300','330','374.40'): run(f'ffmpeg -v error -y -ss {t} -i ig/PX_Long_IG_small.mp4 -frames:v 1 -vf scale=960:540 rv/i{i}.png'); i+=1
run(f'ffmpeg -v error -y -i rv/i%d.png -vf tile=2x3 -frames:v 1 -q:v 3 igsheet.jpg; rclone copy ig {FI} -q; rclone copy igsheet.jpg gdsafe:PX_build/{J}/rev2 -q')
