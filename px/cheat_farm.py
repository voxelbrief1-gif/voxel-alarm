# one runner = a few shots of the long at full size (its share of shots.json), sub pictures averaged = real motion blur
import os,json,subprocess,hashlib,time
S=json.load(open('shots.json')); me,N=int(os.environ['SHARD']),int(os.environ['NSHARDS']); only=[x for x in os.environ.get('ONLY','').split(',') if x]
import sys
if len(sys.argv)>1: only=sys.argv[1].split(',')
S=[s for s in S if not only or s[0] in only]; W={'street':1.6,'court':1.6,'village':1.0,'arcade':1.1,'tactics':.8,'dock':.8,'room':.7,'studio':.6}
cost=lambda s:s[3]['dur']*s[3]['sub']*W.get(s[3].get('place'),1.0)*(1+.05*len(s[3].get('act',[]))); L=[[] for _ in range(N)]; T=[0]*N
for s in sorted(S,key=lambda s:-cost(s)): i=T.index(min(T)); L[i].append(s); T[i]+=cost(s)
run=lambda c:subprocess.run(c,shell=True,check=True)
run('sudo apt-get -qq install -y xvfb mesa-vulkan-drivers libgl1-mesa-dri libegl1 libxcursor1 libxinerama1 libxrandr2 libxi6 >/dev/null 2>&1')
Z='Godot_v4.4.1-stable_linux.x86_64'; run(f'curl -sL -o g.zip https://github.com/godotengine/godot/releases/download/4.4.1-stable/{Z}.zip')
assert hashlib.sha512(open('g.zip','rb').read()).hexdigest()==open('godot.sha512').read().split()[0]; run('unzip -q -o g.zip'); p=os.getcwd()
run("sed -i 's/viewport_width=1080/viewport_width=1920/;s/viewport_height=1920/viewport_height=1080/' game/project.godot")
push=lambda:subprocess.run(f"rclone copy out 'vbpool:BUILDS/PX_build/{os.environ['JOB']}/out_{os.environ['K'].split('.')[0]}' -q",shell=True)
for s in L[me]:
    n=s[0]; c=dict(s[3]); SUB=c.get('sub',4); t0=time.time(); json.dump(c,open('shot.json','w')); scn=c['scene']
    run(f'cd game && timeout 5400 xvfb-run -a -s "-screen 0 1920x1080x24" {p}/{Z} --path . {scn} --rendering-driver vulkan --audio-driver Dummy --fixed-fps {SUB*30} --write-movie {p}/s.avi -- shot={p}/shot.json 2>&1 | grep -E "SCRIPT ERROR|res://" | head -4; true')
    w=' '.join(['1']*SUB); W0=SUB if 'show' in scn else 0; run(f'ffmpeg -v error -y -i s.avi -vf "trim=start_frame={W0},setpts=PTS-STARTPTS,tmix=frames={SUB}:weights=\'{w}\',select=\'eq(mod(n\\,{SUB})\\,{SUB-1})\',setpts=N/30/TB" -r 30 -an -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p out/{n}.mp4')
    print(n,subprocess.run(f'ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 out/{n}.mp4',shell=True,capture_output=True,text=True).stdout.strip(),'frames, wanted',round(c['dur']*30),'%.0f s'%(time.time()-t0),flush=True); push()
