# Our own renderer: height-map world (land, trees, houses, moving water) + meshes (statues, basin, boats) in one light. CPU only.
import numpy as np,math,cv2,os
from numba import njit,prange,set_num_threads
FM=dict(cache=True,fastmath=True)
@njit(**FM)
def mips_(H):
    pass
def pyramid(H):
    L=[H.astype('f4')]; k=0
    # level 0 = max over the 4 corners of a cell
    a=H; c=np.maximum(np.maximum(a[:-1,:-1],a[1:,:-1]),np.maximum(a[:-1,1:],a[1:,1:])); c=np.pad(c,((0,1),(0,1)),mode='edge'); P=[c.astype('f4')]
    while P[-1].shape[0]>4: b=P[-1]; P.append(np.maximum(np.maximum(b[::2,::2],b[1::2,::2]),np.maximum(b[::2,1::2],b[1::2,1::2])))
    off=np.cumsum([0]+[p.size for p in P]).astype('i8'); return np.concatenate([p.ravel() for p in P]).astype('f4'),off
@njit(**FM)
def bil(A,x,y):
    N=A.shape[0]; x=min(max(x,0.),N-1.001); y=min(max(y,0.),N-1.001); i=int(x); j=int(y); a=x-i; b=y-j
    return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
@njit(parallel=True,**FM)
def march(H,P,off,o,D,geo,tmax,R2):
    "first hit of every ray with the height map inside the round basin; distance or 1e9"
    x0,y0,pu=geo[0],geo[1],geo[2]; N=H.shape[0]; h,w=D.shape[:2]; T=np.full((h,w),np.float32(1e9)); LM=len(off)-2; zt=0.
    for v in range(P.shape[0]-1,off[LM]-1,-1): zt=max(zt,P[v])
    zt+=.001
    for r in prange(h):
        for c in range(w):
            dx,dy,dz=D[r,c,0],D[r,c,1],D[r,c,2]; t=.02; te=float(tmax[r,c])
            # round basin
            a=dx*dx+dy*dy; b=o[0]*dx+o[1]*dy; q=o[0]*o[0]+o[1]*o[1]-R2
            if a>1e-12:
                s=b*b-a*q
                if s<=0: continue
                s=math.sqrt(s); t=max(t,(-b-s)/a); te=min(te,(-b+s)/a)
            # patch square
            for ax in range(2):
                d_=dx if ax==0 else dy; p_=o[ax]; lo=x0 if ax==0 else y0-(N-1)/pu; hi=x0+(N-1)/pu if ax==0 else y0
                if abs(d_)>1e-12:
                    u=(lo-p_)/d_; v=(hi-p_)/d_
                    if u>v: u,v=v,u
                    t=max(t,u+1e-5); te=min(te,v-1e-5)
                elif p_<lo or p_>hi: te=-1
            if dz<-1e-9: t=max(t,(zt-o[2])/dz) if o[2]>zt else t
            elif o[2]>zt: continue
            if dz<0: te=min(te,(-3.-o[2])/dz)
            if t>=te: continue
            gx=dx*pu; gy=-dy*pu; ox=(o[0]-x0)*pu; oy=(y0-o[1])*pu; L=LM; it=0
            while t<te and it<900:
                it+=1; X=ox+gx*t; Y=oy+gy*t; sz=1<<L; n=max(1,N>>L); i=min(max(int(X/sz),0),n-1); j=min(max(int(Y/sz),0),n-1)
                ex=((i+1)*sz-X)/gx if gx>1e-9 else ((i*sz-X)/gx if gx<-1e-9 else 1e9); ey=((j+1)*sz-Y)/gy if gy>1e-9 else ((j*sz-Y)/gy if gy<-1e-9 else 1e9); st=max(min(ex,ey),0.)+1e-5; z=o[2]+dz*t; zm=min(z,z+dz*st)
                if zm>P[off[L]+j*n+i]:
                    t+=st
                    if L<LM: L+=1
                elif L>0: L-=1
                else:
                    e0=t; f0=z-bil(H,X,Y); hit=False
                    if f0<=0: T[r,c]=t; break
                    for k in range(1,4):
                        e1=t+st*k/3; f1=o[2]+dz*e1-bil(H,ox+gx*e1,oy+gy*e1)
                        if f1<=0: T[r,c]=e0+(e1-e0)*f0/(f0-f1+1e-9); hit=True; break
                        e0=e1; f0=f1
                    if hit: break
                    t+=st
                    if L<LM: L+=1
    return T
