# Real 3D camera moves from a few full-quality key frames: colour + depth per key, every video frame rebuilt from them.
import numpy as np,cv2,json,os,math
def look(p,t,roll=0):
    f=np.subtract(t,p).astype('f8'); f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
    if roll: c,s=math.cos(roll),math.sin(roll); r,u=r*c+u*s,u*c-r*s
    return np.stack([r,u,f]),np.asarray(p,'f8')          # rows: right, up, forward
def lerp(a,b,u): return tuple(x+(y-x)*u for x,y in zip(a,b))
def path(S,u):
    "S = list of (pos,target,lens) control points, u 0..1 -> smooth pose"
    n=len(S)-1
    if n==0: return S[0]
    if n==1: a,b=S; return lerp(a[0],b[0],u),lerp(a[1],b[1],u),a[2]+(b[2]-a[2])*u
    k=min(n-1,int(u*n)); f=u*n-k; g=lambda i:S[max(0,min(n,i))]
    def cr(a,b,c,d): return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    q=[g(k-1),g(k),g(k+1),g(k+2)]; return tuple(cr(*[x[0][i] for x in q]) for i in range(3)),tuple(cr(*[x[1][i] for x in q]) for i in range(3)),cr(*[x[2] for x in q])
class Key:
    def __init__(s,fn):
        s.im=cv2.imread(fn+'.png')[:,:,::-1].astype('f4'); s.z=np.minimum(np.load(fn+'.npy').astype('f4'),400); m=json.load(open(fn+'.json')); s.R,s.p=look(m['p'],m['t'],m.get('roll',0)); s.f=m['lens']/36*s.z.shape[0]; s.u=m['u']; h,w=s.z.shape; s.c=((w-1)/2,(h-1)/2)
        e5=cv2.erode(s.z,np.ones((7,7))); s.cf=np.where(s.z>e5*1.03+.03,.004,1).astype('f4'); bx=np.minimum(np.arange(w),np.arange(w)[::-1]); by=np.minimum(np.arange(h),np.arange(h)[::-1]); s.cf*=(np.clip(np.minimum(bx[None,:],by[:,None])/60.,0,1)*.97+.03).astype('f4'); s.g=cv2.erode(s.z,np.ones((3,3))); s.G=cv2.dilate(s.z,np.ones((3,3)))
        y,x=np.mgrid[0:h,0:w].astype('f4'); s.P=(np.stack([(x-s.c[0])/s.f,-(y-s.c[1])/s.f,np.ones_like(x)],-1)*s.z[...,None]).reshape(-1,3)
class Geo:
    def __init__(s,fn):
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        s.s=rs.EmbreeScene(); s.t=np.load(fn+'.tri.npy'); TriangleMesh(s.s,s.t)
    def depth(s,R,o,f,w,h):
        y,x=np.mgrid[0:h,0:w].astype('f4'); d=np.stack([(x-(w-1)/2)/f,-(y-(h-1)/2)/f,np.ones_like(x)],-1).reshape(-1,3)@R.astype('f4'); t=s.s.run(np.broadcast_to(o.astype('f4'),d.shape).copy(),d,query='DISTANCE'); return np.minimum(t.reshape(h,w),400).astype('f4')
def frame(keys,pose,W,H,u,geo,ss=1.0,roll=0):
    p,t,l=pose; R,o=look(p,t,roll); w,h=int(W*ss),int(H*ss); f=l/36*h; cx,cy=(w-1)/2,(h-1)/2
    K=sorted(keys,key=lambda k:abs(k.u-u)); lo_=[k for k in K if k.u<=u][:1]; hi_=[k for k in K if k.u>u][:1]; K2=(lo_+hi_) if lo_ and hi_ else K[:2]; X3=[k for k in K if k not in K2][:1]
    D=geo.depth(R,o,f,w,h); far=D>=399      # open sky: only 'does that key see sky there' counts
    y,x=np.mgrid[0:h,0:w].astype('f4'); C=np.stack([(x-cx)/f,-(y-cy)/f,np.ones_like(x)],-1)*D[...,None]
    A=np.zeros((h,w,3),'f4'); S=np.zeros((h,w),'f4')
    for i,k in enumerate(K2+X3):
        if i==2 and (S>2e-6).all(): break
        M=(k.R@R.T).astype('f4'); q=C@M.T+(k.R@(o-k.p)).astype('f4'); z=np.maximum(q[...,2],.01); X=q[...,0]/z*k.f+k.c[0]; Y=-q[...,1]/z*k.f+k.c[1]
        a=cv2.remap(k.im,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); lo=cv2.remap(k.g,X,Y,cv2.INTER_NEAREST,borderValue=0); hi=cv2.remap(k.G,X,Y,cv2.INTER_NEAREST,borderValue=0)
        vis=((q[...,2]>.01)&np.where(far,cv2.remap(k.z,X,Y,cv2.INTER_NEAREST,borderValue=0)>=399,(z<hi*1.02+.015)&(z>lo*.98-.015))&(X>=0)&(X<=k.c[0]*2)&(Y>=0)&(Y<=k.c[1]*2)).astype('f4'); vis=cv2.blur(vis,(3,3))*vis
        if i<2 and len(K2)>1: wt=abs(K2[1-i].u-u)/(abs(K2[0].u-K2[1].u)+1e-6); wt=max(0,min(1,wt)); wt=wt*wt*(3-2*wt)
        else: wt=1 if i<2 else .02
        v=vis*(wt+2e-3)*cv2.remap(k.cf,X,Y,cv2.INTER_NEAREST,borderValue=0); A+=a*v[...,None]; S+=v
    A=np.clip(A/np.maximum(S,1e-9)[...,None],0,255).astype('u1'); m=(S<1e-7).astype('u1')
    if m.any():
        m=cv2.dilate(m,np.ones((3,3),'u1')); s4=4; mm=cv2.resize(m,(w//s4,h//s4),interpolation=cv2.INTER_AREA); mm=(cv2.resize(m*255,(w//s4,h//s4),interpolation=cv2.INTER_AREA)>0).astype('u1'); fi=cv2.inpaint(cv2.resize(A,(w//s4,h//s4),interpolation=cv2.INTER_AREA),mm,3,cv2.INPAINT_TELEA); A=np.where(m[...,None]>0,cv2.resize(fi,(w,h)),A)
    return cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA) if ss!=1 else A
