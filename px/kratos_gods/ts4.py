import shots as SH,cv2,numpy as np
R=[]
for u in (.1,.5,.7,.97): d=3.3;q=u*d;w,s,c,m,fx,wv=SH.p18b(u,q,d,60+q);R.append(w.draw(s,c,480,270,1,m,fx,wv).copy())
cv2.imwrite('ts4.jpg',np.hstack(R)[:,:,::-1])
