import os,sys; os.environ['CAP']='1'; sys.argv=['x','tl_long.json']
import long as G,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as E
def f(c):
    t=(c[0]+c[1])/2; s=[x for x in G.SH if x[0]<=t<x[1]][0]; k=int((t-s[0])*30); g=G.rd(s[2],k); x=next(g,None); g.close()
    if x is None: return None
    y=G.fin(t,s[2],(t-s[0])/(s[1]-s[0]),x); z=cv2.resize(y[int(.62*1080):],(384,82),interpolation=cv2.INTER_AREA).copy(); cv2.putText(z,f'{s[2]} {t:.0f}',(2,10),0,.35,(255,255,0),1); return z
with E(4) as e: R=[r for r in e.map(f,G.CC) if r is not None]
n=5
while len(R)%n: R.append(np.zeros_like(R[0]))
M=np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]); h=len(M)//2//82*82
cv2.imwrite('tmpo/cap0.jpg',M[:h,:,::-1]); cv2.imwrite('tmpo/cap1.jpg',M[h:,:,::-1]); print(M.shape)
