# one frame of the world from a state: land + water + meshes + clouds + particles + lens
def asav(f,*a,**k):
    import os
    t=f'{os.path.dirname(f) or chr(46)}/tmp{os.getpid()}_'+os.path.basename(f); (np.savez(t,**k) if k else np.save(t,a[0])); os.replace(t,f)
import numpy as np,math,cv2,os,functools,json
from numba import njit,prange
from rn import *; from me import *; import bake
SUN=np.array([-.50,-.42,.60]); SUN/=np.linalg.norm(SUN)
io=lambda t:0. if t<=0 else 1. if t>=1 else t*t*(3-2*t)
eo=lambda t:0. if t<=0 else 1. if t>=1 else 1-(1-t)**3
ei=lambda t:0. if t<=0 else 1. if t>=1 else t**3
lp=lambda a,b,u:a+(b-a)*u
def mixc(a,b,u): return tuple(lp(x,y,u) for x,y in zip(a,b))
DAY=dict(sun=1.0,sc=(3.3,2.75,2.05),sky=(.42,.60,.88),gnd=(.30,.27,.18),bg=(.030,.030,.036),mist=.0035,mc=(.30,.34,.40),ex=.80,dark=1.0,cs=0.,wl=0.,wilt=0.,murk=0.,snow=0.,foam=0.,hope=0.,wet=0.,hot=0.,cloud=0.,flash=0.,rain=0.,wc=bake.ll(*bake.OL),lights=[],hall=1.0,sat=1.12)
STORM=dict(sun=0.0,sc=(.5,.6,.8),sky=(.085,.125,.20),gnd=(.03,.035,.04),bg=(.010,.013,.020),mist=.012,mc=(.030,.042,.062),ex=1.25,dark=1.,cs=0.,wet=1.,hall=.8,sat=.95)
def blend(a,b,u):
    o=dict(a)
    for k,v in b.items(): w=a.get(k,DAY.get(k)); o[k]=v if isinstance(v,(list,str)) or w is None else (mixc(w,v,u) if isinstance(v,tuple) else lp(w,v,u))
    return o
def S(**k): d=dict(DAY); d.update(k); return d
class Land:
    def __init__(s,name='all',cx=0,cy=0,half=10.2,N=4096,red=1,occ=None):
        P=bake.patch(name,cx,cy,half,N); s.G,s.V,s.C,s.K=P['G'],P['V'],P['C'],P['K']; s.geo=P['geo'].copy(); s.name=name
        if red>1:
            n=N//red; f=lambda a:cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA); H=s.G+s.V; H=H[:n*red,:n*red].reshape(n,red,n,red).max((1,3)); s.G=f(s.G); s.V=H-s.G; s.C=f(s.C); s.K=f(s.K); s.geo[2]/=red; s.geo[3]=n
        s.N=s.G.shape[0]; s.H=np.maximum(s.G+s.V,-2).astype('f4'); s.py=pyramid(s.H); M=2048; fn=f'light_{name}_{red}.npz'
        if os.path.exists(fn): q=np.load(fn); s.S,s.A=q['S'],q['A']
        else: s.S=sunmap(s.H,s.geo,SUN,.10,M); s.A=aomap(s.H,s.geo,M); asav(fn,S=s.S,A=s.A)
        s.S0=s.S; s.wk=-1
    def occlude(s,sc,key):
        "shadows that the statues throw on the map"
        fn=f'occ_{s.name}_{key}.npy'
        if os.path.exists(fn): m=np.load(fn)
        else:
            M=700; x0,y0,pu,N=s.geo; q=(np.arange(M)+.5)*N/M/pu; X,Y=np.meshgrid(x0+q,y0-q); a=np.linspace(0,2*np.pi,7)[:6]; m=0
            for k in range(6): d=SUN+.035*np.array([math.cos(a[k]),math.sin(a[k]),0]); d/=np.linalg.norm(d); o=np.stack([X,Y,np.full_like(X,.15)],-1).reshape(-1,3); m=m+(sc.dist(o,np.broadcast_to(d,o.shape).astype('f4'))>1e6).reshape(M,M)/6
            asav(fn,m.astype('f4'))
        s.S=(s.S0*cv2.resize(m.astype('f4'),s.S0.shape[::-1],interpolation=cv2.INTER_LINEAR)).astype('f4')
    def veg(s,reach,wc,level=.5):
        "dying trees shrink"
        if reach<=0:
            if s.wk!=0: s.H=np.maximum(s.G+s.V,-2).astype('f4'); s.py=pyramid(s.H); s.wk=0
            return
        r=round(min(reach,30),2)
        if s.wk==r: return
        x0,y0,pu,N=s.geo; n=s.N; m=512; q=np.linspace(0,n-1,m)/pu; X,Y=np.meshgrid(x0+q,y0-q); d=np.hypot(X-wc[0],Y-wc[1]); w=np.clip((r-d)/1.6,0,1); w=cv2.resize((w*w*(3-2*w)).astype('f4'),(n,n)); s.H=np.maximum(s.G+s.V*(1-level*w),-2).astype('f4'); s.py=pyramid(s.H); s.wk=r
