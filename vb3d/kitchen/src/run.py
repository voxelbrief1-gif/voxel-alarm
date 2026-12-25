import sys,importlib,time; a=sys.argv; mod=importlib.import_module('sc_'+a[1]); from anim import *
# run.py scene outdir scale spp frames("a-b:step" or "a,b,c") [shard n]
s=reset(1080,1920,int(a[4]),float(a[3])); mod.build(); linear(); blur()
fr=[]
for p in a[5].split(','):
    if '-' in p: r,_,st=p.partition(':'); x,y=map(int,r.split('-')); fr+=list(range(x,y+1,int(st or 1)))
    else: fr.append(int(p))
if len(a)>7: fr=fr[int(a[6])::int(a[7])]
if s.cycles.samples<16: s.cycles.adaptive_threshold=.1; s.cycles.max_bounces=3; s.cycles.transparent_max_bounces=12
os.makedirs(a[2],exist_ok=True); t=time.time()
for f in fr:
    if os.path.exists(f'{a[2]}/{f:04d}.png'): continue
    s.frame_set(f); render(f'{os.path.abspath(a[2])}/{f:04d}.png')
print('DONE',a[1],len(fr),'frames',round((time.time()-t)/max(1,len(fr)),2),'s each')
