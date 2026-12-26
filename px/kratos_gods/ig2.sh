ffmpeg -v error -y -i tmpo/ig0.mp4 -c:v libx264 -preset medium -b:v 1950k -maxrate 6M -bufsize 12M -pass 2 -passlogfile tmpo/pl -pix_fmt yuv420p tmpo/ig.mp4 && python3 - <<'P'
import json,soundfile as sf,numpy as np,subprocess
x,s=sf.read('mix_long.wav'); T=json.load(open('tl_long.json'))['T']; y=np.vstack([x[:int(T*s)],np.zeros((int(2/30*s),2))]); sf.write('tmpo/ig.wav',y,s)
subprocess.run('ffmpeg -v error -y -i tmpo/ig.mp4 -i tmpo/ig.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart final/PX_L_Gods_IG_FB.mp4'.split(),check=True)
P
echo d > enc.done