def wavefield(L,t,c,rf,lv,amp,wid=.34,M=900):
    "a ring of water running outwards from c; behind it the sea stands at lv"
    x0,y0,pu,N=L.geo; q=np.linspace(0,L.N-1,M)/pu; X,Y=np.meshgrid((x0+q).astype('f4'),(y0-q).astype('f4')); dx,dy=X-c[0],Y-c[1]; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); rf_=rf*(1+.05*np.sin(a*3+1)+.03*np.sin(a*7+t*.5)); u=(r-rf_)/wid; am=amp*(.80+.16*np.sin(a*5+2)+.10*np.sin(a*13+t))
    f=np.where(u<0,np.exp(-(u/1.5)**2),np.exp(-(u/.62)**2)); b=1/(1+np.exp(np.clip(u*3.2,-30,30))); ch=.018*np.sin(r*9-t*7+np.sin(a*9))*b; return (lv*b+am*f+ch*min(1,lv*4+.2)).astype('f4')
@njit(parallel=True,**FM)
def vclouds(D,o,T,step,cov,z0,z1,tm,col,amb,LP,LC,nc,nm,R,th):
    "storm layer above the table; returns colour + how much shines through"
    h,w=T.shape; O=np.zeros((h,w,4),np.float32)
    for r in prange(h):
        for c in range(w):
            dx,dy,dz=D[r,c,0],D[r,c,1],D[r,c,2]; O[r,c,3]=1.
            if abs(dz)<1e-4: continue
            a=(z0-o[2])/dz; b=(z1-o[2])/dz
            if a>b: a,b=b,a
            a=max(a,.05); b=min(b,min(T[r,c],70.))
            if a>=b: continue
            n=30; st=(b-a)/n; tr=1.; c0=c1=c2=0.; j=((r*37+c*91)%64)/64.
            for k in range(n):
                t=a+(k+j)*st; x=o[0]+dx*t; y=o[1]+dy*t; z=o[2]+dz*t; rr=math.hypot(x,y)
                if rr>R+1.5: continue
                hz=(z-z0)/(z1-z0); q=.62*tl(nc,x*22+tm*3+hz*9,y*22-hz*7)+.32*tl(nm,x*41-tm*4+hz*31,y*41+hz*23)+.16*tl(nm,x*110+hz*60,y*110-tm*9); e=1-abs(hz*2-1)**2.2; d=(q*.5+cov*2.2-1.15)*e*ss(R+1.2,R-1.2,rr)
                if d<=0: continue
                d=min(d,1.)*th; al=1-math.exp(-d*st); sh=.30+.70*hz; l0=col[0]*sh+amb[0]; l1=col[1]*sh+amb[1]; l2=col[2]*sh+amb[2]
                for i in range(len(LP)): f=1/(LP[i,3]+(LP[i,0]-x)**2+(LP[i,1]-y)**2+(LP[i,2]-z)**2); l0+=LC[i,0]*f; l1+=LC[i,1]*f; l2+=LC[i,2]*f
                c0+=tr*al*l0; c1+=tr*al*l1; c2+=tr*al*l2; tr*=1-al
                if tr<.02: break
            O[r,c,0]=c0; O[r,c,1]=c1; O[r,c,2]=c2; O[r,c,3]=tr
    return O
@njit(**FM)
def dots(I,T,X,Y,Z,R,C,add,soft):
    "round soft spots with depth test; add: light, else paint"
    h,w=T.shape
    for k in range(len(X)):
        if Z[k]<=.05: continue
        r=max(R[k],.55); a=C[k,3]*min(1.,(R[k]/.55)**2) if R[k]<.55 else C[k,3]; m=2.6 if soft else 1.2; i0=max(0,int(X[k]-r*m)); i1=min(w-1,int(X[k]+r*m)+1); j0=max(0,int(Y[k]-r*m)); j1=min(h-1,int(Y[k]+r*m)+1)
        for j in range(j0,j1+1):
            for i in range(i0,i1+1):
                if T[j,i]<Z[k]-.02: continue
                q=((i-X[k])**2+(j-Y[k])**2)/(r*r); f=a*(math.exp(-q*1.1) if soft else min(1.,max(0.,(1.15-math.sqrt(q))*r+.2)))
                if f<.003: continue
                if add: I[j,i,0]+=C[k,0]*f; I[j,i,1]+=C[k,1]*f; I[j,i,2]+=C[k,2]*f
                else: I[j,i,0]=I[j,i,0]*(1-f)+C[k,0]*f; I[j,i,1]=I[j,i,1]*(1-f)+C[k,1]*f; I[j,i,2]=I[j,i,2]*(1-f)+C[k,2]*f