@njit(parallel=True,**FM)
def sunmap(H,geo,s,soft,M):
    "soft shadow of the heights on themselves, on an M grid"
    x0,y0,pu=geo[0],geo[1],geo[2]; N=H.shape[0]; O=np.ones((M,M),np.float32); k=N/M; sh=math.hypot(s[0],s[1]); ux,uy=s[0]/sh,-s[1]/sh; tz=s[2]/sh/pu; hm=H.max()
    for r in prange(M):
        for c in range(M):
            X=(c+.5)*k; Y=(r+.5)*k; z=bil(H,X,Y)+.004; m=1.; d=1.6
            while True:
                x=X+ux*d; y=Y+uy*d; zz=z+tz*d
                if zz>hm or x<0 or y<0 or x>=N-1 or y>=N-1: break
                g=(zz-bil(H,x,y))/(d/pu*soft)
                if g<m: 
                    m=g
                    if m<=-1: break
                d*=1.035; d+=.9
            m=min(max((m+1)*.5,0.),1.); O[r,c]=m*m*(3-2*m)
    return O
@njit(parallel=True,**FM)
def aomap(H,geo,M):
    pu=geo[2]; N=H.shape[0]; O=np.ones((M,M),np.float32); k=N/M
    for r in prange(M):
        for c in range(M):
            X=(c+.5)*k; Y=(r+.5)*k; z=bil(H,X,Y)+.001; s=0.
            for a in range(10):
                an=a*.6283+((r*7+c*13)%5)*.1256; ux,uy=math.cos(an),math.sin(an); m=0.; d=2.
                while d<90*pu/200: m=max(m,(bil(H,X+ux*d,Y+uy*d)-z)/(d/pu)); d*=1.5
                s+=1-m/math.sqrt(1+m*m)
            O[r,c]=s/10
    return O
def cam(p,t,lens,W,H,roll=0):
    f=np.subtract(t,p).astype('f8'); f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
    if roll: c,s=math.cos(roll),math.sin(roll); r,u=r*c+u*s,u*c-r*s
    F=lens/36*max(W,H)*(1 if W>=H else 1.0); return np.stack([r,u,f]),np.asarray(p,'f8'),F
def rays(R,F,W,H,j=(0,0)):
    y,x=np.mgrid[0:H,0:W].astype('f4'); d=np.stack([(x+j[0]-(W-1)/2)/F,-(y+j[1]-(H-1)/2)/F,np.ones_like(x)],-1)@R.astype('f4'); return d/np.linalg.norm(d,axis=-1,keepdims=True)
def proj(R,o,F,W,H,P):
    q=(np.asarray(P,'f8')-o)@R.T; z=np.maximum(q[...,2],1e-4); return q[...,0]/z*F+(W-1)/2,-q[...,1]/z*F+(H-1)/2,q[...,2]
# tileable noise for water, clouds and marble
_r=np.random.default_rng(1)
def tile(n,b,seed):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(f,f)); s=np.exp(-((np.log(np.maximum(k,.5)/b))/.75)**2); x=np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*s)); return ((x-x.mean())/x.std()).astype('f4')
NW=tile(512,14,2); NF=tile(512,30,3); NC=tile(512,5,4); NM=tile(512,8,6)
@njit(**FM)
def tl(A,x,y):
    N=A.shape[0]; x=x%N; y=y%N; i=int(x); j=int(y); a=x-i; b=y-j; i=i%N; j=j%N; i1=(i+1)%N; j1=(j+1)%N
    return (A[j,i]*(1-a)+A[j,i1]*a)*(1-b)+(A[j1,i]*(1-a)+A[j1,i1]*a)*b
