# swap.py [voice_check.py]: day file "swap": ["F2","G1"] -> these lines are taken from the read whose OWN line passes the voice check best.
# The timeline of the picture stays: same start, same length (atempo .95 to 1.08), so nothing has to be rendered again. Prints numbers only.
import json,os,sys,glob,shutil,subprocess,re,numpy as np,soundfile as sf
import short as S; from snd import SR
D=S.D; SW=D.get('swap') or sys.exit(0); VC=sys.argv[1]; P=json.load(open('plan.json')); TL=json.load(open('tl_use.json')); vo=dict(np.load('vo.npz')); ID={P['scene'][k]:k for k in P['scene']}; W=os.getcwd()
shutil.rmtree('sw',ignore_errors=True); os.makedirs('sw/cand'); C={}
def trim(k,f,a,n,tp):
    "one line cut from one read exactly as vo.py does it"
    d='sw/t'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); w,h=S.align(PART,json.load(open(f))['words'])
    if h<.97: return None
    json.dump({'words':w},open(d+'/r.json','w')); os.symlink(os.path.abspath(f[:-5]+'.wav'),d+'/r.wav')
    json.dump(dict(P,start=0,lines=[[k,'r',a,n]],gap={k:0},tempo={'*':tp},scene={k:P['scene'][k]}),open(d+'/plan.json','w'))
    r=subprocess.run([sys.executable,'-W','ignore',S.H+'/vo.py'],cwd=d,env=dict(os.environ,PYTHONPATH=S.H),capture_output=True,text=True)
    if r.returncode: print('SWAP skip',os.path.basename(f),r.stderr.strip().splitlines()[-1][:120]); return None
    return dict(np.load(d+'/vo.npz'))[k],json.load(open(d+'/tl_use.json'))['lines'][k]['words']
for sh in SW:
    k=ID[sh]; PART=next(p for p in D['script'] if any(x[0]==sh for x in p[1])); _,_,a,n=next(l for l in P['lines'] if l[0]==k); old=len(vo[k])/SR; sf.write(f'sw/cand/{sh}__now.wav',vo[k],SR)
    for f in sorted(glob.glob(f'reads/{PART[0]}_*.json')):
        q=trim(k,f,a,n,1.0)
        if q is None: continue
        tp=float(np.clip(len(q[0])/SR/old,.95,1.08)); q=trim(k,f,a,n,tp); d=len(q[0])/SR
        r=os.path.basename(f)[:-5]; print('SWAP',sh,r,'tempo %.2f length %.2f of %.2f'%(tp,d,old),'' if abs(d-old)<=.06 else '(too long or short)')
        if abs(d-old)<=.06: C[f'{sh}__{r}']=q; sf.write(f'sw/cand/{sh}__{r}.wav',q[0],SR)
subprocess.run([sys.executable,'-W','ignore',VC,'sw/cand','--out','sw/rep.json','--top','0'],check=True,stdout=subprocess.DEVNULL); R=json.load(open('sw/rep.json'))['lines']; real={v['from']:v['real'] for v in R.values()}
for sh in SW:
    k=ID[sh]; L=TL['lines'][k]; c={n:v for n,v in real.items() if n.startswith(sh+'__')}; print('SWAP marks',sh,' '.join('%s %.2f'%(n.split('__')[1],v) for n,v in sorted(c.items(),key=lambda z:-z[1])))
    if not c: print('SWAP',sh,'too short to mark, stays'); continue
    if c.get(sh+'__now',0)>=D.get('swap_below',2): print('SWAP',sh,'passes already'); continue
    b=max(c,key=c.get)
    if b.endswith('__now'): print('SWAP',sh,'stays'); continue
    x,w=C[b]; s=L['s']; x=x*np.sqrt((vo[k]**2).mean()/(x**2).mean()); vo[k]=x; L['e']=round(s+len(x)/SR,4); L['words']=[[q[0],round(s+q[1],3),round(s+q[2],3)] for q in w]; print('SWAP',sh,'->',b.split('__')[1])
N=int(TL['T']*SR); Y=np.zeros(N+SR)
for k in vo: i=int(TL['lines'][k]['s']*SR); Y[i:i+len(vo[k])]+=vo[k]
np.savez('vo.npz',**vo); sf.write('vo_only.wav',Y[:N],SR); json.dump(TL,open('tl_use.json','w'),indent=0); json.dump([[l['s'],l['e'],' '.join(q[0] for q in l['words'])] for l in TL['lines'].values()],open('lines.json','w'))
