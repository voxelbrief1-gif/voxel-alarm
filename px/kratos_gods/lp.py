import cv2,json,numpy as np,short_shots as SH,sys
T=json.load(open('tl_short.json'))['shots']; W,H=270,480; R=[]
def dr(n,a,b,q): d=b-a; w,s,c,m,fx,wv=getattr(SH,n)(q/d,q,d,40+a+q); return w.draw(s,c,W,H,1,m,fx,wv).copy()
a,b,n=T[-1]; a1,b1,n1=T[0]; print(n,b-a,n1,b1-a1); d=b-a
for q in list(np.linspace(0,d-.35,9))+[d-3/30,d-2/30,d-1/30]: R.append(dr(n,a,b,q))
for q in (0,1/30,2/30,3/30,.3,.5,.7,1.0): R.append(dr(n1,a1,b1,q))
print('join diff',np.abs(R[11].astype(int)-R[12]).mean(),'normal step',np.abs(R[12].astype(int)-R[13]).mean(),np.abs(R[10].astype(int)-R[11]).mean())
R+=[R[0]*0]*(-len(R)%10); cv2.imwrite('lp.jpg',np.vstack([np.hstack(R[i:i+10]) for i in range(0,len(R),10)])[:,:,::-1])
