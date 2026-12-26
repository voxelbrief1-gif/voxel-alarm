# Short timeline: python3 mkts.py <takes folder> <suffix y|z> [picks.json] | fake  -> tl_short.json vo_short.wav
import sys,json,glob,os,re,numpy as np,soundfile as sf,librosa
from script import SH; from valign import *
D=sys.argv[1]; FAKE=D=='fake'; SR=48000; O=[]; P=[]; t=.10; GAP=dict(s2=.45,s3=.80,s4=.70,s5=.70,s6=1.0,s7=.72)
if not FAKE:
    X=sys.argv[2]; PK=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}; C={}
    for f in glob.glob(f'{D}/s*{X}_*.json'): m=re.match(r'(s\d)\w_(\d)',os.path.basename(f)); C.setdefault(m[1],{})[int(m[2])]=json.load(open(f))
for i,tx in SH:
    if P: t+=GAP[i]
    if FAKE:
        n=t; ws=[]
        for u in tx.split(): d=.12+.052*len(u); ws.append([u,round(n,3),round(n+d-.03,3)]); n+=d+(.30 if u[-1] in '.' else .12 if u[-1]==',' else 0)
        P.append(dict(id=i,a=round(t,3),words=ws)); t=ws[-1][2]; continue
    k=PK.get(i,max(C[i],key=lambda k:(round(C[i][k]['match'],2),-abs(len(C[i][k]['words'])/max(.1,C[i][k]['words'][-1][2]-C[i][k]['words'][0][1])-2.9)))); x,sr=sf.read(f'{D}/{i}{X}_{k}.flac'); w=align(tx,C[i][k]['words']); a,b=edges(x,sr,w[0][1],w[-1][2])
    p,q=max(0,a-.05),min(len(x)/sr,b+.12); s=x[int(p*sr):int(q*sr)].copy(); f=int(.02*sr); s[:f]*=np.linspace(0,1,f); s[-3*f:]*=np.linspace(1,0,3*f); s*=.09/np.sqrt((s[np.abs(s)>.01]**2).mean()); O.append((t-(a-p),librosa.resample(s,orig_sr=sr,target_sr=SR,res_type='soxr_vhq'))); d=t-a
    P.append(dict(id=i,a=round(t,3),take=k,words=[[u,round(max(e,a)+d,3),round(min(g,b)+d,3)] for u,e,g in w])); print(i,'take',k,'match %.2f'%C[i][k]['match'],'%.1fs'%(b-a),'%.2f w/s'%(len(w)/(b-a))); t+=b-a
T=round((t+.15)*30)/30; vo=np.zeros(int(T*SR)+SR)   # loop: last word -> first word = .15 + .10 s
for o,s in O: j=int(o*SR); vo[j:j+len(s)]+=s
sf.write('vo_short.wav',vo[:int(T*SR)],SR); N=lambda s:re.sub('[^a-z]','',s.lower()); Q={p['id']:p for p in P}; W=lambda i,k:next(x[1] for x in Q[i]['words'] if N(x[0]).startswith(k)); g=lambda i:Q[i]['a']-.10
C=[('s1a',0),('s1b',W('s1','did')-.10),('s2a',g('s2')),('s3a',g('s3')),('s3b',W('s3','there')-.10),('s4a',g('s4')),('s4b',W('s4','thats')-.10),('s5a',g('s5')),('s5b',W('s5','and')-.10),('s5c',W('s5','coming')-.10),('s6a',g('s6')),('s7a',W('s6','we')-.10),('s7b',P[5]['words'][-1][2]+.14)]
fr=lambda v:round(v*30)/30; S=[(fr(a),fr(C[i+1][1]) if i+1<len(C) else T,n) for i,(n,a) in enumerate(C)]
json.dump(dict(short=1,T=T,P=P,shots=S),open('tl_short.json','w')); print('T %.2f'%T,[(n,round(b-a,2)) for a,b,n in S])
