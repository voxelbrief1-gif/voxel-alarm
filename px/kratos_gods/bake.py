# The model of Greece as height + colour maps. patch(name,cx,cy,half,N) bakes any square of it in any detail (same trees and houses everywhere).
import numpy as np,cv2,math,os
from numba import njit,prange
from scipy.ndimage import map_coordinates
D=np.load('dem.npy'); PC=(1672.,1645.); PU=163.0   # centre pixel, pixels per unit (circle radius 10)
OL=(22.35,40.085)
def ll(lon,lat):
    Z=9; X=(lon+180)/360*2**Z; Y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*2**Z
    return ((X-283.4488888888889)*256-PC[0])/PU,-((Y-190.2543510221185)*256-PC[1])/PU
def m2z(m): return np.where(m>0,.235*np.power(np.maximum(m,0)/1000.,.95),.55*np.maximum(m,-6000)/1000.*.55)
def _pre():
    d=D.copy(); s=.45*cv2.GaussianBlur(np.maximum(d,0),(0,0),1.6)+.55*cv2.GaussianBlur(np.maximum(d,0),(0,0),4.5); land=(d>.5).astype('f4'); land=cv2.GaussianBlur(land,(0,0),1.0); L8=(land>.5).astype('u1'); sea=cv2.distanceTransform(1-L8,cv2.DIST_L2,5)/PU; inl=cv2.distanceTransform(L8,cv2.DIST_L2,5)/PU; z=np.where(land>.5,.004+.020*np.minimum(1,inl/.05)+m2z(np.maximum(s,0)),-(.004+.055*np.minimum(1,sea/.11)+.42*(1-np.exp(-np.maximum(0,sea-.08)/.55)))).astype('f4')
    ox,oy=ll(*OL); y,x=np.mgrid[0:z.shape[0],0:z.shape[1]].astype('f4'); X=(x-PC[0])/PU; Y=-(y-PC[1])/PU; r=np.hypot(X-ox,Y-oy); z+=(.95*np.exp(-(r/.40)**1.35)*(land>.5)); z=cv2.GaussianBlur(z,(0,0),.8); return z     # Olympus stands out
if not os.path.exists('dz.npy'): np.save('dz.npy',_pre())
DZ=np.load('dz.npy')
def base(X,Y,o=3): return map_coordinates(DZ,[(-Y*PU+PC[1]).ravel(),(X*PU+PC[0]).ravel()],order=1 if o==1 else 3,mode='nearest',prefilter=False if o!=1 else True).reshape(np.shape(X)).astype('f4')
if not os.path.exists('dzp.npy'):
    from scipy.ndimage import spline_filter; np.save('dzp.npy',spline_filter(DZ,3).astype('f4'))
DP=np.load('dzp.npy')
def base3(X,Y): return map_coordinates(DP,[(-Y*PU+PC[1]).ravel(),(X*PU+PC[0]).ravel()],order=3,mode='nearest',prefilter=False).reshape(np.shape(X)).astype('f4')
def vnoise(X,Y,f,seed,oct=4):
    R=np.random.default_rng(seed); T=R.random((257,257)).astype('f4'); T[256]=T[0]; T[:,256]=T[:,0]; X=X+31.7; Y=Y+27.3; o=np.zeros(X.shape,'f4'); a=.5; s=0
    for k in range(oct): o+=a*cv2.remap(T,((X*f)%256).astype('f4'),((Y*f)%256).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); s+=a; a*=.5; f*=2.03
    return o/s
