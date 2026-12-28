# reads -> trimmed lines on one timeline. plan.json: {"lines":[[name,read,first word,number of words],..],"gap":{..},"cap":..,"tempo":{..},"fix":{line:{i:word}}}
import json,sys,subprocess,numpy as np,soundfile as sf
from snd import SR,bp; import librosa
P=json.load(open('plan.json')); C={}
def take(r):
    if r not in C:
        x,_=librosa.load(r+'.wav',sr=SR,mono=True); x=bp(x,65,15500); q=np.sqrt((x[np.abs(x)>.02]**2).mean()); C[r]=(x*(10**(-19/20)/q),json.load(open(r+'.json'))['words'])
    return C[r]
env=lambda x:np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))
t=P.get('start',0); LN={}; SH=[]; V={}; F=1/30
for li,(k,r,a,n) in enumerate(P['lines']):
    x,W=take(r); b=a+n-1; e=env(x); th=e.max()*10**(-36/20)
    def cutpt(i):   # quietest spot between word i-1 and word i
        if i<=0: return 0
        if i>=len(W): return len(x)
        A=int((W[i-1][1]*.35+W[i-1][2]*.65)*SR); B=int((W[i][1]+.12)*SR); z=e[A:B]; m=np.where(z<=z.min()*1.3+1e-6)[0]; return A+int(m[len(m)//2])
    Q=P.get('force',{}).get(k,{}); W=[list(q) for q in W]
    for i,v in Q.get('w',{}).items(): W[int(i)][1:]=v
    c0,c1=cutpt(a),int(Q['c1']*SR) if 'c1' in Q else cutpt(b+1); on=np.where(e[c0:c1]>th)[0]; of=np.where(e[c0:c1]>e.max()*10**(-29/20))[0]; f0=max(c0,c0+of[0]-int(.05*SR)); f1=min(c1,c0+on[-1]+int(.06*SR)); s=x[f0:f1].copy(); w=[[q[0],max(0,q[1]-f0/SR),min(len(s)/SR,q[2]-f0/SR)] for q in W[a:b+1]]
    cap=P['cap'].get(k,P['cap']['*']); 
    # inner pauses: never longer than cap
    q=env(s)<th*1.2; runs=[]; st=None
    for i,v in enumerate(list(q)+[False]):
        if v and st is None: st=i
        if not v and st is not None: runs.append((st,i)); st=None
    for st,en in reversed(runs):
        d=en-st-int(cap*SR)
        if d>240 and st>0:
            m0=st+int(cap*.5*SR); u=np.linspace(0,1,240); s=np.concatenate([s[:m0],s[m0:m0+240]*(1-u)+s[m0+d:m0+d+240]*u,s[m0+d+240:]]); 
            for z in w:
                for j in(1,2):
                    if z[j]*SR>=en-600: z[j]-=d/SR
                    elif z[j]*SR>m0: z[j]=m0/SR
    # word edges next to a silence snap to the sound
    q=env(s)<th*1.2; st=None; ed=[]
    for i,v in enumerate(list(q)+[False]):
        if v and st is None: st=i
        if not v and st is not None:
            if i-st>.07*SR and st>0: ed.append((st/SR,i/SR))
            st=None
    for A,B in ed:
        i=min(range(len(w)),key=lambda i:abs(w[i][1]-B))
        if i and abs(w[i][1]-B)<.30: w[i][1]=B; w[i-1][2]=max(w[i-1][1]+.1,min(w[i-1][2],A)); w[i][2]=max(w[i][2],B+.12)
    tp=P['tempo'].get(k,P['tempo'].get('*',1))
    if abs(tp-1)>.004: sf.write('/tmp/a.wav',s,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/a.wav','-af',f'atempo={tp}','-c:a','pcm_f32le','/tmp/b.wav'],check=True); s,_=sf.read('/tmp/b.wav'); w=[[z[0],z[1]/tp,z[2]/tp] for z in w]
    m=int(.006*SR); s[:m]*=np.linspace(0,1,m); m=int(.03*SR); s[-m:]*=np.linspace(1,0,m); g=P['gain'].get(k,0); s=s*10**(g/20)
    if k in P.get('tail',{}): dB,sec=P['tail'][k]; n_=int(sec*SR); r_=np.ones(len(s)); q_=int(.06*SR); r_[-n_:]=10**(dB/20); r_[-n_-q_:-n_]=np.linspace(1,10**(dB/20),q_); s=s*r_
    LN[k]=dict(s=round(t,4),e=round(t+len(s)/SR,4),words=[[z[0],round(t+z[1],3),round(t+z[2],3)] for z in w]); V[k]=s; t0=t; t+=len(s)/SR+P['gap'][k]; SH.append([k,t0,t])
T=round(t/F)*F; sh=[]
for i,(k,a,b) in enumerate(SH): lead=P.get('lead',.10); A=0 if i==0 else round((a-lead)/F)*F; sh.append(['s'+k[1:],A,0,P['scene'][k]])
for i in range(len(sh)): sh[i][2]=sh[i+1][1] if i+1<len(sh) else T
mk={}; json.dump(dict(lines=LN,shots=sh,T=T,cost=P.get('cost',{})),open('tl_use.json','w'),indent=0); np.savez('vo.npz',**V)
print('T %.2f'%T); [print(s[0],'%.2f-%.2f (%.2f)'%(s[1],s[2],s[2]-s[1]),' '.join('%s@%.2f'%(w[0],w[1]) for w in LN['l'+s[0][1:]]['words'])) for s in sh]
N=int(T*SR); Y=np.zeros(N+SR); [Y.__setitem__(slice(int(LN[k]['s']*SR),int(LN[k]['s']*SR)+len(V[k])),Y[int(LN[k]['s']*SR):int(LN[k]['s']*SR)+len(V[k])]+V[k]) for k in V]; sf.write('vo_only.wav',Y[:N],SR)
