import time,sys,numpy as np,wd,rn,me,cv2; cv2.setNumThreads(1)
T={}
def wrap(m,n):
    f=getattr(m,n)
    def g(*a,**k): t=time.process_time(); r=f(*a,**k); T[n]=T.get(n,0)+time.process_time()-t; return r
    setattr(m,n,g)
for n in ('march','shade','shade_mesh','dof','bloom','tone','rays','pyramid','vclouds'): wrap(wd,n)
for n in('hit','dist'):
    f=getattr(me.Sc,n)
    def mk(f,n):
        def g(*a,**k): t=time.process_time(); r=f(*a,**k); T[n]=T.get(n,0)+time.process_time()-t; return r
        return g
    setattr(me.Sc,n,mk(f,n))
import shots as SH
for i in sys.argv[1:]:
    w,s,c,m,fx,wv=getattr(SH,i)(.5,1.5,3,42); w.draw(s,c,1920,1080,1,m,fx,wv); T.clear(); t=time.process_time(); w,s,c,m,fx,wv=getattr(SH,i)(.51,1.53,3,42.03); t1=time.process_time(); w.draw(s,c,1920,1080,1,m,fx,wv); print(i,'make %.2f total %.2f'%(t1-t,time.process_time()-t1),{k:round(v,2) for k,v in sorted(T.items(),key=lambda x:-x[1])},flush=True)
