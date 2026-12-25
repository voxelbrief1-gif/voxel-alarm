# jobs.json = [[scene, outdir, index, u], ...]; env SHARD NSHARDS; python run2.py W H spp minutes
import sys,os,time,json; sys.path.insert(0,'.')
import bpy,parts,base
RW,RH,spp=map(int,sys.argv[1:4]); LIM=float(sys.argv[4])*60; I_=int(os.environ.get('SHARD',0)); N_=int(os.environ.get('NSHARDS',1)); T0_=time.time()
JB=json.load(open('jobs.json')); GA=bool(os.environ.get('GITHUB_ACTIONS')); DR=f"{os.environ.get('DEST') or 'gd:PX_build/'+str(os.environ.get('JOB'))}/out_{os.environ.get('OUTN') or os.environ.get('K','x').split('.')[0]}"
import subprocess,glob
done=set(json.load(open('done.json'))) if os.path.exists('done.json') else set()
if GA:
    if subprocess.run(f'echo ok > t.txt && rclone copyto t.txt {DR}/t_{I_}.txt -q && rclone deletefile {DR}/t_{I_}.txt -q',shell=True).returncode: sys.exit('STOP: cannot save to the Drive')
    subprocess.run(f'mkdir -p dn && rclone copy {DR} dn --include "done_*.json" -q',shell=True)
    for f in glob.glob('dn/done_*.json'): done|=set(json.load(open(f)))
# the split is made on the full list, so shards that start at different times still agree
# cost aware split: contiguous blocks of the scene-sorted list, balanced by weight
WT={'crowd':2.2,'xmas_open':1.7,'xmas_open_b':1.4,'xmas_flip':1.6,'xmas_back':1.6,'kid_look':1.6,'kid_shrug':1.6,'kid_stick':1.6,'sd_many':1.6,'devs':1.6,'houses_many':1.5,'closet_man':1.3,'bike_kid':1.2}
JB.sort(key=lambda j:(j[0],j[1],j[2])); w=[WT.get(j[0],1) for j in JB]; tot=sum(w); acc=0; MINE=[]
for j,x in zip(JB,w):
    if int(acc/tot*N_)==I_: MINE.append(j)
    acc+=x
# parts of an earlier run that already saved their frames: PREV="18:7,12" (number of parts in that run : finished ones)
if os.environ.get('PREV'):
    pn,pd=os.environ['PREV'].split(':'); pd={int(x) for x in pd.split(',')}; acc=0
    for j,x in zip(JB,w):
        if int(acc/tot*int(pn)) in pd: done.add(f'{j[1]}/{j[2]:03d}')
        acc+=x
_n=len(MINE); MINE=[j for j in MINE if f'{j[1]}/{j[2]:03d}' not in done]; print('already saved',_n-len(MINE))
from scenes5 import *
VV=json.load(open('vv.json')) if os.path.exists('vv.json') else {}   # 9:16 view of each shot: lens factor start/end, sideways shift start/end
UR=json.load(open('ur.json')) if os.path.exists('ur.json') else {}
def vk(d,u):
    v=VV.get(d)
    if not v: return None
    a,b=UR[d]; e=min(1,max(0,(u-a)/max(1e-6,b-a))); return (v[0]+(v[1]-v[0])*e,v[2]+(v[3]-v[2])*e,v[4] if len(v)>4 else 0)
PK=[]; PN=[int(time.time())]; TP=[time.time()]
def pack():
    # finished frames go to the private Drive every few minutes, so a stop never loses them
    if not PK or not GA: return
    n=f'pk{I_:02d}_{PN[0]}'; PN[0]+=1; open('l.txt','w').write('\n'.join(p+'.jpg' for p in PK)); json.dump(PK,open(f'done_{n}.json','w'))
    r=subprocess.run(f'tar -C out -cf {n}.tar.00 -T l.txt && rclone copy {n}.tar.00 {DR} -q && rclone copy done_{n}.json {DR} -q && rm {n}.tar.00',shell=True); print('SAVED' if r.returncode==0 else 'SAVE FAILED',len(PK),flush=True)
    if r.returncode==0:
        for p in PK: os.remove(f'out/{p}.jpg')
        PK.clear()
    TP[0]=time.time()
SP=[]; cur=None; print('mine',len(MINE),flush=True)
for n,d,i,u in MINE:
    if time.time()-T0_>LIM: print('time limit'); break
    if n!=cur:
        bpy.ops.wm.read_factory_settings(use_empty=True); parts.CAM=None; CAMX.clear(); eng(RW,RH,spp); c_=bpy.context.scene.cycles; c_.adaptive_threshold=.1; c_.max_bounces=4; c_.diffuse_bounces=2; c_.glossy_bounces=2; A=None; cur=n   # 8 samples at 900p looks the same as 20 at 720p and takes about half the time
        try: A=S[n]()
        except Exception: import traceback; traceback.print_exc()
    if A is None: continue
    t=time.time(); parts.VK=vk(d,u); A(u); sc_=bpy.context.scene; os.makedirs(f'out/{d}',exist_ok=True); sc_.render.image_settings.file_format='JPEG'; sc_.render.image_settings.quality=94; sc_.render.filepath=os.path.abspath(f'out/{d}/{i:03d}.jpg'); bpy.ops.render.render(write_still=True); print(d,i,round(time.time()-t,1),'s',flush=True); PK.append(f'{d}/{i:03d}'); SP.append(time.time()-t)
    if len(SP)==10: print('SPEED',round(sum(SP)/10,1),'s a frame, this part about',round(sum(SP)/10*len(MINE)/60),'min',flush=True)
    if time.time()-TP[0]>240: pack()
for _ in range(8):
    pack()
    if not PK or not GA: break
    time.sleep(90)   # Drive full: wait for space instead of losing the frames
print('LEFT UNSAVED',len(PK) if GA else 0); print('END',round(time.time()-T0_),'s')
