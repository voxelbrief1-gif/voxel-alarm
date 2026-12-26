import json,sys,numpy as np,soundfile as sf; from script import SH; from valign import *
f,x=sys.argv[1:3]; j=json.load(open(f'takesS/{f}.json')); y,sr=sf.read(f'takesS/{f}.flac'); tx=' '.join(t for _,t in SH); w=align(tx,j['words']); k=0; prev=0
E=[]
for i,t in SH: n=len(t.split()); E.append((i,w[k:k+n])); k+=n
for q,(i,s) in enumerate(E):
    a=0 if q==0 else (E[q-1][1][-1][2]+s[0][1])/2; b=len(y)/sr if q==len(E)-1 else (s[-1][2]+E[q+1][1][0][1])/2
    z=y[int(a*sr):int(b*sr)]; s=[[u,e-a,g-a] for u,e,g in s]; out=[]; k0=0; add=0; S2=[]
    for n,(u,e,g) in enumerate(s):
        S2.append([u,e+add,g+add]); want=(.60 if u[-1]=='.' else .40 if u.startswith('gods,') else 0) if n+1<len(s) else 0
        if want:
            h=int(.012*sr); lo_,hi=int((g-.03)*sr),int((s[n+1][1]+.03)*sr); c=lo_+int(np.argmin([np.sum(z[j:j+h]**2) for j in range(lo_,max(lo_+1,hi-h),h//3)]))*(h//3)+h//2; need=max(0,want-max(0,s[n+1][1]-g))
            if need>.03: p=z[k0:c].copy(); fd=int(.006*sr); p[-fd:]*=np.linspace(1,0,fd); out+=[p,np.zeros(int(need*sr))]; k0=c; add+=int(need*sr)/sr
    z=np.concatenate(out+[z[k0:]]); s=S2; a=0
    sf.write(f'takesS/{i}{x}_0.flac',z,sr); json.dump(dict(match=1.0,words=[[u,e-a,g-a] for u,e,g in s]),open(f'takesS/{i}{x}_0.json','w')); print(i,round(s[0][1],2),round(s[-1][2],2),'gap to next',round((E[q+1][1][0][1] if q+1<len(E) else 0)-s[-1][2],2))
