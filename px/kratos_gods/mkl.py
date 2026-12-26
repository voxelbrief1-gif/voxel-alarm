# The long's timeline: python3 mkl.py <takes folder> [picks.json]   |  python3 mkl.py fake   -> tl_long.json vo_long.wav cues.json final/PX_L.srt
import sys,json,glob,os,re,numpy as np,soundfile as sf,librosa
from script import L; from valign import *; from vid import *
D=sys.argv[1]; FAKE=D=='fake'; PK=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {}; SR=48000; C={}
if not FAKE:
    for f in sorted(glob.glob(D+'/p*_*.json')):
        m=re.match(r'(p\d+)_(\d)',os.path.basename(f)); C.setdefault(m[1],{})[int(m[2])]=json.load(open(f))
def pace(j): return len(j['words'])/max(.1,j['words'][-1][2]-j['words'][0][1])
def pick(i):
    if i in PK: return PK[i]
    f=lambda j:-abs(pace(j)-3.0)-abs(j.get('pitch',110)-110)/45+min(j.get('mel',3),4.5)*.08
    return max(C[i],key=lambda k:(round(C[i][k]['match'],2)>=max(v['match'] for v in C[i].values())-.03,f(C[i][k])))
GAP=dict(p02=.55,p05=.50,p08=.75,p09=.45,p10=.9,p11=.55,p12=1.0,p14=.6,p15=.55,p19=.6,p21=.9,p22=.55,p24=1.0,p28=.9,p30=.55,p32=.6,p34=.8,p36=.75); t=.12; P=[]; O=[]; ch=[]; last=0
for i,c,tx in L:
    if P: t+=GAP.get(i,.48)
    if c!=last: ch.append(0 if c==1 else round(t-.35,3)); last=c
    if FAKE: W=tx.split(); n=t; ws=[]; 
    if FAKE:
        for u in W: d=.095+.041*len(u); ws.append([u,round(n,3),round(n+d-.03,3)]); n+=d+((.47 if u is not W[-1] else 0) if u[-1] in '.?!:' else .13 if u[-1]==',' else 0)
        P.append(dict(id=i,a=round(t,3),take=0,words=ws)); t=ws[-1][2]; continue
    k=pick(i); x,sr=sf.read(f'{D}/{i}_{k}.flac'); w=align(tx,C[i][k]['words']); a,b=edges(x,sr,w[0][1],w[-1][2])
    x=x/np.sqrt((x[np.abs(x)>.01]**2).mean())*.09; bits=[]; k0=int(max(0,a-.05)*sr); add=0; W2=[]
    for n,(u,e,g) in enumerate(w):
        W2.append([u,max(e,a)+add,g+add])
        if n+1<len(w) and u[-1] in '.?!:':
            i0,i1=int((g-.03)*sr),int((w[n+1][1]+.03)*sr); 
            if i1-i0<int(.05*sr): i0-=int(.03*sr); i1+=int(.03*sr)
            h=int(.012*sr); E=[np.sum(x[j:j+h]**2) for j in range(i0,max(i0+1,i1-h),h//3)]; c=i0+int(np.argmin(E))*(h//3)+h//2; need=max(0,(.50 if u[-1]!=':' else .3)-max(0,w[n+1][1]-g))
            if need>.03: y=x[k0:c].copy(); f=int(.006*sr); y[-f:]*=np.linspace(1,0,f); bits+=[y,np.zeros(int(need*sr))]; k0=c; add+=int(need*sr)/sr
    q=min(len(x),int((b+.12)*sr)); y=x[k0:q].copy(); bits.append(y); s=np.concatenate(bits); f=int(.02*sr); s[:f]*=np.linspace(0,1,f); s[-3*f:]*=np.linspace(1,0,3*f); p=max(0,a-.05); w=W2; b+=add
    O.append((t-(a-p),librosa.resample(s,orig_sr=sr,target_sr=SR,res_type='soxr_vhq'))); d=t-a
    P.append(dict(id=i,a=round(t,3),take=k,words=[[u,round(max(e,a)+d,3),round(min(g,b)+d,3)] for u,e,g in w])); print(i,'take',k,'match %.2f'%C[i][k]['match'],'%.1fs'%(b-a),'%.2f w/s'%(len(w)/(b-a))); t+=b-a
T=round((t+2.0)*30)/30; vo=np.zeros(int(T*SR)+SR)
for o,s in O: j=int(o*SR); vo[j:j+len(s)]+=s
sf.write('vo_long.wav',vo[:int(T*SR)],SR); json.dump(dict(T=T,chapters=ch,P=P),open('tl_long.json','w')); Q=[]
for p in P:
    cur=[]
    for n,w in enumerate(p['words']):
        cur.append(w); s=' '.join(x[0] for x in cur); nx=p['words'][n+1][0] if n+1<len(p['words']) else ''
        if nx=='' or re.search(r'[.?!:]$',w[0]) or (re.search(r',$',w[0]) and len(s)>16) or len(s)+1+len(nx)>40: Q.append([cur[0][1],cur[-1][2],s]); cur=[]
for i in range(len(Q)): e=Q[i+1][0] if i+1<len(Q) else T; Q[i][1]=round(min(e-.02,Q[i][1]+.35),3)
json.dump([[a,b,s.upper()] for a,b,s in Q],open('cues.json','w')); ts=lambda v:'%02d:%02d:%02d,%03d'%(v//3600,v//60%60,v%60,round(v%1*1000)%1000)
os.makedirs('final',exist_ok=True); open('final/PX_L.srt','w').write('\n'.join(f'{n+1}\n{ts(a)} --> {ts(b)}\n{s}\n' for n,(a,b,s) in enumerate(Q)))
print('T %.1f'%T,'chapters',ch,'parts',[round(b-a,1) for a,b in zip(ch,ch[1:]+[T])],'cues',len(Q),'words/s %.2f'%(sum(len(p['words']) for p in P)/T))