# --- things on the land, one list for every patch
TOWNS=[(23.73,37.98,46),(22.94,40.64,30),(21.73,38.25,20),(22.43,37.07,16),(25.14,35.34,18),(24.02,35.51,12),(22.88,37.94,14),(23.32,38.32,12),(22.42,39.64,16),(22.94,39.36,12),(20.85,39.66,10),(21.43,37.64,12),(22.11,37.04,10),(24.41,40.94,12),(25.87,40.85,9),(26.4,40.1,10),(27.14,38.42,18),(27.43,37.04,8),(26.97,37.75,7),(26.14,38.37,8),(26.55,39.1,8),(25.24,39.88,6),(25.37,37.10,8),(24.94,37.44,7),(25.46,36.40,7),(23.0,36.75,9),(22.57,36.76,7),(20.63,38.18,7),(20.9,37.78,6),(19.92,39.62,8),(23.6,38.46,10),(24.02,38.03,8),(22.8,37.57,10),(23.35,40.3,8),(21.3,38.37,8),(22.86,38.9,8),(24.0,40.2,6),(28.0,36.3,9),(27.3,39.6,9),(21.92,40.52,9),(21.4,41.0,8),(23.55,41.09,9),(20.98,39.16,7),(25.7,35.0,6),(22.4,38.53,8),(21.75,39.55,7)]
def things():
    if os.path.exists('things.npz'): q=np.load('things.npz'); return q['T'],q['H']
    R=np.random.default_rng(5); H=[]
    for lo,la,n in TOWNS:
        cx,cy=ll(lo,la); k=0; tr=0; got=[]
        while k<n and tr<4000:
            tr+=1; r=(.06+.055*math.sqrt(k))*abs(R.normal(1,.35)); a=R.uniform(0,6.283); x,y=cx+r*math.cos(a),cy+r*math.sin(a); z=float(base(np.array([[x]]),np.array([[y]]),1)[0,0]); w,l=R.uniform(.026,.040),R.uniform(.032,.055)
            if z<.02 or z>.42 or np.hypot(x,y)>9.7: continue
            if any(math.hypot(x-g[0],y-g[1])<.075 for g in got): continue
            got.append((x,y)); H.append((x,y,R.choice([0,.3,1.57,1.2])+R.normal(0,.12),w,l,R.uniform(.030,.055),R.integers(0,4),z)); k+=1
    H=np.array(H,'f4'); X=R.uniform(-9.9,9.9,150000); Y=R.uniform(-9.9,9.9,150000); X,Y=X.astype('f4'),Y.astype('f4'); z=base(X[None],Y[None],1)[0]; e=.04; sl=np.hypot(base(X[None]+e,Y[None],1)[0]-z,base(X[None],Y[None]+e,1)[0]-z)/e
    dn=vnoise(X.reshape(300,500),Y.reshape(300,500),1.1,3).ravel(); ok=(np.hypot(X,Y)<9.75)&(z>.022)&(z<.42+.16*R.random(len(X)))&(sl<1.25)&(R.random(len(X))<np.clip((dn-.44)*5,0.07,1)); X,Y,z=X[ok],Y[ok],z[ok]
    from scipy.spatial import cKDTree
    d,_=cKDTree(H[:,:2]).query(np.stack([X,Y],1)); ok=d>.062; X,Y,z=X[ok],Y[ok],z[ok]; n=len(X); cy=R.random(n)<.22; r=np.where(cy,R.uniform(.016,.024,n),R.uniform(.030,.058,n)); h=np.where(cy,R.uniform(.10,.16,n),r*R.uniform(1.25,1.75,n))
    T=np.stack([X,Y,r,h,cy,R.random(n),z],1).astype('f4'); np.savez('things.npz',T=T,H=H); return T,H
@njit(cache=True)
def splat_trees(V,I,T,x0,y0,pu,G):
    N=V.shape[0]
    for k in range(len(T)):
        x,y,r,h,cy,rn,_=T[k]; px=(x-x0)*pu; py=(y0-y)*pu; R=r*pu*1.12
        if px+R<0 or py+R<0 or px-R>=N or py-R>=N: continue
        ix,iy=int(px),int(py); g0=G[min(max(iy,0),N-1),min(max(ix,0),N-1)]
        for j in range(max(0,int(py-R)),min(N,int(py+R)+2)):
            for i in range(max(0,int(px-R)),min(N,int(px+R)+2)):
                dx=(i-px)/pu; dy=(j-py)/pu; a=math.atan2(dy,dx); q=math.sqrt(dx*dx+dy*dy)/r; q=q*(1+.10*math.sin(a*5+rn*40)+.06*math.sin(a*9+rn*90))
                if q<1:
                    b=.5+.5*math.sin(dx/r*9+rn*50)*math.sin(dy/r*9+rn*70); t=(1-q**1.6 if cy>.5 else math.sqrt(1-q*q)) ; z=h*(.12+.88*t)*(1-.10*b)+(g0-G[j,i])*.6
                    if z>V[j,i]: V[j,i]=z; I[j,i]=1+int(rn*250)
@njit(cache=True)
def splat_houses(B,M,Hs,x0,y0,pu,G):
    N=B.shape[0]
    for k in range(len(Hs)):
        x,y,a,w,l,h,c,_=Hs[k]; px=(x-x0)*pu; py=(y0-y)*pu; R=(w+l)*pu
        if px+R<0 or py+R<0 or px-R>=N or py-R>=N: continue
        ca,sa=math.cos(a),math.sin(a); sm=0.; cn=1e-6
        for j in range(max(0,int(py-R)),min(N,int(py+R)+2)):
            for i in range(max(0,int(px-R)),min(N,int(px+R)+2)):
                dx=(i-px)/pu; dy=-(j-py)/pu; u=dx*ca+dy*sa; v=-dx*sa+dy*ca
                if abs(u)<w and abs(v)<l: sm+=G[j,i]; cn+=1
        g0=sm/cn
        for j in range(max(0,int(py-R)),min(N,int(py+R)+2)):
            for i in range(max(0,int(px-R)),min(N,int(px+R)+2)):
                dx=(i-px)/pu; dy=-(j-py)/pu; u=dx*ca+dy*sa; v=-dx*sa+dy*ca; e=.005
                if abs(u)<w+e and abs(v)<l+e:
                    z=g0+h+(w+e-abs(u))*.62; wall=abs(u)>w-.001 or abs(v)>l-.001
                    if z>B[j,i]: B[j,i]=z; M[j,i]=(10+int(c)) if not wall else 14