class W:
    "land + fixed meshes + moving meshes"
    def __init__(s,land=None,fixed=None): s.L=land; s.F=Sc(cat(fixed)) if fixed else None
    def draw(s,st,cam_,Wd,Hd,ss_=1.0,moving=None,fx=None,wave=None,trk=0):
        p,tg,lens=cam_[:3]; roll=cam_[3] if len(cam_)>3 else 0; w,h=int(round(Wd*ss_)),int(round(Hd*ss_)); R,o,F=cam(p,tg,lens,w,h,roll); D=rays(R,F,w,h).astype('f4'); T=np.full((h,w),1e9,'f4'); O=np.empty((h,w,3),'f4')
        by=D[...,2:3]; bg=np.array(st['bg'],'f4'); O[:]=bg*(1.15-.5*np.clip(by*2+.2,0,1)); sun=st['sun']; sc=np.array(st['sc'])*sun; fl=st['flash']; sky=np.array(st['sky'])+np.array([.55,.75,1.2])*fl; gnd=np.array(st['gnd'])+np.array([.1,.15,.25])*fl; Lp=[l for l in st['lights'] if max(l[4:7])>1e-4]; LP=np.array([l[:4] for l in Lp],'f8').reshape(-1,4); LC=np.array([l[4:7] for l in Lp],'f8').reshape(-1,3); mc=np.array(st['mc'])*(1+fl*4)
        hits=[]
        for sn in(s.F,Sc(moving) if moving is not None else None):
            if sn is None: continue
            q=sn.hit(o,D.reshape(-1,3)); hits.append((sn,q))
        tm_=np.full(h*w,1e9,'f4'); wh=np.full(h*w,-1,'i4')
        for i,(sn,q) in enumerate(hits): k=q['tfar']<tm_; k&=q['primID']>=0; tm_[k]=q['tfar'][k]; wh[k]=i
        fr_=tm_.copy(); best=None
        for Lk,L in enumerate([x for x in (s.L,getattr(s,'L2',None)) if x is not None]):
            L.veg(st['wilt'],st['wc'],st.get('shrink',.5)); H,(py,off)=L.H,L.py; Wf=np.zeros((2,2),'f4'); U=np.zeros(16); wv=wave[Lk] if isinstance(wave,(list,tuple)) else wave
            if wv is not None:
                up=cv2.resize(wv,(L.N,L.N),interpolation=cv2.INTER_LINEAR); H=np.maximum(H,up); py,off=pyramid(H); U[7]=1; Wf=up
            tl_=march(H,py,off,o,D,L.geo,fr_.reshape(h,w),9.985**2)
            if wv is None: sheet(tl_,D,o,float(st['wl']),L.geo,9.985**2)
            if Lk==0 and getattr(s,'L2',None) is not None: cutout(tl_,D,o,s.L2.geo,.03)
            ld=tl_<tm_.reshape(h,w)
            if not ld.any(): continue
            T=np.where(ld,tl_,T).astype('f4'); U[[0,1,2,3,4,5,6,8,10,11,12,13]]=[st['t'],st['wl'],st['wilt'],st['cs'],st['murk'],st['snow'],st['foam'],st['hope'],st['wc'][0],st['wc'][1],st['wet'],1/F]
            col=shade(D,o,np.where(ld,tl_,1e9).astype('f4'),H,L.G,L.V,L.C,L.K,L.S,L.A,L.geo,U,Wf,SUN,sc,sky,gnd,LP,LC,NW,NF,NC,st['mist'],mc,np.array([st['hot'],0.])); O=np.where(ld[...,None],col,O); tm_=np.where(ld.ravel(),tl_.ravel(),tm_).astype('f4'); wh=np.where(ld.ravel(),-1,wh)
        for i,(sn,q) in enumerate(hits):
            ix=np.nonzero(wh==i)[0]
            if not len(ix): continue
            d=D.reshape(-1,3)[ix]; t=q['tfar'][ix]; x=(o+d*t[:,None]).astype('f4'); sh=np.ones(len(ix),'f4')
            if sun>0:
                e=x+SUN.astype('f4')*.02
                for sm,_ in hits: sh=np.minimum(sh,(sm.dist(e,np.broadcast_to(SUN.astype('f4'),e.shape))>1e6).astype('f4'))
                r=np.hypot(x[:,0],x[:,1]); sh*=1-.97*np.clip((r-13.5)/7,0,1)**.7*(x[:,2]<30)
            p_=sn.p; hall=st['hall']; far=None; shade_mesh(ix.astype('i8'),d,o,t,q['u'][ix],q['v'][ix],q['primID'][ix],p_.N,p_.C,p_.A,sh,SUN,sc,sky*hall,gnd*hall,LP,LC,NM,st['mist'],mc,O,T,st['dark'])
        O=np.ascontiguousarray(O.astype('f4')); T=np.ascontiguousarray(T.astype('f4')); fogit(O,T,D,bg.astype('f8'),float(st.get('fog0',27)),float(st.get('fog1',30)))
        if st['cloud']>0:
            k=4; Ds=D[k//2::k,k//2::k].copy(); Ts=cv2.erode(T,np.ones((3,3)))[k//2::k,k//2::k].copy(); z0,z1=st.get('cz',(1.55,2.75)); cl=vclouds(np.ascontiguousarray(Ds),o,np.ascontiguousarray(Ts),0,st['cloud'],z0,z1,st['t'],np.array(st.get('cc',(.030,.040,.058)))+np.array([.3,.4,.6])*fl,np.array([.006,.008,.013]),LP,LC*.45,NC,NM,st.get('cR',12.),st.get('cth',3.2)); cl=cv2.GaussianBlur(cl,(0,0),1.1); cl=cv2.resize(cl,(w,h),interpolation=cv2.INTER_CUBIC); O=O*np.clip(cl[...,3:],0,1)+np.maximum(cl[...,:3],0)
        O=np.ascontiguousarray(O.astype('f4')); T=np.ascontiguousarray(T.astype('f4')); s.P=(R,o,F,w,h)
        if fx: 
            for f in fx: f(O,T,s.P,st)
        fo=cam_[4] if len(cam_)>4 else None; ap=cam_[5] if len(cam_)>5 else .05
        foc=np.linalg.norm(np.subtract(p,tg)) if fo is None else fo; O=dof(O,np.minimum(T,60),foc,ap,F,w); O=bloom(O,st.get('bl',.05),st.get('bth',1.1)); O=np.ascontiguousarray(O.astype('f4'))
        if ss_!=1: O=cv2.resize(O,(Wd,Hd),interpolation=cv2.INTER_AREA)
        return final(O,float(st['ex']),float(st['sat']))
# particles
def pts(P,rad,col,add=True,soft=True):
    def f(O,T,q,st):
        R,o,F,w,h=q; X,Y,Z=proj(R,o,F,w,h,P); r=np.asarray(rad)*F/np.maximum(Z,.05); c=np.broadcast_to(np.asarray(col,'f4'),(len(X),4)); k=(X>-200)&(X<w+200)&(Y>-200)&(Y<h+200)&(Z>.05); dots(O,T,X[k].astype('f8'),Y[k].astype('f8'),Z[k].astype('f8'),np.broadcast_to(r,X.shape)[k].astype('f8'),c[k].astype('f8'),add,soft)
    return f
def rain(t,n=2600,k=1.,R=11,zt=4.5,seed=1):
    def f(O,T,q,st):
        Rm,o,F,w,h=q; r=np.random.default_rng(seed); a=r.random((n,3)); z=zt-((a[:,2]*zt+t*9)%zt); x=(a[:,0]*2-1)*R+z*.12; y=(a[:,1]*2-1)*R; A=np.stack([x,y,z],1); B=A+np.array([.03,0,.24]); X,Y,Z=proj(Rm,o,F,w,h,A); X2,Y2,_=proj(Rm,o,F,w,h,B); L=np.zeros((h,w),'f4'); ix=np.nonzero((Z>.3)&(X>-50)&(X<w+50)&(Y>-50)&(Y<h+50)&(x*x+y*y<R*R))[0]
        for i in ix:
            j,c=int(np.clip(Y[i],0,h-1)),int(np.clip(X[i],0,w-1))
            if T[j,c]>Z[i]: cv2.line(L,(int(X[i]*8),int(Y[i]*8)),(int(X2[i]*8),int(Y2[i]*8)),float(min(1,5/Z[i])),max(1,int(.006*F/Z[i])),cv2.LINE_AA,3)
        O+=cv2.GaussianBlur(L,(0,0),.8)[...,None]*np.array([.10,.13,.17],'f4')*k*(1+st['flash']*4)
    return f