@njit(**FM)
def ss(a,b,x): x=min(max((x-a)/(b-a),0.),1.); return x*x*(3-2*x)
@njit(parallel=True,**FM)
def shade(D,o,T,H,G,V,C,K,S,A,geo,U,W,sun,sc,sky,gnd,LP,LC,nw,nf,nc,mist,mc,hot):
    """land and water. U = numbers: 0 time 1 water level 2 wilt reach 3 cloud shadow 4 murk 5 snow 6 foam 7 wave on 8 hope reach 9 dead look 10 wilt x 11 wilt y 12 wet 13 pixel size"""
    x0,y0,pu=geo[0],geo[1],geo[2]; h,w=T.shape; O=np.zeros((h,w,3),np.float32); kS=S.shape[0]/H.shape[0]; tm=U[0]; wl=U[1]; N=H.shape[0]
    for r in prange(h):
        for c in range(w):
            t=T[r,c]
            if t>1e8: continue
            dx,dy,dz=D[r,c,0],D[r,c,1],D[r,c,2]; x=o[0]+dx*t; y=o[1]+dy*t; z=o[2]+dz*t; X=(x-x0)*pu; Y=(y0-y)*pu; lod=max(1.,t*U[13]*pu/max(.25,-dz+.15)); i=min(max(int(X+.5),0),N-1); j=min(max(int(Y+.5),0),N-1)
            wh=wl if U[7]<.5 else bil(W,X*(W.shape[0]-1)/(N-1),Y*(W.shape[0]-1)/(N-1)); water=z<wh+.0015
            cs=1.
            if U[3]>0: cs=1-U[3]*ss(-.1,1.0,tl(nc,x*16+tm*5,y*16+tm*2))
            sh=bil(S,X*kS,Y*kS)*cs; ao=bil(A,X*kS,Y*kS)
            # wilt: runs outwards from one place, ragged edge
            rr=math.hypot(x-U[10],y-U[11])+.55*tl(nc,x*20,y*20); wi=ss(0.,1.,(U[2]-rr)/.9); k=K[j,i]/255.; al0=(C[j,i,0]/255.)**2.0; al1=(C[j,i,1]/255.)**2.0; al2=(C[j,i,2]/255.)**2.0
            if wi>0 and k>0:
                l=.30*al0+.6*al1+.1*al2; b0=.30*(1.2*l+.10); b1=.215*(1.2*l+.10); b2=.13*(1.2*l+.10); g_=.55*l+.045; q=ss(.35,1.,wi); e0=b0*1.9*(1-q)+g_*1.05*q; e1=b1*1.5*(1-q)+g_*.98*q; e2=b2*1.2*(1-q)+g_*.90*q; m=min(1.,wi*2.2)*k; al0=al0*(1-m)+e0*m; al1=al1*(1-m)+e1*m; al2=al2*(1-m)+e2*m
            if U[5]>0:
                sn=U[5]*ss(-.6,.5,tl(nc,x*30,y*30)+U[5]*2-1); al0=al0*(1-sn)+.80*sn; al1=al1*(1-sn)+.84*sn; al2=al2*(1-sn)+.90*sn
            if U[12]>0: al0*=1-.35*U[12]; al1*=1-.35*U[12]; al2*=1-.35*U[12]
            e=max(1.,min(lod*.8,10.)); 
            hx=(bil(H,X+e,Y)-bil(H,X-e,Y))*pu/(2*e); hy=-(bil(H,X,Y+e)-bil(H,X,Y-e))*pu/(2*e); l=1/math.sqrt(hx*hx+hy*hy+1); nx,ny,nz=-hx*l,-hy*l,l
            if water:
                bed=G[j,i]; dep=max(wh-bed,0.); vis=math.exp(-dep*(5.+9*U[4])/max(.25,-dz)); a=1.35*(1 if lod<6 else 6/lod); gx=0.;gy=0.
                for q,s_,v_,g_ in ((nw,34.,1.,.026),(nf,80.,1.7,.016),(nw,11.,.6,.040)):
                    u1=x*s_+tm*v_*7; u2=y*s_-tm*v_*4; d0=tl(q,u1,u2); gx+=(tl(q,u1+1,u2)-d0)*g_*a*3; gy+=(tl(q,u1,u2+1)-d0)*g_*a*3
                    u1=y*s_*.83-tm*v_*6+99; u2=x*s_*.83+tm*v_*3; d0=tl(q,u1,u2); gy+=(tl(q,u1+1,u2)-d0)*g_*a*2; gx+=(tl(q,u1,u2+1)-d0)*g_*a*2
                if U[7]>.5: gx+=hx*.9; gy+=hy*.9
                l=1/math.sqrt(gx*gx+gy*gy+1); nx,ny,nz=-gx*l,-gy*l,l; ci=max(.02,-(dx*nx+dy*ny+dz*nz)); fr=.02+.98*(1-ci)**5; rx=dx+2*ci*nx; ry=dy+2*ci*ny; rz=abs(dz+2*ci*nz)
                sp=max(0.,rx*sun[0]+ry*sun[1]+rz*sun[2]); gl=(sp**260*5.+sp**40*.22)*cs*ss(.0,.6,sh); kd=ss(.0,.35,dep)
                mk=U[4]; w0=(.055*(1-kd)+.008*kd)*(1-mk)+.040*mk; w1=(.33*(1-kd)+.075*kd)*(1-mk)+.062*mk; w2=(.36*(1-kd)+.17*kd)*(1-mk)+.075*mk
                il=.35+.65*sh; br0=(sc[0]*sun[2]*il+sky[0]); br1=(sc[1]*sun[2]*il+sky[1]); br2=(sc[2]*sun[2]*il+sky[2]); env=.35+.65*rz
                c0=(al0*vis*.75+w0*(1-vis))*br0*(1-fr)+fr*sky[0]*1.9*env+gl*sc[0]; c1=(al1*vis*.95+w1*(1-vis))*br1*(1-fr)+fr*sky[1]*1.9*env+gl*sc[1]; c2=(al2*vis+w2*(1-vis))*br2*(1-fr)+fr*sky[2]*1.9*env+gl*sc[2]
                fo=0.
                nn=tl(nf,x*52+tm*3,y*52-tm*2)*.5+tl(nw,x*30-tm*2,y*30+tm*3)*.5; sw=.5+.5*math.sin(dep*300-tm*1.6+nn*1.5); fo=ss(.020+.02*U[6],.0,dep+nn*.005)*(.55+.45*sw)*ss(-1.0,.4,nn+.4)
                if U[7]>.5: cr=math.hypot(hx,hy); n2=tl(nf,x*120+tm*5,y*120-tm*4)*.5+tl(nf,x*61-tm*4,y*61)*.5; fo=max(fo,ss(.55,1.5,cr+n2*.45)*.95)
                if U[6]>0: n3=abs(tl(nf,x*46+tm*3,y*46)*.6+tl(nf,x*100-tm*4,y*100+tm*2)*.4); fo=max(fo,U[6]*ss(.16,.02,n3)*ss(.2,1.4,tl(nc,x*20+tm*4,y*20))*.55)
                fo=min(1.,fo); f0=.82*br0; f1=.86*br1; f2=.88*br2; c0=c0*(1-fo)+f0*fo; c1=c1*(1-fo)+f1*fo; c2=c2*(1-fo)+f2*fo; ndl=nz
            else:
                nl=nx*sun[0]+ny*sun[1]+nz*sun[2]; ndl=max(0.,nl*.88+.12*(V[j,i]>.002)+.0)*sh; up=.5+.5*nz; b=ao*ao*.35+ao*.65
                c0=al0*(sc[0]*ndl+(sky[0]*up+gnd[0]*(1-up))*b); c1=al1*(sc[1]*ndl+(sky[1]*up+gnd[1]*(1-up))*b); c2=al2*(sc[2]*ndl+(sky[2]*up+gnd[2]*(1-up))*b)
                wetb=ss(.05,.0,z-wh)*.35; c0*=1-wetb; c1*=1-wetb; c2*=1-wetb
            for q in range(len(LP)):
                lx=LP[q,0]-x; ly=LP[q,1]-y; lz=LP[q,2]-z; d2=lx*lx+ly*ly+lz*lz; dl=math.sqrt(d2); nl=max(0.,(nx*lx+ny*ly+nz*lz)/dl)*.8+.2; f=nl/(LP[q,3]+d2); a0,a1,a2=(al0,al1,al2) if not water else (.10,.14,.16); c0+=a0*LC[q,0]*f; c1+=a1*LC[q,1]*f; c2+=a2*LC[q,2]*f
            if hot[0]>0:   # houses with a light in the window
                if K[j,i]==0 and C[j,i,0]>225 and C[j,i,2]>200 and not water: c0+=hot[0]*1.0; c1+=hot[0]*.55; c2+=hot[0]*.16
            if U[8]>0:     # hope: a blue ring of light running outwards
                rr=math.hypot(x-U[10],y-U[11]); g=math.exp(-((rr-U[8])/.35)**2)*1.6+.28*ss(.5,-.5,rr-U[8]); c0+=g*.10*(al0+.10); c1+=g*.75*(al1+.12); c2+=g*1.6*(al2+.16)
            m=1-math.exp(-mist*t)
            O[r,c,0]=c0*(1-m)+mc[0]*m; O[r,c,1]=c1*(1-m)+mc[1]*m; O[r,c,2]=c2*(1-m)+mc[2]*m
    return O
