# balanced caption lines from tl_long.json -> cues.json, final/PX_L.srt
import json,re,math
T=json.load(open('tl_long.json')); Q=[]
for p in T['P']:
    seg=[]; S=[]
    for w in p['words']:
        seg.append(w)
        if re.search(r'[.?!:]$',w[0]) or (re.search(r',$',w[0]) and len(' '.join(x[0] for x in seg))>16): S.append(seg); seg=[]
    if seg: S.append(seg)
    for s in S:
        L=len(' '.join(x[0] for x in s)); n=math.ceil(L/42); m=len(s)
        if n==1: Q.append([s[0][1],s[-1][2],' '.join(x[0] for x in s)]); continue
        best=None
        import itertools
        for cut in itertools.combinations(range(1,m),n-1):
            c=[0,*cut,m]; ln=[len(' '.join(x[0] for x in s[a:b])) for a,b in zip(c,c[1:])]
            sc=max(ln)*1.+sum((l-L/n)**2 for l in ln)*.05+(100 if max(ln)>42 else 0)+sum(4 for k in cut if s[k-1][0].lower().strip(',') in('a','an','the','of','to','in','on','and','is','he','his','her','one','that','who','with','for','you','it','i','at','by'))-sum(3 for k in cut if s[k-1][0].endswith(','))
            if best is None or sc<best[0]: best=(sc,c)
        for a,b in zip(best[1],best[1][1:]): Q.append([s[a][1],s[b-1][2],' '.join(x[0] for x in s[a:b])])
for i in range(len(Q)): e=Q[i+1][0] if i+1<len(Q) else T['T']; Q[i][1]=round(min(e-.02,Q[i][1]+.35),3)
json.dump([[a,b,s.upper()] for a,b,s in Q],open('cues.json','w')); ts=lambda v:'%02d:%02d:%02d,%03d'%(v//3600,v//60%60,v%60,round(v%1*1000)%1000)
open('final/PX_L.srt','w').write('\n'.join(f'{n+1}\n{ts(a)} --> {ts(b)}\n{s}\n' for n,(a,b,s) in enumerate(Q)))
print(len(Q),'max',max(len(q[2]) for q in Q),'one word:',[q[2] for q in Q if ' ' not in q[2]]); print([q[2] for q in Q if q[1]-q[0]<.6])
