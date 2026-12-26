# meshes in the same light as the land: embree for hits and shadows, own shading
import numpy as np,math,os
from numba import njit,prange
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from rn import FM,tl,ss,NM,NC
class Part:
    def __init__(s,P,N,C,A=None): s.P=P; s.N=N; s.C=C; s.A=np.ones(P.shape[:2],'f4') if A is None else A
    def at(s,M):
        M=np.asarray(M,'f4'); R=M[:3,:3]; Q=np.linalg.inv(R).T; N=s.N@Q.T; N=N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); return Part(s.P@R.T+M[:3,3],N.astype('f4'),s.C,s.A)
    def paint(s,rgb,rough=None,metal=None,glow=None):
        C=s.C.copy(); C[:,:3]=rgb
        for i,v in((3,rough),(4,metal),(5,glow)):
            if v is not None: C[:,i]=v
        return Part(s.P,s.N,C,s.A)
def load(n): q=np.load(f'mesh/{n}.npz'); return Part(q['P'],q['N'],q['C'],q['A'] if 'A' in q else None)
def cat(L): return Part(*[np.concatenate([getattr(p,k) for p in L]) for k in 'PNCA'])
def TR(x=0,y=0,z=0,s=1,rz=0,rx=0,ry=0):
    c,d=math.cos(rz),math.sin(rz); Z=np.array([[c,-d,0],[d,c,0],[0,0,1]]); c,d=math.cos(rx),math.sin(rx); X=np.array([[1,0,0],[0,c,-d],[0,d,c]]); c,d=math.cos(ry),math.sin(ry); Y=np.array([[c,0,d],[0,1,0],[-d,0,c]]); M=np.eye(4); S=np.diag(s if np.ndim(s) else (s,s,s)); M[:3,:3]=Z@X@Y@S; M[:3,3]=(x,y,z); return M
class Sc:
    def __init__(s,part): s.p=part; s.s=rs.EmbreeScene(); s.m=TriangleMesh(s.s,part.P.astype('f4'))
    def hit(s,o,d,far=None):
        o=np.ascontiguousarray(np.broadcast_to(np.asarray(o,'f4'),d.shape),'f4'); return s.s.run(o,np.ascontiguousarray(d,'f4'),dists=far,output=1)
    def dist(s,o,d): o=np.ascontiguousarray(np.broadcast_to(np.asarray(o,'f4'),d.shape),'f4'); return s.s.run(o,np.ascontiguousarray(d,'f4'),query='DISTANCE')
def hemi(N,k,rng):
    u=rng.random((len(N),k,2)); r=np.sqrt(u[...,0]); a=2*np.pi*u[...,1]; h=np.where(np.abs(N[:,2:3])<.9,np.array([[0,0,1.]]),np.array([[1.,0,0]])); t=np.cross(h,N); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(N,t); return (t[:,None]*(r*np.cos(a))[...,None]+b[:,None]*(r*np.sin(a))[...,None]+N[:,None]*np.sqrt(np.maximum(0,1-u[...,0]))[...,None]).astype('f4')
def bake_ao(part,occ=None,k=40,reach=3.,floor=None):
    "light that reaches every corner from the open half-space"
    S=occ or Sc(part); P=part.P.reshape(-1,3); N=part.N.reshape(-1,3); key=np.round(np.concatenate([P*2000,N*20],1)).astype('i8'); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); p,n=P[ix],N[ix]; rng=np.random.default_rng(0); A=np.zeros(len(p),'f4')
    for i in range(0,len(p),40000): q=p[i:i+40000]; m=n[i:i+40000]; d=hemi(m,k,rng); o=np.repeat((q+m*reach*.004)[:,None],k,1); t=S.dist(o.reshape(-1,3),d.reshape(-1,3)).reshape(len(q),k); A[i:i+40000]=np.clip(t/reach,0,1).mean(1)
    part.A=A[inv.ravel()].reshape(-1,3); return part
