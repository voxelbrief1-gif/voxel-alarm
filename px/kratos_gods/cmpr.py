import sys,numpy as np,importlib,shots as SH,wd,wd_old,time,cv2
for i in ('p02a','p09b','p23b','p34a','p15c'):
    w,s,c,m,fx,wv=getattr(SH,i)(.5,1.5,3,42); a=w.draw(s,c,1920,1080,1,m,fx,wv); w.draw(s,c,1920,1080,1,m,fx,wv); t=time.process_time(); a=w.draw(s,c,1920,1080,1,m,fx,wv); t=time.process_time()-t; b=wd_old.W.draw(w,s,c,1920,1080,1,m,fx,wv); d=np.abs(a.astype(int)-b); print(i,'cpu %.2f'%t,'mean diff %.3f'%d.mean(),'max',d.max(),'>8: %.4f%%'%((d>8).mean()*100),flush=True)
