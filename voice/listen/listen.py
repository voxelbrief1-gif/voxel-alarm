"""LISTEN: hears a finished video like a viewer and lists what is wrong with its sound. Seconds to a minute per Short, no graphics card, no daily limit.
  python3 listen.py VIDEO_OR_MIX [--voice voice_only.wav] [--script lines.json] [--kind short|long] [--cast lines.json] [--out report.json] [--ears ears.json --id name]
--voice: our own voice-only track (exact). Without it the voice is taken out of the mix (a little less exact). --script: [[start,end,"text"],..] = what should be said.
--cast: [[start,end,"who"],..] = several speakers: each one is compared only with himself.
Models (setup.sh): Parakeet TDT 0.6b v2 (words, CC-BY-4.0), CAM++ + ERes2Net (same person?, Apache-2.0), Spleeter (voice out of a mix, MIT)."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS","2")
import sys, os, re, json, argparse, difflib, numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from feat import *; MD=os.environ.get('LISTEN_MODELS','/tmp/listen_models')
A=argparse.ArgumentParser(); A.add_argument('mix'); [A.add_argument('--'+k) for k in('voice','script','cast','out','ears','id')]; A.add_argument('--kind',default=''); a=A.parse_args()
_a=[]
def words(x):
    import sherpa_onnx as so
    if not _a: d=MD+'/asr/'; _a.append(so.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',num_threads=int(os.environ.get("LISTEN_THREADS","4")),model_type='nemo_transducer'))
    out=[]; n=len(x)/SR; cuts=[0]; e=env(x)
    while n-cuts[-1]>32: c=cuts[-1]; i=int((c+22)*100); cuts.append((i+int(np.argmin(np.convolve(e[i:i+800],np.ones(15)/15,'same'))))/100)   # long sound: cut at quiet spots
    for s,t in zip(cuts,cuts[1:]+[n]):
        q=_a[0].create_stream(); q.accept_waveform(SR,x[int(s*SR):int(t*SR)].astype('f4')); _a[0].decode_stream(q); r=q.result; ts=list(r.timestamps); W=[]
        for k,(tk,tt) in enumerate(zip(r.tokens,ts)):
            nx=ts[k+1] if k+1<len(ts) else tt+.24; en=min(nx,tt+.32)
            if tk.startswith((' ','▁')) or not W: W.append([tk.strip(' ▁'),s+tt,s+en])
            else: W[-1][0]+=tk; W[-1][2]=s+en if tk not in '.,!?' else W[-1][2]
        out+=W
    return [w for w in out if re.search('[A-Za-z0-9]',w[0])]
M=rd(a.mix); T=len(M)/SR; kind=a.kind or('short' if T<100 else 'long')
def nw(w): return re.sub('[^a-z0-9]','',w[0].lower())
W=words(M); note=os.environ.get('LISTEN_NOTE','')
if a.voice:
    vw=[nw(w) for w in words(rd(a.voice))]; hit=sum(b.size for b in difflib.SequenceMatcher(None,vw,[nw(w) for w in W],autojunk=False).get_matching_blocks())
    if hit<.6*max(len(vw),len(W)): note=' (the voice track given does not match this video)'; a.voice=None
if a.voice:
    V=rd(a.voice); n=1<<int(np.ceil(np.log2(len(M)+len(V)))); c=np.fft.irfft(np.fft.rfft(M,n)*np.conj(np.fft.rfft(V,n)),n); k=int(np.argmax(c)); k=k if k<n//2 else k-n; V=np.pad(V,(max(0,k),0))[max(0,-k):]; V=np.pad(V,(0,max(0,len(M)-len(V))))[:len(M)]
    w=np.hanning(1024); I=np.arange(0,len(M)-1024,512); f=lambda x:np.fft.rfft(x[I[:,None]+np.arange(1024)]*w); X,Y=f(V),f(M); G=(Y*X.conj()).sum(0)/((abs(X)**2).sum(0)+1e-6*(abs(X)**2).sum(0).max()); P=np.zeros(len(M)+1024); z=np.fft.irfft(X*G)
    for i,q in zip(I,z): P[i:i+1024]+=q
    P=P[:len(M)]; fit=float(np.corrcoef(V,M)[0,1]); V=P; B=M-V; src='own voice track, fit %.2f'%fit
else:
    from split import split; import scipy.signal as ss; v,b=split(a.mix,MD+'/split'); V,B=[ss.resample_poly(q,160,441)[:len(M)] for q in(v,b)]; V=np.pad(V,(0,len(M)-len(V))); B=np.pad(B,(0,len(M)-len(B))); src='voice taken out of the mix'+note
ev,eb,em=env(V),env(B),env(M); n=min(map(len,(ev,eb,em))); ev,eb,em=ev[:n],eb[:n],em[:n]
# word ends run on until the voice is really quiet, then phrases = words without a gap over .16 s
top=np.percentile(ev[np.concatenate([np.arange(int(w[1]*100),min(n,int(w[2]*100)+1)) for w in W])],80); on=ev>top*10**((-24 if a.voice else -17)/20); PH=[]
for i,w in enumerate(W):
    j=int(w[2]*100); lim=int((W[i+1][1] if i+1<len(W) else T)*100)
    while j<min(lim,n) and on[j]: j+=1
    s=int(w[1]*100); lo=int(PH[-1][1]*100) if PH else 0
    while s>max(lo,0) and s<n and on[s-1] and w[1]*100-s<25: s-=1
    end=j/100
    if PH and s/100-PH[-1][1]<.16 and not(w[0] and PH[-1][3] and PH[-1][3][-1][-1] in '.!?' and s/100-PH[-1][1]>.08): PH[-1][1]=end; PH[-1][3].append(w[0])
    else: PH.append([s/100,end,'',[w[0]]])
cast=json.load(open(a.cast)) if a.cast else []; who=lambda s,e:max(cast,key=lambda c:min(e,c[1])-max(s,c[0]))[2] if cast else 'voice'
f0,t=pitch(V); S=[Spk(f'{MD}/spk/{q}.onnx') for q in('campplus','eres2net')]; R=[]
for s,e,_,tx in PH:
    v=f0[(t>=s)&(t<e)&(f0>0)]; q=np.sort(ev[int(s*100):max(int(s*100)+3,int(e*100))]**2); g=db(ev[int(s*100):int(e*100)])-db(eb[int(s*100):int(e*100)]); z=on[int(s*100):int(e*100)]
    R.append(dict(t0=round(s,2),t1=round(e,2),d=e-s,text=' '.join(tx),who=who(s,e),hz=float(np.median(v)) if len(v)>12 else None,lv=float(db(np.sqrt(q[len(q)//3:].mean()))),under=float(np.median(g[z])) if z.sum()>8 else None))
if a.voice and (fit<.5 or any(r['lv']<np.median([q['lv'] for q in R])-14 for r in R)):   # the voice track lacks a line or runs at another speed: listen to the finished mix alone
    v=sys.argv[1:]; i=v.index('--voice'); os.environ['LISTEN_NOTE']=' (the voice track given does not hold every line of this video)'; os.execv(sys.executable,[sys.executable,os.path.abspath(__file__)]+v[:i]+v[i+2:])
SP=[]; add=lambda t,sev,kind,what,fix:SP.append(dict(t=round(t,1),sev=sev,kind=kind,what=what,fix=fix)); NUM={}
exp=lambda d:float(np.interp(d,[.85,1.2,2,3,5],[.52,.57,.63,.68,.72]))
for w in sorted({r['who'] for r in R}):
    Q=[r for r in R if r['who']==w]; L=[r for r in Q if r['hz'] and r['d']>=.45]; tag='' if w=='voice' else w+': '
    if len(L)>2:
        d=np.array([r['d'] for r in L]); h=np.array([r['hz'] for r in L]); o=np.argsort(h); mid=h[o][np.searchsorted(np.cumsum(d[o]),d.sum()/2)]
        for r in L: r['st']=12*np.log2(r['hz']/mid)
        x=np.array([r['st'] for r in L]); sd=float(np.sqrt(np.average(x**2,weights=d))); NUM[tag+'pitch']=dict(middle_hz=round(float(mid)),wander=round(sd,1))
        if sd>3: add(L[0]['t0'],3 if sd>3.8 else 2,'voice wanders',tag+'the voice keeps changing between high and low over the whole video (%.1f, good videos 0.9 to 2.3)'%sd,'pick the takes together, all near %d Hz'%mid)
        # a sudden change = 1.6 s of voice before a join against 1.6 s after it (a question that rises at its end is no jump); or one phrase standing alone, 5 semitones off on both sides
        vi=[np.where((f0>0)&(t>=r['t0'])&(t<r['t1']))[0] for r in L]; seen=[]
        for k in range(1,len(L)):
            if L[k]['t0']-L[k-1]['t1']>2.5: continue
            lo=np.concatenate(vi[max(0,k-4):k])[-160:]; hi=np.concatenate(vi[k:k+4])[:160]
            if min(len(lo),len(hi))<90: continue
            j=12*np.log2(np.median(f0[hi])/np.median(f0[lo])); L[k]['jump']=round(float(j),1)
            if abs(j)>=5.5: seen.append((abs(j),k,j))
        for k in range(1,len(L)-1):
            u_,d_=L[k]['st']-L[k-1]['st'],L[k]['st']-L[k+1]['st']
            if L[k]['d']>=1 and u_*d_>0 and min(abs(u_),abs(d_))>=5: seen.append((min(abs(u_),abs(d_))+1,k,u_))
        kept=[]
        for q,k,j in sorted(seen,reverse=True):
            if any(abs(L[k]['t0']-L[z]['t0'])<1.7 for z in kept): continue
            kept.append(k); p,r=L[k-1],L[k]; bad=r if abs(r['st'])>=abs(p['st']) else p
            q-=2*(kind=='long'); add(r['t0'],3 if q>=8 else 2 if q>=6 else 1,'voice jump',tag+'voice suddenly %s by %.0f semitones at "%s"'%('higher' if j>0 else 'lower',abs(j),r['text'][:40]),'another take of "%s"'%bad['text'][:40])
        lm=np.median([r['lv'] for r in L])
        for r in L:
            q=r['lv']-lm
            if q<-4: add(r['t0'],3 if q<-7 else 2,'too quiet',tag+'line %.0f dB quieter than the rest: "%s"'%(-q,r['text'][:40]),'lift by %.0f dB'%(-q-1))
            if q>5: add(r['t0'],2,'too loud',tag+'line %.0f dB louder than the rest: "%s"'%(q,r['text'][:40]),'lower by %.0f dB'%(q-1))
    G=[]   # same person? short phrases are joined to pieces of at least 1.2 s of speech
    for r in Q:
        if not a.voice and (r['under'] or 9)<2.5: continue   # taken out of a mix with something loud on top: not judged
        if G and G[-1]['d']<1.2 and r['t0']-G[-1]['t1']<1.5: g=G[-1]; g['x'].append((r['t0'],r['t1'])); g['d']+=r['d']; g['t1']=r['t1']; g['text']+=' '+r['text']
        else: G.append(dict(t0=r['t0'],t1=r['t1'],d=r['d'],x=[(r['t0'],r['t1'])],text=r['text']))
    G=[g for g in G if g['d']>=.85]
    if len(G)>3:
        for g in G: y=np.concatenate([V[int(p*SR):int(q*SR)] for p,q in g['x']]); g['e']=[m(y) for m in S]
        mi=[]
        for g in G:
            same=float(np.mean([np.median([g['e'][m]@q['e'][m] for q in G if q is not g]) for m in range(len(S))])); mi.append((exp(g['d'])-same,same,g))
        off=0 if a.voice else max(0,float(np.median([q[0] for q in mi]))); NUM[tag+'least like himself']=round(max(q[0] for q in mi)-off,2)
        for miss,same,g in mi:
            miss-=off
            if miss>(.05 if a.voice else .16): add(g['t0'],1 if not a.voice else 3 if miss>.18 else 2 if miss>.1 else 1,'other voice',tag+'sounds like another person: "%s" (%.2f, expected %.2f)'%(g['text'][:40],same,exp(g['d'])),'another take, or no processing on this line')
solo=bool(a.voice) and fit>.99   # a voice-only track was given as the mix: music and silence are not judged
vl=np.median([r['lv'] for r in R]); lim=.7 if kind=='short' else 1.5
ends=[(0,R[0]['t0'])]+[(p['t1'],q['t0']) for p,q in zip(R,R[1:])]+[(R[-1]['t1'],T)]
for k,(s,e) in enumerate(ends):
    if e-s<=lim: continue
    b=db(em[int(s*100)+4:int(e*100)-4]); fill=float(np.percentile(b,50))-vl
    mid_=k>0 and k<len(ends)-1 and R[k-1]['text'][-1:] not in '.!?'
    if (fill<-4 or mid_ and e-s>1) and not (solo and not mid_): add(s,3 if fill<-25 or mid_ and fill<-8 and e-s>1 else 2 if e-s>1.2 or fill<-12 or mid_ else 1,'empty pause','%.1f s without a word%s, only %.0f dB below the voice level there'%(e-s,' in the middle of a sentence' if mid_ else '',-fill),'close the gap, or put a sound or action there')
q=(db(em)<-46)&(not solo); i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]: j+=1
        if j-i>=25 and j<n-3: add(i/100,3,'dead sound','%.1f s of complete silence'%((j-i)/100),'let the music or room sound run through')
        i=j
    else: i+=1
act=on&(ev>top*.12); u=db(ev[act])-db(eb[act]); under=float(np.median(u)); NUM['music under the voice, dB']=round(under,1)
if under<2.5: add(R[0]['t0'],3 if under<0 else 2,'music too loud','music and sounds only %.0f dB under the voice over the whole video (good: 5 or more)'%under,'music down by %.0f dB'%(6-under))
for r in R:
    if r['under'] is not None and r['d']>.4 and r['under']<min(-1,under-6) and under>=2.5: add(r['t0'],2,'sound over the words','a sound or music is louder than the words "%s" (%.0f dB)'%(r['text'][:40],r['under']),'turn that sound down by %.0f dB'%(4-r['under']))
one='zero one two three four five six seven eight nine ten eleven twelve'.split()
def nm(s): s=s.lower().replace("’","'"); s=re.sub(r'\bps ?(\d)',lambda m:'ps'+m[1],s); s=re.sub(r'\b\d+\b',lambda m:one[int(m[0])] if int(m[0])<13 else m[0],s); return re.sub("[^a-z0-9 ]","",s.replace('-',' ')).split()
ref=[(q,l[0]+(l[1]-l[0])*k/max(1,len(nm(l[2])))) for l in json.load(open(a.script)) for k,q in enumerate(nm(l[2]))] if a.script else [(q,w[1]) for w in words(V/max(1e-6,np.abs(V).max())*.8) for q in nm(w[0])] if a.voice else []
if ref:
    hb=[q for w in W for q in nm(w[0])]; al=lambda z:''.join(z)
    for o,i,j,k,l in difflib.SequenceMatcher(None,[q[0] for q in ref],hb,autojunk=False).get_opcodes():
        x,y=[q[0] for q in ref[i:j]],hb[k:l]
        if o!='equal' and al(x)!=al(y) and i<len(ref) and al(x) and not re.search(r'\d|zero|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|hundred|thousand',al(x)+al(y)): add(ref[i][1],1 if difflib.SequenceMatcher(None,al(x),al(y)).ratio()>.5 or len(al(x))<4 else 2,'word lost','"%s" is heard as "%s"'%(' '.join(x),' '.join(y) or 'nothing'),'sound under it down; still there = another take')
sys.path.insert(0,H)
if a.ears:
    J=json.load(open(a.ears)); K=json.load(open(H+'/ears_marks.json')) if os.path.exists(H+'/ears_marks.json') else {}
    for m,C in J.items():
        if m[0]=='_' or a.id not in C: continue
        for k,(mark,what) in K.get(m,{}).items():
            for tg,z in C[a.id]['win'].items():
                if tg!='all' and z[k]>=mark: add(float(tg),1,'ear: '+k,'%s (%s, %.2f)'%(what,m.split('/')[-1],z[k]),'look at the measured lines near it')
for q in SP:   # a hidden word that is also heard wrong = a viewer misses it
    if q['kind']=='sound over the words' and any(z['kind']=='word lost' and z['sev']>1 and -.3<z['t']-q['t']<2 for z in SP) and '(-' in q['what'] and int(re.search(r'\((-\d+) dB',q['what'])[1])<=-5: q['sev']=3
SP.sort(key=lambda s:(-s['sev'],s['t'])); bad=[s for s in SP if s['sev']>1]; mn=max(1,T/40) if kind=='long' else 1; fail=sum(s['sev']==3 for s in SP)>=mn or len(bad)>3*mn   # a long may hold a few
rep=dict(file=os.path.basename(a.mix),seconds=round(T,1),kind=kind,source=src,verdict='FIX' if fail else 'LOOK' if bad else 'OK',numbers=NUM,spots=SP,phrases=R); a.out and json.dump(rep,open(a.out,'w'),indent=1,default=float)
print('%s  %s  %.1f s  %s  %s'%(rep['verdict'],os.path.basename(a.mix),T,src,json.dumps(NUM)))
for s in SP: print('  %5.1f s  %s  %-20s %s -> %s'%(s['t'],'!'*s['sev'],s['kind'],s['what'],s['fix']))