def tone(x,ex=1.0):
    x=np.maximum(x,0)*ex; a,b,c,d,e=2.51,.03,2.43,.59,.14; y=np.clip((x*(a*x+b))/(x*(c*x+d)+e),0,1); return y**(1/2.2)
def bloom(x,k=.045,th=1.0):
    h,w=x.shape[:2]; s=cv2.resize(np.maximum(x-th,0),(w//4,h//4),interpolation=cv2.INTER_AREA); s=np.minimum(s,8); b=sum(cv2.GaussianBlur(s,(0,0),q) for q in(2*w/1920,6*w/1920,16*w/1920)); return x+k*cv2.resize(b.astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR)
def dof(x,T,foc,ap,F,W):
    "miniature look: sharpness falls away before and behind the focus distance"
    if ap<=0: return x
    coc=np.abs(1/np.maximum(T,.05)-1/foc)*ap*F; T_=T; near=T<foc; c=cv2.GaussianBlur(np.minimum(coc,40*W/1920).astype('f4'),(0,0),2.5*W/1920); out=x; lv=[0,2.2*W/1920,5*W/1920,11*W/1920,22*W/1920]; im=[x]+[cv2.GaussianBlur(x,(0,0),s) for s in lv[1:]]
    for i in range(1,len(lv)): k=np.clip((c-lv[i-1])/(lv[i]-lv[i-1]),0,1)[...,None]; out=out*(1-k)+im[i]*k
    return out.astype('f4')
@njit(parallel=True,**FM)
def dofmix(x,a,b,c,d,k,l1,l2,l3,l4):
    h,w=k.shape; O=np.empty((h,w,3),np.float32)
    for j in prange(h):
        for i in range(w):
            v=k[j,i]; k1=min(1.,v/l1); k2=min(1.,max(0.,(v-l1)/(l2-l1))); k3=min(1.,max(0.,(v-l2)/(l3-l2))); k4=min(1.,max(0.,(v-l3)/(l4-l3)))
            for q in range(3):
                o=x[j,i,q]
                if k1>0: o=o*(1-k1)+a[j,i,q]*k1
                if k2>0: o=o*(1-k2)+b[j,i,q]*k2
                if k3>0: o=o*(1-k3)+c[j,i,q]*k3
                if k4>0: o=o*(1-k4)+d[j,i,q]*k4
                O[j,i,q]=o
    return O
def dof(x,T,foc,ap,F,W):
    "miniature look: sharpness falls away before and behind the focus distance"
    if ap<=0: return x
    h,w=T.shape; coc=np.minimum(np.abs(1/np.maximum(T,.05)-1/foc)*ap*F,40*W/1920).astype('f4'); c=cv2.GaussianBlur(coc,(0,0),2.5*W/1920); u=W/1920; l=[2.2*u,5*u,11*u,22*u]; m=float(c.max())
    if W<1000: im=[cv2.GaussianBlur(x,(0,0),s) for s in l]
    else:
        up=lambda y:cv2.resize(y,(w,h),interpolation=cv2.INTER_LINEAR); im=[cv2.GaussianBlur(x,(0,0),l[0])]
        h2=cv2.resize(x,(w//2,h//2),interpolation=cv2.INTER_AREA) if m>l[0] else None; im.append(up(cv2.GaussianBlur(h2,(0,0),l[1]/2)) if m>l[0] else im[0]); q=cv2.resize(h2,(w//4,h//4),interpolation=cv2.INTER_AREA) if m>l[1] else None
        im.append(up(cv2.GaussianBlur(q,(0,0),l[2]/4)) if m>l[1] else im[0]); im.append(up(cv2.GaussianBlur(q,(0,0),l[3]/4)) if m>l[2] else im[0])
    return dofmix(x,*im,c,*l)
@njit(parallel=True,**FM)
def fogit(O,T,D,bg,f0,f1):
    h,w=T.shape
    for j in prange(h):
        for i in range(w):
            t=T[j,i]
            if t<1e8:
                k=min(1.,max(0.,(t-f0)/f1))
                if k>0:
                    v=1.15-.5*min(1.,max(0.,D[j,i,2]*2+.2))
                    for q in range(3): O[j,i,q]=O[j,i,q]*(1-k)+bg[q]*v*k
@njit(parallel=True,**FM)
def final(O,ex,sat):
    h,w=O.shape[:2]; R=np.empty((h,w,3),np.uint8); p=1/2.2
    for j in prange(h):
        for i in range(w):
            a=0.; y=np.empty(3)
            for q in range(3): x=max(0.,O[j,i,q])*ex; y[q]=min(1.,max(0.,(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)))**p
            l=y[0]*.3+y[1]*.59+y[2]*.11; v=((i/w-.5)**2+(j/h-.5)**2)*2; g=1-.30*min(1.,max(0.,v-.10))
            for q in range(3): R[j,i,q]=np.uint8(min(1.,max(0.,l+(y[q]-l)*sat))*g*255+.5)
    return R
@njit(parallel=True,**FM)
def sheet(T,D,o,wl,geo,r2):
    "flat water: nearer of the land hit and the water plane"
    h,w=T.shape; x0,y0,pu,N=geo[0],geo[1],geo[2],geo[3]; s=(N-1)/pu
    for j in prange(h):
        for i in range(w):
            dz=D[j,i,2]
            if dz<-1e-6:
                t=(wl-o[2])/dz
                if t<T[j,i]:
                    x=o[0]+D[j,i,0]*t; y=o[1]+D[j,i,1]*t
                    if x*x+y*y<=r2 and x>=x0 and x<=x0+s and y<=y0 and y>=y0-s: T[j,i]=t
@njit(parallel=True,**FM)
def cutout(T,D,o,geo,e):
    h,w=T.shape; x0,y0,pu,N=geo[0],geo[1],geo[2],geo[3]; s=(N-1)/pu
    for j in prange(h):
        for i in range(w):
            t=min(T[j,i],1e4); x=o[0]+D[j,i,0]*t; y=o[1]+D[j,i,1]*t
            if x>x0+e and x<x0+s-e and y<y0-e and y>y0-s+e: T[j,i]=1e9
