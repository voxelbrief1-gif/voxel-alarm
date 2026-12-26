import numpy as np,cv2,sys
from me import *; from me import Part; import wd
from wd import *
# clay views of each statue: front/left/back
o=[]
for n in ['athena','hermes','ares','zeus','beard','aphro','apollo','hera','seated']:
    q=np.load(f'st/{n}.npz'); v,t=q['v'].astype('f4'),q['t']; c=(v.min(0)+v.max(0))/2; s=2/np.ptp(v,0).max(); v=(v-c)*s; P=v[t]; fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); vn=np.zeros_like(v); [np.add.at(vn,t[:,k],fn) for k in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
    C=np.tile(np.array([[.8,.78,.74,.8,0,0]],'f4'),(len(t),1)); p=Part(P.astype('f4'),vn[t].astype('f4'),C); w=W(None,[p]); r=[]
    for a in (0,90,180,270): r.append(w.draw(S(sc=(2,1.8,1.6),sky=(.5,.5,.6),bg=(.05,.05,.06),t=0),((4*np.cos(np.radians(a)),4*np.sin(np.radians(a)),.3),(0,0,0),50,0,None,0),360,360))
    im=np.concatenate(r,1).copy(); cv2.putText(im,f"{n} z {q['v'][:,2].min():.1f}..{q['v'][:,2].max():.1f} sc{s:.4f}",(5,20),0,.6,(255,255,0),1); o.append(im)
im=np.concatenate(o,0); cv2.imwrite('look.jpg',im[:,:,::-1])
