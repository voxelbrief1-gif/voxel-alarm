# retake.py voice_check.py [dry]: picks the takes of ALL lines together, so the voice doesn't jump between high and low (user, Dec 30 2026). The timeline of the picture stays: every line starts where it started.
# For each line every read is trimmed as vo.py does it, brought to the old length (tempo .94 to 1.10), measured (pitch, same person, real voice); a shortest-path search then takes the row of takes with the smallest jumps. Never pitch shift.
import json,os,sys,glob,shutil,subprocess,numpy as np,soundfile as sf,librosa
import short as S; from snd import SR; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'listen')); import feat as F
from concurrent.futures import ThreadPoolExecutor
D=S.D; VC=sys.argv[1]; DRY='dry' in sys.argv[2:]; P=json.load(open('plan.json')); TL=json.load(open('tl_use.json')); vo=dict(np.load('vo.npz')); K=[l[0] for l in P['lines']]; O=D.get('retake') or {}; O=O if isinstance(O,dict) else {}; T=TL['T']; NEW=[k for k in K if P['scene'][k] in O.get('new',[])]   # retake.new = lines with new words: the old take can't stay
for l in P['lines']:
    for p_ in D['script']:
        i=0
        for sh,t in p_[1]:
            c=len([w for w in t.split() if S.nm(w)])
            if sh==P['scene'][l[0]]: l[2],l[3]=i,c
            i+=c
SPK=[F.Spk('%s/spk/%s.onnx'%(os.environ.get('LISTEN_MODELS','/tmp/listen_models'),q)) for q in('campplus','eres2net')]; shutil.rmtree('rt',ignore_errors=True); os.makedirs('rt/cand')
nxt={k:(TL['lines'][K[i+1]]['s'] if i+1<len(K) else T) for i,k in enumerate(K)}
def trim(k,f,part,a,n,tp,tag):
    d='rt/t_%s'%tag; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); w,h=S.align(part,json.load(open(f))['words'])
    if h<.97: return None
    json.dump({'words':w},open(d+'/r.json','w')); os.symlink(os.path.abspath(f[:-5]+'.wav'),d+'/r.wav'); json.dump(dict(P,start=0,lines=[[k,'r',a,n]],gap={k:0},tempo={'*':tp},scene={k:P['scene'][k]}),open(d+'/plan.json','w'))
    r=subprocess.run([sys.executable,'-W','ignore',S.H+'/vo.py'],cwd=d,env=dict(os.environ,PYTHONPATH=S.H,TMPDIR=os.path.abspath(d)),capture_output=True,text=True)
    return None if r.returncode else (dict(np.load(d+'/vo.npz'))[k],json.load(open(d+'/tl_use.json'))['lines'][k]['words'])
