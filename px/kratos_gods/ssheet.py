import cv2
ORD=['s1a','s1b','s2a','s3a','s3b','s4a','s4b','s5a','s5b','s5c','s6a','s7a','s7b']
def go(a):
    import short_shots as SH; i,u=a; cv2.setNumThreads(2); W,H=288,512
    w,s,c,m,fx,wv=getattr(SH,i)(u,u*2.,2.,50+u*2); im=w.draw(s,c,W,H,1,m,fx,wv).copy(); cv2.putText(im,f'{i} {u} {im.mean():.0f}',(6,20),0,.5,(255,255,0),1); return im
