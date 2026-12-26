# shot list with times from the spoken words: shots(tl) -> [(a,b,id)]
import json,re
from xt import X,SUF,FIX
N=lambda s:re.sub(r"[^a-z0-9']",'',s.lower().replace('’',"'"))
def shots(T):
    out=[]
    for p in T['P']:
        ws=[N(w[0]) for w in p['words']]; j=0
        for i,k in enumerate(X[p['id']]):
            key=[N(z) for z in FIX.get(k,k).split()]
            if i==0: out.append([p['a']-.10,p['id']+SUF[0]]); j=1; continue
            for q in range(j,len(ws)):
                if q+len(key)<=len(ws) and all(ws[q+m].startswith(key[m]) for m in range(len(key))): out.append([p['words'][q][1]-.10,p['id']+SUF[i]]); j=q+1; break
            else: raise SystemExit(f"{p['id']}: '{k}' not found")
    out[0][0]=0; fr=lambda t:round(t*30); return [(fr(a)/30,(fr(out[i+1][0])/30 if i+1<len(out) else T['T']),n) for i,(a,n) in enumerate(out)]
if __name__=='__main__':
    import sys; T=json.load(open(sys.argv[1])); S=shots(T); d=[(round(b-a,2),n) for a,b,n in S]; print(len(S),'T',T['T'],'avg %.2f'%(T['T']/len(S))); print('short',sorted(d)[:12]); print('long',sorted(d)[-14:])