def lvl(x): e=np.sort(F.env(x.astype('f8')[::3])**2); return 10*np.log10(e[len(e)//3:].mean()+1e-12)
def look(x):
    y=librosa.resample(x.astype('f4'),orig_sr=SR,target_sr=16000).astype('f8'); y=y/max(1e-6,np.abs(y).max())*.7; f0,_=F.pitch(y); v=f0[f0>0]
    if len(v)<8: return None
    st=12*np.log2(v/180.); return dict(all=float(np.median(st)),head=float(np.median(st[:90])),tail=float(np.median(st[-90:])),mel=float(np.std(st)),n=len(v),e=[m(np.pad(y,(0,max(0,8000-len(y))))) for m in SPK])
def one(j):
    k,part,a,n,f=j; old=len(vo[k])/SR; room=nxt[k]-TL['lines'][k]['s']-.05; r=os.path.basename(f)[:-5]; q=trim(k,f,part,a,n,1.0,k+r)
    if q is None: return
    tp=float(np.clip(len(q[0])/SR/old,.94,1.10)); q=trim(k,f,part,a,n,tp,k+r) if abs(tp-1)>.004 else q
    if q is None: return
    d=len(q[0])/SR; L=look(q[0])
    if d>max(old+.04,min(old+.18,room)) or d<old-.45 or L is None: return
    sf.write(f'rt/cand/{k}__{r}.wav',q[0],SR); return k,r,dict(x=q[0],w=q[1],tp=tp,d=d,**L)
J=[(k,next(p for p in D['script'] if any(x[0]==P['scene'][k] for x in p[1])),a,n,f) for k,_,a,n in P['lines'] for f in sorted(glob.glob('reads/%s_*.json'%next(p[0] for p in D['script'] if any(x[0]==P['scene'][k] for x in p[1]))))]
C={k:{} for k in K}
with ThreadPoolExecutor(4) as X:
    for z in X.map(one,J):
        if z: C[z[0]][z[1]]=z[2]
for k in K:
    if k in NEW: continue
    L=look(vo[k]); sf.write(f'rt/cand/{k}__now.wav',vo[k],SR); C[k]['now']=dict(x=vo[k],w=None,tp=1,d=len(vo[k])/SR,**(L or dict(all=0,head=0,tail=0,mel=0,n=0,e=None)))
subprocess.run([sys.executable,'-W','ignore',VC,'rt/cand','--out','rt/rep.json','--top','0'],check=True,stdout=subprocess.DEVNULL); real={v['from']:v['real'] for v in json.load(open('rt/rep.json'))['lines'].values()}
ref=[np.mean([c['e'][m] for k in K for c in C[k].values() if c['e'] is not None and c['n']>90],0) for m in range(2)]; ref=[r/np.linalg.norm(r) for r in ref]
def shift(k,c): return 0 if c['w'] is None or k in NEW else max(abs(q[1]-(z[1]-TL['lines'][k]['s'])) for q,z in zip(c['w'],TL['lines'][k]['words']))   # words against the picture
def own(k,r,mid):
    c=C[k][r]; q=real.get(f'{k}__{r}'); same=np.mean([c['e'][m]@ref[m] for m in range(2)]) if c['e'] is not None else .6
    return .16*max(0,abs(c['all']-mid)-1.5)**2*min(1.6,.5+c['n']/120)+(8*max(0,.45-q)+25*max(0,.40-q) if q is not None else .4)+3*max(0,shift(k,c)-.2)+8*max(0,.55-same)+6*max(0,abs(c['tp']-1)-.05)+.5*max(0,2.2-c['mel'])+(0 if r!='now' else -.05)
def step(p,c): j=.5*(c['all']-p['all'])+.5*(c['head']-p['tail']); return .22*max(0,abs(j)-2)**2
best=None
for mid in [O['mid']] if 'mid' in O else np.arange(-2.5,2.6,.5):   # 156 to 208 Hz
    A={r:(own(K[0],r,mid),[r]) for r in C[K[0]]}
    for i in range(1,len(K)): A={r:min(((v+step(C[K[i-1]][p],C[K[i]][r])+own(K[i],r,mid),w+[r]) for p,(v,w) in A.items()),key=lambda z:z[0]) for r in C[K[i]]}
    v,w=min(((v+step(C[K[-1]][r],C[K[0]][w[0]]),w) for r,(v,w) in A.items()),key=lambda z:z[0])   # the loop: last line runs into the first
    if best is None or v+.25*abs(mid)<best[0]: best=(v+.25*abs(mid),w,mid)
W=best[1]; [W.__setitem__(K.index(k),O['take'][P['scene'][k]]) for k in K if P['scene'][k] in O.get('take',{})]
cost=lambda W,m:sum(own(k,r,m) for k,r in zip(K,W))+sum(step(C[a][p],C[b][q]) for a,p,b,q in zip(K,W,K[1:],W[1:])); now=['now' if 'now' in C[k] else W[i] for i,k in enumerate(K)]; sd=lambda W:float(np.sqrt(np.average([(C[k][r]['all']-np.average([C[q][z]['all'] for q,z in zip(K,W)],weights=[C[q][z]['n']+1 for q,z in zip(K,W)]))**2 for k,r in zip(K,W)],weights=[C[k][r]['n']+1 for k,r in zip(K,W)])))
print('RETAKE cost %.1f -> %.1f, wander %.1f -> %.1f, middle %d Hz, takes per line %s'%(cost(now,best[2]),cost(W,best[2]),sd(now),sd(W),180*2**(best[2]/12),[len(C[k]) for k in K]))
lv=np.median([lvl(vo[k]) for k in K])
for i,(k,r) in enumerate(zip(K,W)):
    c,o=C[k][r],C[k].get('now',C[k][r]); j=.5*(c['all']-C[K[i-1]][W[i-1]]['all'])+.5*(c['head']-C[K[i-1]][W[i-1]]['tail']); print('TAKE %-5s %-6s pitch %3d (was %3d) jump %+5.1f real %.2f tempo %.2f length %.2f (was %.2f) shift %.2f'%(P['scene'][k],r,180*2**(c['all']/12),180*2**(o['all']/12),j,real.get(f'{k}__{r}',-1),c['tp'],c['d'],o['d'],shift(k,c)))
    if real.get(f'{k}__{r}',1)<.42: print('     other takes of it:',' '.join('%s %d Hz real %.2f tempo %.2f'%(z,180*2**(q['all']/12),real.get(f'{k}__{z}',-1),q['tp']) for z,q in sorted(C[k].items(),key=lambda t:-real.get(f'{k}__{t[0]}',-1))[:6]))
    x=c['x']*10**((lv-lvl(c['x']))/20); L=TL['lines'][k]; vo[k]=x
    if c['w'] is not None: s=L['s']; L['e']=round(s+len(x)/SR,4); L['words']=[[q[0],round(s+q[1],3),round(s+q[2],3)] for q in c['w']]
if DRY: sys.exit(0)
N=int(T*SR); Y=np.zeros(N+SR)
for k in K: i=int(TL['lines'][k]['s']*SR); Y[i:i+len(vo[k])]+=vo[k]
np.savez('vo.npz',**vo); sf.write('vo_only.wav',Y[:N],SR); json.dump(TL,open('tl_use.json','w'),indent=0); json.dump([[l['s'],l['e'],' '.join(q[0] for q in l['words'])] for l in TL['lines'].values()],open('lines.json','w'))