@njit(parallel=True,**FM)
def shade_mesh(IX,D,o,T,U_,V_,TI,N,C,A,SH,sun,sc,sky,gnd,LP,LC,nm,mist,mcol,O,MT,dark):
    "adds the mesh pixels to O (h,w,3) where they are in front. IX = flat pixel index of each ray"
    w=O.shape[1]
    for k in prange(len(IX)):
        r=IX[k]//w; c=IX[k]%w; t=T[k]; i=TI[k]; u,v=U_[k],V_[k]; q=1-u-v; nx=N[i,0,0]*q+N[i,1,0]*u+N[i,2,0]*v; ny=N[i,0,1]*q+N[i,1,1]*u+N[i,2,1]*v; nz=N[i,0,2]*q+N[i,1,2]*u+N[i,2,2]*v; l=1/math.sqrt(nx*nx+ny*ny+nz*nz+1e-12); nx*=l; ny*=l; nz*=l; dx,dy,dz=D[k,0],D[k,1],D[k,2]
        if nx*dx+ny*dy+nz*dz>0: nx,ny,nz=-nx,-ny,-nz
        x=o[0]+dx*t; y=o[1]+dy*t; z=o[2]+dz*t; ao=A[i,0]*q+A[i,1]*u+A[i,2]*v; a0,a1,a2=C[i,0]**2,C[i,1]**2,C[i,2]**2; ro=C[i,3]; me=C[i,4]; gl=C[i,5]; ao=ao*ao*.5+ao*.5
        if me<.5 and ro<.45 and gl<=0:     # veins in the stone
            e=tl(nm,x*60+z*37,y*60-z*51); f=tl(nm,x*23-z*19+e*7,y*23+z*29+e*5); ve=math.exp(-abs(f)*9)*.20+.04*e; a0*=1-ve; a1*=1-ve; a2*=1-ve*.9
        a0*=dark; a1*=dark; a2*=dark
        nl=nx*sun[0]+ny*sun[1]+nz*sun[2]; s=SH[k]; wrap=max(0.,(nl+.18)/1.18) if me<.5 else max(0.,nl); up=.5+.5*nz; ci=max(0.,-(nx*dx+ny*dy+nz*dz)); F=.04+.96*(1-ci)**5
        d0=sc[0]*wrap*s+(sky[0]*up+gnd[0]*(1-up))*ao; d1=sc[1]*wrap*s+(sky[1]*up+gnd[1]*(1-up))*ao; d2=sc[2]*wrap*s+(sky[2]*up+gnd[2]*(1-up))*ao; rx=dx+2*ci*nx; ry=dy+2*ci*ny; rz=dz+2*ci*nz; g=2./max(.02,ro**3); sp=max(0.,rx*sun[0]+ry*sun[1]+rz*sun[2])**g*(.25+g*.02)*s; en=(.25+.75*ss(-.3,.9,rz))*ao
        s0,s1,s2=sc[0]*sp+sky[0]*1.3*en,sc[1]*sp+sky[1]*1.3*en,sc[2]*sp+sky[2]*1.3*en
        for j in range(len(LP)):
            lx=LP[j,0]-x; ly=LP[j,1]-y; lz=LP[j,2]-z; dd=lx*lx+ly*ly+lz*lz; dl=math.sqrt(dd); lx/=dl; ly/=dl; lz/=dl; h=max(0.,nx*lx+ny*ly+nz*lz)/(LP[j,3]+dd)*(.3+.7*ao); d0+=LC[j,0]*h; d1+=LC[j,1]*h; d2+=LC[j,2]*h; p=max(0.,rx*lx+ry*ly+rz*lz)**min(g,80.)*(.25+min(g,80.)*.02)/(LP[j,3]+dd); s0+=LC[j,0]*p; s1+=LC[j,1]*p; s2+=LC[j,2]*p
        if me>.5: c0,c1,c2=a0*(d0*.35+s0*1.1),a1*(d1*.35+s1*1.1),a2*(d2*.35+s2*1.1)
        else: k_=F*(1-ro); c0,c1,c2=a0*d0+s0*k_,a1*d1+s1*k_,a2*d2+s2*k_
        c0+=C[i,0]**2*gl; c1+=C[i,1]**2*gl; c2+=C[i,2]**2*gl; m=1-math.exp(-mist*t); O[r,c,0]=c0*(1-m)+mcol[0]*m; O[r,c,1]=c1*(1-m)+mcol[1]*m; O[r,c,2]=c2*(1-m)+mcol[2]*m; MT[r,c]=t
