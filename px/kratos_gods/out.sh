# bash out.sh yt|ig|p1|p2|p3 : picture, then sound on it
set -e; k=$1; F=final; mkdir -p $F tmpo; export OMP_NUM_THREADS=1
case $k in yt) CRF=17 PRE=medium python3 long.py tl_long.json tmpo/yt.mp4;; ig) CAP=1 COVER=final/PX_L_thumb_A.jpg CRF=16 PRE=veryfast python3 long.py tl_long.json tmpo/ig0.mp4; for p in 1 2; do ffmpeg -v error -y -i tmpo/ig0.mp4 -c:v libx264 -preset medium -b:v 1950k -maxrate 6M -bufsize 12M -pass $p -passlogfile tmpo/pl -pix_fmt yuv420p tmpo/ig.mp4; done;; p*) n=${k#p}; CAP=1 PART=$n COVER=final/PX_P${n}_cover.jpg CRF=${Q:-18} PRE=medium python3 long.py tl_parts.json tmpo/$k.mp4;; esac
python3 - $k <<'P'
import sys,json,soundfile as sf,numpy as np,subprocess
k=sys.argv[1]; T=json.load(open('tl_long.json' if k in('yt','ig') else 'tl_parts.json')); C=T['chapters']+[T['T']]; x,s=sf.read('mix_long.wav'); r=lambda v:round(v*30)/30
a,b=(0,T['T']) if k in('yt','ig') else (r(C[int(k[1])-1]) if k!='p1' else 0,r(C[int(k[1])])); y=x[int(a*s):int(b*s)].copy()
if k[0]=='p': f=int(.35*s); y[-f:]*=np.linspace(1,0,f)[:,None]; g=int(.03*s); y[:g]*=np.linspace(0,1,g)[:,None]
if k!='yt': y=np.vstack([y,np.zeros((int(2/30*s),2))])
sf.write(f'tmpo/{k}.wav',y,s); o={'yt':'PX_L_Gods','ig':'PX_L_Gods_IG_FB'}.get(k,f'PX_Part{k[1]}_Gods')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'tmpo/{k}.mp4','-i',f'tmpo/{k}.wav','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',f'final/{o}.mp4'],check=True); print('ok',o)
P
