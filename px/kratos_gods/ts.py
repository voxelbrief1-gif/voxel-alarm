import sys,cv2,numpy as np,shots as SH
R=[]
for n in sys.argv[2].split(','):
    for u in (.03,.45,.97):
        d=3.2; q=u*d; w,s,c,m,fx,wv=getattr(SH,n)(u,q,d,60+q); im=w.draw(s,c,480,270,1,m,fx,wv).copy(); cv2.putText(im,n,(5,14),0,.45,(255,255,0),1); R.append(im)
R+=[R[0]*0]*(-len(R)%6); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+6]) for i in range(0,len(R),6)])[:,:,::-1])
