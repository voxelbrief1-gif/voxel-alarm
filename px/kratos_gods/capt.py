import os,sys; os.environ['CAP']='1'; sys.argv=['x','tl_long.json']
import long as G,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as E
Q=[]
for c in G.CC:
    t=(c[0]+c[1])/2; s=[x for x in G.SH if x[0]<=t<x[1]][0]
    if s[2] in G.CY or s[2] in('p12a','p24a'): Q.append((t,s))
def f(q):
    t,s=q; g=G.rd(s[2],int((t-s[0])*30)); x=next(g); g.close(); y=G.fin(t,s[2],(t-s[0])/(s[1]-s[0]),x); return cv2.resize(y,(480,270),interpolation=cv2.INTER_AREA)
with E(4) as e: R=list(e.map(f,Q))
while len(R)%5: R.append(R[0]*0)
cv2.imwrite('tmpo/capt.jpg',np.vstack([np.hstack(R[i:i+5]) for i in range(0,len(R),5)])[:,:,::-1]); print(len(Q))
