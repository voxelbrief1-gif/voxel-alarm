import sys,importlib,time
from anim import *
# rk.py outdir scale spp A-B[:step],n,... : global frames of the whole Short
SEG=[('ch',0,0,28,0),('ch',28,28,32,1),('jp',60,0,45,0),('bx',105,0,44,0),('bx',149,44,31,1),('bx',180,75,23,0),('bx',203,98,33,2),('bx',236,131,34,3),('df',270,0,32,0),('df',302,32,31,1),('df',333,63,27,0)]   # module, global start, local start, length, camera
a=sys.argv; fr=[]
for p in a[4].split(','):
    if '-' in p: r,_,st=p.partition(':'); x,y=map(int,r.split('-')); fr+=list(range(x,y+1,int(st or 1)))
    else: fr.append(int(p))
os.makedirs(a[1],exist_ok=True); t=time.time()
for sc,g0,l0,n,cam_ in SEG:
    F=[f for f in fr if g0<=f<g0+n and not os.path.exists(f'{a[1]}/{f:04d}.png')]
    if not F: continue
    import chars,cars; chars.MESH.clear(); cars._T.clear(); s=reset(1080,1920,int(a[3]),float(a[2])); importlib.import_module('sc_'+sc).build(cam_); linear(); blur(.35)
    if s.cycles.samples<20: s.cycles.adaptive_threshold=.1; s.cycles.max_bounces=3
    for f in F: s.frame_set(f-g0+l0); render(f'{os.path.abspath(a[1])}/{f:04d}.png'); print('F',f,round(time.time()-t,1),flush=True)
