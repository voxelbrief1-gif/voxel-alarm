import sys,importlib,time
from anim import *
# rk2.py module outdir scale spp A-B[:step],n,...
a=sys.argv; M=importlib.import_module(a[1]); fr=[]
for p in a[5].split(','):
    if '-' in p: r,_,st=p.partition(':'); x,y=map(int,r.split('-')); fr+=list(range(x,y+1,int(st or 1)))
    else: fr.append(int(p))
os.makedirs(a[2],exist_ok=True); t=time.time()
for sc,g0,l0,n,k in M.SEG:
    F=[f for f in fr if g0<=f<g0+n and not os.path.exists(f'{a[2]}/{f:04d}.png')]
    if not F: continue
    import chars,cars; chars.MESH.clear(); cars._T.clear(); s=reset(1080,1920,int(a[4]),float(a[3])); M.B[sc](k); linear(); blur(.35)
    if s.cycles.samples<20: s.cycles.adaptive_threshold=.1; s.cycles.max_bounces=3
    for f in F: s.frame_set(f-g0+l0); render(f'{os.path.abspath(a[2])}/{f:04d}.png'); print('F',f,round(time.time()-t,1),flush=True)
