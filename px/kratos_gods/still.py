# stills of the shots: python3 still.py out.jpg [ids..] [u=.55] [w=640]
import sys,time,json,traceback; import shots as SH, cv2, numpy as np
from xt import *; from script import L
from concurrent.futures import ProcessPoolExecutor
a=[x for x in sys.argv[2:] if '=' not in x]; o=dict(x.split('=') for x in sys.argv[2:] if '=' in x); U=[float(v) for v in o.get('u','.55').split(',')]; W=int(o.get('w',640)); H=W*9//16
ids=[p+SUF[i] for p,v in X.items() for i in range(len(v))]
if a: ids=[i for i in ids if any(i.startswith(x) for x in a)]
def go(b):
    out=[]
    for i,u in b:
        t0=time.time()
        try: w,s,c,m,fx,wv=getattr(SH,i)(u,u*3.6,3.6,40+u*3.6+ids.index(i)*4); im=w.draw(s,c,W,H,1,m,fx,wv)
        except Exception as e: traceback.print_exc(); im=np.zeros((H,W,3),'u1')
        im=im.copy(); cv2.putText(im,f'{i} {im.mean():.0f}',(6,20),0,.6,(255,255,0),2); out.append(im); print(i,round(time.time()-t0,1),flush=True)
    return out
J=[(i,u) for i in ids for u in U]; n=3; cv2.setNumThreads(2)
if __name__=='__main__':
    k=max(1,-(-len(J)//n)); 
    import multiprocessing as mp
    with ProcessPoolExecutor(n,mp_context=mp.get_context('spawn')) as pl: R=sum(pl.map(go,[J[i:i+k] for i in range(0,len(J),k)]),[])
    c=int(o.get('c',3)); R+=[R[0]*0]*(-len(R)%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)])[:,:,::-1])
