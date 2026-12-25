import sys,importlib,time
from anim import *
# run_full.py scene(unused 'full') outdir scale spp A-B[:step] or list : global frames of the whole Short
SEG=[('a',0,0,75),('kw',75,0,75),('pt',150,0,90),('cr',240,0,72),('b',312,57,183)]
a=sys.argv; fr=[]
for p in a[5].split(','):
    if '-' in p: r,_,st=p.partition(':'); x,y=map(int,r.split('-')); fr+=list(range(x,y+1,int(st or 1)))
    else: fr.append(int(p))
os.makedirs(a[2],exist_ok=True); t=time.time()
for sc,g0,l0,n in SEG:
    F=[f for f in fr if g0<=f<g0+n and not os.path.exists(f'{a[2]}/{f:04d}.png')]
    if not F: continue
    import chars; chars.MESH.clear(); s=reset(1080,1920,int(a[4]),float(a[3])); importlib.import_module('sc_'+sc).build(); linear(); blur()
    if s.cycles.samples<16: s.cycles.adaptive_threshold=.1; s.cycles.max_bounces=3; s.cycles.transparent_max_bounces=12
    for f in F: s.frame_set(f-g0+l0); render(f'{os.path.abspath(a[2])}/{f:04d}.png')
print('DONE',len(fr),'frames',round((time.time()-t)/max(1,len(fr)),2),'s each')