def patch(name,cx=0,cy=0,half=10.2,N=4096):
    f=f'patch_{name}.npz'
    if os.path.exists(f): return dict(np.load(f))
    pu=N/(2*half); x0,y0=cx-half,cy+half; xs=(x0+np.arange(N)/pu).astype('f4'); ys=(y0-np.arange(N)/pu).astype('f4'); X,Y=np.meshgrid(xs,ys); G=base3(X,Y); T,H=things()
    rk=vnoise(X,Y,14,11,5)-.5; hi=np.clip((G-.20)/.4,0,1); G=G+np.where(G>.02,rk*(.012+.075*hi),rk*.02).astype('f4')
    gy,gx=np.gradient(cv2.GaussianBlur(G,(0,0),max(.8,.006*pu)),1/pu); sl=np.hypot(gx,gy)
    # fields: cells with their own colour and rows
    R=np.random.default_rng(9); cs=.20; wx=X+.05*(vnoise(X,Y,3,21,2)-.5); wy=Y+.05*(vnoise(X,Y,3,22,2)-.5); ci=np.floor(wx/cs).astype('i4'); cj=np.floor(wy/cs*1.4).astype('i4'); hsh=((ci*73856093)^(cj*19349663))&1023; tb=R.random((1024,3)).astype('f4'); r1=tb[hsh]; ex=np.minimum((wx/cs)%1,1-(wx/cs)%1); ey=np.minimum((wy/cs*1.4)%1,1-(wy/cs*1.4)%1); edge=np.minimum(ex,ey)<.045
    flat=np.clip(1-sl/.42,0,1)*np.clip((.30-G)/.10,0,1)*np.clip((G-.016)/.012,0,1)*(vnoise(X,Y,.7,31,2)>.43); an=r1[...,1]*3.14; rows=.5+.5*np.sin((X*np.cos(an)+Y*np.sin(an))*220)
    grass=np.stack([.235+.10*r1[...,0]*0+.10*vnoise(X,Y,2,41),.40+.14*vnoise(X,Y,3,42),.115+.05*vnoise(X,Y,5,43)],-1); F=np.array([[.36,.52,.14],[.26,.46,.13],[.66,.58,.22],[.44,.55,.18],[.33,.44,.12]],'f4')[(r1[...,2]*4.99).astype(int)]*(.86+.20*rows[...,None]); F=np.where(edge[...,None],np.array([.20,.32,.10]),F)
    c=grass*(1-flat[...,None])+F*flat[...,None]; gr=np.ones(G.shape,'f4')
    rock=np.array([.50,.455,.40])*(.72+.56*vnoise(X,Y,9,51)[...,None]); kr=np.clip((sl-.95)/.6,0,1)+np.clip((G-.44-.22*(vnoise(X,Y,4,61)-.5))/.22,0,1); kr=np.clip(kr,0,1)[...,None]; c=c*(1-kr)+rock*kr; gr*=1-kr[...,0]
    ks=np.clip((.026-G)/.008,0,1)[...,None]*(G>-.03)[...,None]; c=c*(1-ks)+np.array([.80,.70,.50])*(.9+.2*vnoise(X,Y,20,71)[...,None])*ks; gr*=1-ks[...,0]; sea=np.clip(-G/.05,0,1)[...,None]; c=c*(1-sea)+np.array([.46,.47,.36])*(.7+.6*vnoise(X,Y,6,81)[...,None])*sea; gr*=1-sea[...,0]
    B=np.full(G.shape,-9,'f4'); M=np.zeros(G.shape,'u1'); splat_houses(B,M,H,x0,y0,pu,G); hs=B>G; G=np.where(hs,B,G)
    RF=np.array([[.74,.30,.16],[.80,.38,.20],[.66,.25,.14],[.78,.34,.22],[.93,.90,.83]],'f4'); c=np.where(hs[...,None],RF[np.clip(M.astype(int)-10,0,4)]*(.92+.16*vnoise(X,Y,40,91,2)[...,None]),c); gr=np.where(hs,0,gr)
    V=np.zeros(G.shape,'f4'); I=np.zeros(G.shape,'u1'); splat_trees(V,I,T,x0,y0,pu,G); V[hs]=0; tr=V>.002; q=(I/255.)[...,None]; tc=(np.array([.13,.30,.07])*(1-q)+np.array([.26,.42,.10])*q)*(.72+.55*vnoise(X,Y,60,95,2)[...,None]); c=np.where(tr[...,None],tc,c); gr=np.where(tr,1,gr)
    o=dict(G=G.astype('f4'),V=V.astype('f4'),C=np.clip(c*255,0,255).astype('u1'),K=np.clip(gr*255,0,255).astype('u1'),geo=np.array([x0,y0,pu,N],'f8')); _t=f'tmp{os.getpid()}_'+f; np.savez(_t,**o); os.replace(_t,f); return o
if __name__=='__main__':
    import sys,time; t=time.time(); p=patch('all'); print(p['G'].shape,p['G'].min(),p['G'].max(),round(time.time()-t,1)); T,H=things(); print('trees',len(T),'houses',len(H)); cv2.imwrite('p_all.jpg',cv2.resize(p['C'][:,:,::-1],(1400,1400),interpolation=cv2.INTER_AREA))
