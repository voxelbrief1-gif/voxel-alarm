import sys,time; import shots as SH,cv2
cv2.setNumThreads(2)
for i in sys.argv[1:]:
    for u in(.5,.52,.54):
        t0=time.time(); w,s,c,m,fx,wv=getattr(SH,i)(u,u*3.6,3.6,40+u*3.6); t1=time.time(); im=w.draw(s,c,1920,1080,1,m,fx,wv); print(i,u,round(t1-t0,2),round(time.time()-t1,2),flush=True)
