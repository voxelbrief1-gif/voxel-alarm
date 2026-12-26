# everything the shots are made of: the table with the gods that still stand, breaking statues, shadow, chains, souls, flies, lamp, shards
from wd import *
import wd
G9=['ARES','ATHENA','POSEIDON','HADES','ZEUS','HERA','HERMES','HELIOS','APHRODITE']; ANG=dict(ARES=196,ATHENA=170,POSEIDON=143,HADES=116.5,ZEUS=90,HERA=63.5,HERMES=37,HELIOS=10,APHRODITE=-16)
def P0(g,r=11.95,z=1.25): a=math.radians(ANG[g]); return np.array([r*math.cos(a),r*math.sin(a),z])
def MG(g): p=P0(g); return TR(*p,1,math.radians(ANG[g])+math.pi/2)
OX,OY=bake.ll(*bake.OL); ll=bake.ll
@functools.lru_cache(None)
def M(n): return load(n)
@functools.lru_cache(2)
def land(n='all'):
    c=dict(all=(0,0,10.2,4096,2),athens=(*ll(23.62,37.86),1.7,4096,1),olymp=(OX,OY,1.7,4096,1),thes=(*ll(22.35,39.45),1.7,4096,1),isles=(*ll(25.25,37.25),1.9,4096,1),pelo=(*ll(22.2,37.35),1.7,4096,1),north=(*ll(21.6,40.75),1.5,4096,1),crete=(*ll(24.9,35.25),1.5,4096,1))[n]; return Land(n,*c)
def gz(L,x,y,veg=False): X=(x-L.geo[0])*L.geo[2]; Y=(L.geo[1]-y)*L.geo[2]; return float(bil(L.G,X,Y))+(float(bil(L.V,X,Y)) if veg else 0)
@functools.lru_cache(1)
def world(dead=(),l2=None,noland=False,extra=()):
    "dead = gods whose plinth holds only the pieces"
    fx=[M('basin'),M('hall')]+[M('pl_'+g) for g in G9]
    for g in G9:
        if '_'+g in dead: continue
        if g not in dead: fx.append(M('g_'+g).at(MG(g)))
        else: fx.append(rubble(g,99))
    fx.append(M('palace').at(TR(OX,OY,gz(land(),OX,OY)-.02,.17))); fx+=[M(n).at(TR(*a)) for n,a in extra]
    w=W(None if noland else land(),fx)
    if not noland: w.L.occlude(w.F,'_'.join(sorted(g[:4] for g in dead)) or 'full')
    if l2: w.L2=land(l2)
    return w
def off(g): return '_'+g
# --- breaking: every piece falls by itself, bounces on plinth, rim or floor
@functools.lru_cache(3)
def sim(g,kick=1.0,seed=0):
    q=np.load(f'mesh/k_{g}.npz'); P=q['P'].reshape(-1,3); I=np.repeat(q['I'],3); m=int(q['m']); c=np.array([(P[I==i].min(0)+P[I==i].max(0))/2 for i in range(m)]); h=np.array([np.ptp(P[I==i],0).min()/2 for i in range(m)]); r=np.random.default_rng(seed); top=P[:,2].max(); v=np.concatenate([c[:,:2]*1.0+r.normal(0,.45,(m,2)),(.5+r.random((m,1))*1.3)*(c[:,2:]/top)],1)*kick; v[:,1]+=.35*kick; w=r.normal(0,2.6,(m,3)); d0=.02+.22*(1-c[:,2]/top)+.05*r.random(m); p=np.zeros((m,3)); a=np.zeros((m,3)); A=math.radians(ANG[g]); dt=1/240; out=[]
    for k in range(int(6/dt)):
        t=k*dt; on=t>=d0; v[on,2]-=6.2*dt; p[on]+=v[on]*dt; a[on]+=w[on]*dt; x=c+p; yy=11.95-x[:,1]; X=x[:,0]; R=np.hypot(yy,X); fl=np.where((np.abs(X)<1.45)&(np.abs(x[:,1])<1.0),0.,np.where(R<10.,-1.38,np.where(R<13.3,-1.03,-8.2))); lo=x[:,2]-np.maximum(h*.8,.05); hit=lo<fl
        side=hit&(lo<fl-.25); p[side,:2]-=v[side,:2]*dt*1.5; v[side,:2]*=-.2; ok=hit&~side; p[ok,2]+=(fl-lo)[ok]; v[ok,2]=np.where(v[ok,2]<-.7,-v[ok,2]*.26,0); v[ok,:2]*=.93; w[ok]*=.90
        if k%4==0: out.append(np.concatenate([p,a],1))
    return dict(tr=np.array(out,'f4'),c=c.astype('f4'),I=q['I'],P=q['P'],N=q['N'],C=q['C'],A=np.maximum(q['A'],.35),m=m,h=h)
def rubble(g,t,kick=1.0,seed=0,at=None):
    s=sim(g,kick,seed); f=min(len(s['tr'])-1,max(0,t*60)); i=int(f); j=min(i+1,len(s['tr'])-1); q=s['tr'][i]*(1-(f-i))+s['tr'][j]*(f-i); R=[]
    for a in q[:,3:]: n=np.linalg.norm(a)+1e-9; K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])/n; R.append(np.eye(3)+math.sin(n)*K+(1-math.cos(n))*K@K)
    R=np.array(R,'f4'); I=s['I']; c=s['c'][I][:,None]; P=np.einsum('nij,nkj->nki',R[I],s['P']-c)+c+q[I,:3][:,None].astype('f4'); N=np.einsum('nij,nkj->nki',R[I],s['N']); return Part(P.astype('f4'),N.astype('f4'),s['C'],s['A']).at(MG(g) if at is None else at)
def crack(g,k,at=None):
    "still standing, pieces a hair apart"
    s=sim(g); d=s['c']-s['c'].mean(0); return Part(s['P']+(d*.035*k)[s['I']][:,None].astype('f4'),s['N'],s['C'],s['A']).at(MG(g) if at is None else at)
def breaking(g,q,t0=.5,at=None,**k): return M('g_'+g).at(MG(g) if at is None else at) if q<t0*.35 else crack(g,min(1,(q-t0*.35)/(t0*.65)),at) if q<t0 else rubble(g,q-t0,at=at,**k)
def dust(g,q,n=260,col=(.42,.39,.35),al=.05,seed=2):
    if q<=0 or q>4: return lambda *a:None
    r=np.random.default_rng(seed); M_=MG(g); a=r.random(n)*6.283; h=r.random(n)*2.6; v=.5+1.6*r.random(n); s=1-math.exp(-q*2.2); p=np.stack([np.cos(a)*(.3+v*s*.9),np.sin(a)*(.3+v*s*.9),h*(1-.45*s)+.25*q],1)@M_[:3,:3].T+M_[:3,3]; return pts(p,(.10+.34*s)*(.6+.8*r.random(n)),np.c_[np.tile(col,(n,1)),np.full(n,al*min(1,q*8)*max(0,1-q/3.2))],False)
def spark(p,q,n=160,col=(1.,.7,.3),sp=3.,seed=4,g=5.,r0=.02):
    if q<=0 or q>2.2: return lambda *a:None
    r=np.random.default_rng(seed); d=r.normal(size=(n,3)); d[:,2]=np.abs(d[:,2])+.3; d/=np.linalg.norm(d,axis=1,keepdims=True); v=d*sp*(.3+r.random((n,1))); x=np.asarray(p)+v*q-np.array([0,0,g/2*q*q]); return pts(x,r0*(.5+r.random(n)),np.c_[np.tile(np.array(col)*3,(n,1)),np.full(n,max(0,1-q/1.6))],True)
# --- his shadow: a man far bigger than the table, seen only on what it falls on
@functools.lru_cache(2)
def man_mask(ch=True):
    H,W_=900,900; m=np.zeros((H,W_),'u1'); c=450; f=lambda p:cv2.fillPoly(m,[np.array(p,'i4')],255)
    cv2.ellipse(m,(c,118),(50,64),0,0,360,255,-1); f([(c-34,150),(c+34,150),(c+52,215),(c-52,215)]); f([(c-150,225),(c-60,195),(c+60,195),(c+150,225),(c+128,420),(c+92,560),(c-92,560),(c-128,420)])
    for s in(-1,1):
        x=lambda v:c+s*v
        cv2.circle(m,(x(150),252),52,255,-1); f([(x(105),225),(x(200),255),(x(232),430),(x(170),440),(x(120),330)]); f([(x(232),425),(x(170),435),(x(186),600),(x(238),596)]); cv2.ellipse(m,(x(212),622),(34,44),0,0,360,255,-1); f([(x(8),540),(x(98),540),(x(112),720),(x(100),899),(x(30),899),(x(26),720)])
        if ch:
            for k in range(16): y=640+k*17; cv2.ellipse(m,(int(x(214+18*math.sin(k*.5))),y),(8,14) if k%2 else (13,7),0,0,360,255,4)
    return cv2.GaussianBlur(m,(0,0),3).astype('f4')/255
def shadow(p0,d,size,k=.78,soft=3.,ch=True):
    "p0 = where he stands, d = way the light travels, size = his height"
    m=man_mask(ch); m=cv2.GaussianBlur(m,(0,0),soft) if soft>0 else m; d=np.array(d,'f8'); d/=np.linalg.norm(d); n=np.array([d[0],d[1],0]); n/=np.linalg.norm(n); rt=np.cross(n,(0,0,1))
    def f(O,T,q,st):
        R,o,F,w,h=q; D=rays(R,F,w,h); x=o+D*np.minimum(T,200)[...,None]; s=((x-p0)@n)/(d@n); p=x-s[...,None]*d-p0; u=(p@rt)/size*900+450; v=900-p[...,2]/size*900; a=cv2.remap(m,u.astype('f4'),v.astype('f4'),cv2.INTER_LINEAR,borderValue=0)*(s>0)*(T<1e8); O*=(1-k*a)[...,None]
    return f
# --- chains
def chain(a,b,sag=.5,s=.16,t=0,wave=0.):
    a,b=np.asarray(a,'f8'),np.asarray(b,'f8'); L=np.linalg.norm(b-a); n=max(2,int(L/(s*.72))); u=np.linspace(0,1,n+1); P=a+(b-a)*u[:,None]; P[:,2]-=sag*4*u*(1-u); P[:,2]+=wave*np.sin(u*9-t*14)*np.sin(np.pi*u); out=[]; K=M('link')
    for i in range(n):
        d=P[i+1]-P[i]; l=np.linalg.norm(d); d/=l; up=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]); y=np.cross(up,d); y/=np.linalg.norm(y); z=np.cross(d,y)
        if i%2: y,z=z,-y
        Mx=np.eye(4); Mx[:3,0]=d*s; Mx[:3,1]=y*s; Mx[:3,2]=z*s; Mx[:3,3]=(P[i]+P[i+1])/2; out.append(K.at(Mx))
    return cat(out)
def coil(c,r,z0,z1,n,s,ph=0):
    L=[]; k=int(2*math.pi*r*n/(s*.72)); a=np.linspace(0,2*math.pi*n,k+1)+ph; p=np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.linspace(z0,z1,k+1)],1); return cat([chain(p[i],p[i+1],0,s) for i in range(0,k)][:0] or [_lk(p[i],p[i+1],s,i) for i in range(k)])
def _lk(a,b,s,i):
    d=b-a; d=d/np.linalg.norm(d); y=np.cross((0,0,1),d); y/=np.linalg.norm(y)+1e-9; z=np.cross(d,y)
    if i%2: y,z=z,-y
    Mx=np.eye(4); Mx[:3,0]=d*s; Mx[:3,1]=y*s; Mx[:3,2]=z*s; Mx[:3,3]=(a+b)/2; return M('link').at(Mx)
# --- crowds of small lights and specks
def souls(t,n=120,c=(0,0),R=9.,z0=0.,zt=3.,seed=5,s=1.,k=1.,rise=1.,spin=.35,r_in=.0):
    r=np.random.default_rng(seed); a=r.random(n)*6.283; rr=R*np.sqrt(r_in+(1-r_in)*r.random(n)); ph=r.random(n); sp=.10+.10*r.random(n); m=30; X=[];S_=[];C=[]
    for j in range(m):
        u=((ph+(t-j*.028)*sp*rise)%1); al=np.clip(u*6,0,1)*np.clip((1-u)*3,0,1)*(((ph+t*sp*rise)%1)>=j*.028*sp*rise); an=a+spin*(t-j*.028)*(.5+ph)+.6*np.sin(u*9+ph*20); q=rr*(1-.25*u); X.append(np.stack([c[0]+q*np.cos(an),c[1]+q*np.sin(an),z0+u*zt+.05*np.sin(t*3+ph*30)],1)); f=1-j/m; S_.append(np.full(n,.055*s*(f**.8)+.006*s)); C.append(np.c_[np.tile([.25,1.1,.85],(n,1))*k*f,al*.36])
    return pts(np.concatenate(X),np.concatenate(S_),np.concatenate(C),True)
def swarm(t,n=3000,c=(0,0,1.),R=(1.,1.,.6),seed=7,s=.02,k=.95,sp=1.):
    r=np.random.default_rng(seed); w=r.normal(size=(n,3)); w=w/np.linalg.norm(w,axis=1,keepdims=True)*r.random((n,1))**.45; f=r.uniform(1.2,4.,(n,3))*sp; ph=r.random((n,3))*6.283; an=t*.9*sp+w[:,2]*2; X=np.stack([w[:,0]*np.cos(an)-w[:,1]*np.sin(an),w[:,0]*np.sin(an)+w[:,1]*np.cos(an),w[:,2]],1)+.16*np.sin(t*f*2+ph); return pts(np.asarray(c)+X*np.asarray(R),s*(.6+.8*r.random(n)),np.tile([.012,.013,.012,k],(n,1)),False,False)
def smoke(P,rad,col=(.015,.012,.02),al=.16): return pts(P,rad,np.tile([*col,al],(len(P),1)),False)
def glow(p,r,col,k=1.): return pts(np.atleast_2d(p),r,np.array([[*(np.array(col)*k),1.]]),True)
def rain2(t,c,R,zt,n=1500,k=1.,l=.10,seed=1,th=.0022):
    def f(O,T,q,st):
        Rm,o,F,w,h=q; r=np.random.default_rng(seed); a=r.random((n,3)); z=c[2]+zt-((a[:,2]*zt+t*zt*2.4)%zt); x=c[0]+(a[:,0]*2-1)*R+(z-c[2])*.12; y=c[1]+(a[:,1]*2-1)*R; A=np.stack([x,y,z],1); X,Y,Z=proj(Rm,o,F,w,h,A); X2,Y2,_=proj(Rm,o,F,w,h,A+np.array([.12*l,0,l])); L=np.zeros((h,w),'f4')
        for i in np.nonzero((Z>.12*zt)&(X>-50)&(X<w+50)&(Y>-90)&(Y<h+90))[0]:
            j,c_=int(np.clip(Y[i],0,h-1)),int(np.clip(X[i],0,w-1))
            if T[j,c_]>Z[i]: cv2.line(L,(int(X[i]*8),int(Y[i]*8)),(int(X2[i]*8),int(Y2[i]*8)),float(min(1,zt*.9/Z[i])),max(1,min(4,int(th*F/Z[i]))),cv2.LINE_AA,3)
        O+=cv2.GaussianBlur(L,(0,0),.8)[...,None]*np.array([.13,.17,.23],'f4')*k*(1+st['flash']*3)
    return f
@njit(parallel=True,**FM)
def _cone(O,D,T,o,p,d,ca,col,k,gain):
    h,w=T.shape
    for r in prange(h):
        for c in range(w):
            tm=min(T[r,c],40.); s=0.; dx,dy,dz=D[r,c,0],D[r,c,1],D[r,c,2]
            for i in range(28):
                t=(i+.5+((r*7+c*13)%16)/16.-.5)/28*tm; x=o[0]+dx*t-p[0]; y=o[1]+dy*t-p[1]; z=o[2]+dz*t-p[2]; l=math.sqrt(x*x+y*y+z*z)+1e-6; a=(x*d[0]+y*d[1]+z*d[2])/l
                if a>ca: q=(a-ca)/(1-ca); s+=min(1.,q*3)*(.4+q)/(1+l*.35)*tm/28
            if T[r,c]<1e8:
                x=o[0]+dx*T[r,c]-p[0]; y=o[1]+dy*T[r,c]-p[1]; z=o[2]+dz*T[r,c]-p[2]; l=math.sqrt(x*x+y*y+z*z)+1e-6; a=(x*d[0]+y*d[1]+z*d[2])/l
                if a>ca: q=min(1.,(a-ca)/(1-ca)*2.5); g=gain*q*q*(3-2*q); O[r,c,0]=O[r,c,0]*(1+g*1.25)+.004*g; O[r,c,1]=O[r,c,1]*(1+g)+.003*g; O[r,c,2]=O[r,c,2]*(1+g*.62)
            O[r,c,0]+=col[0]*s*k; O[r,c,1]+=col[1]*s*k; O[r,c,2]+=col[2]*s*k
def beam(p,to,deg=11,col=(1.,.78,.42),k=.05,gain=9.):
    p=np.array(p,'f8'); d=np.array(to,'f8')-p; d/=np.linalg.norm(d); ca=math.cos(math.radians(deg))
    def f(O,T,q,st): R,o,F,w,h=q; _cone(O,rays(R,F,w,h).astype('f4'),T,o,p,d,ca,np.array(col),k,gain)
    return f
def folk(L,xy,h=.13,t=0,look=None,wl=-9,jit=1.):
    "small people standing on the land"
    out=[]
    for i,(x,y) in enumerate(xy):
        z=max(gz(L,x,y),wl)-.004; a=(math.atan2(look[1]-y,look[0]-x) if look is not None else i*2.4)+.12*math.sin(t*1.3+i)*jit; out.append(M(f'man{i%4}').at(TR(x,y,z,h*(.9+.05*(i*7%5)),a,.03*math.sin(t*2+i*1.7)*jit)))
    return cat(out)
def boats(L,B,t,wl=0.,s=.16):
    out=[]
    for i,(x,y,a,v) in enumerate(B): d=v*t; out.append(M('boat').at(TR(x+d*math.cos(a),y+d*math.sin(a),wl+.010*math.sin(t*2+i)+.012,s,a,.10*math.sin(t*1.7+i*2),.06*math.sin(t*2.1+i))))
    return cat(out)
@functools.lru_cache(1)
def dome(n=210,seed=3,R=12.6,z=3.4,zh=5.2):
    "the sky as a bowl of glass pieces"
    from scipy.spatial import Voronoi
    r=np.random.default_rng(seed); p=r.uniform(-1.3,1.3,(n,2)); V=Voronoi(np.vstack([p,np.array([[9,9],[9,-9],[-9,9],[-9,-9]])])); out=[]; hz=lambda q:z+zh*np.sqrt(np.clip(1-(q**2).sum(-1)*.92,0,1))
    for i in range(n):
        g=V.regions[V.point_region[i]]
        if -1 in g or not g: continue
        q=V.vertices[g]
        if np.hypot(*q.mean(0))>1.0: continue
        q=np.clip(q,-1.05,1.05); c=q.mean(0); a=np.argsort(np.arctan2(*(q-c).T[::-1])); q=c+(q[a]-c)*.985; k=[]
        for j in range(len(q)): e=np.linspace(q[j],q[(j+1)%len(q)],5)[:-1]; k.append(e)
        q=np.concatenate(k); X=np.c_[q*R,hz(q)]; C_=np.array([*(c*R),hz(c)]); out.append((X,C_))
    return out
def shards(q,k=1.,col=(.20,.27,.38),edge=(.55,.85,1.3),t0=.0,seed=1,fall=True):
    "glass pieces of the sky falling; q seconds after the first crack"
    r=np.random.default_rng(seed); Ps,Ns,Cs=[],[],[]
    for i,(X,c) in enumerate(dome()):
        d=t0+.15*np.hypot(*c[:2])+r.random()*1.1; u=max(0,q-d) if fall else 0; ax=r.normal(size=3); ax/=np.linalg.norm(ax); an=u*(.6+r.random()*1.6); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(3)+math.sin(an)*K+(1-math.cos(an))*K@K; sh=np.array([0,0,-2.4*u*u+.3*u]); Y=(X-c)@R.T+c+sh
        n=len(Y); cc=Y.mean(0); th=(R@np.array([0,0,.05])); A=Y; B=(Y-cc)*.93+cc; T1=[];
        for a,b,cl in((B,None,col),):
            for j in range(n): T1.append((cc,B[j],B[(j+1)%n],cl,0.))
        for j in range(n): l=(j+1)%n; T1+=[(A[j],A[l],B[l],edge,1.),(A[j],B[l],B[j],edge,1.)]
        P=np.array([[a,b,c_] for a,b,c_,_,_ in T1]); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; Ps.append(P); Ns.append(np.repeat(N[:,None],3,1)); Cs.append(np.array([[*np.sqrt(np.array(cl)),.12,0,g*k] for *_,cl,g in T1]))
    return Part(np.concatenate(Ps).astype('f4'),np.concatenate(Ns).astype('f4'),np.concatenate(Cs).astype('f4'))
NIGHT=dict(sun=.16,sc=(1.4,1.9,2.9),sky=(.115,.165,.265),gnd=(.045,.052,.062),bg=(.012,.016,.026),mist=.010,mc=(.035,.050,.075),ex=1.40,cs=0.,wet=1.,hall=.75,sat=.98)
def cm(p0,t0,p1=None,t1=None,u=0,lens=35,ap=.05,roll=0,foc=None,ez=io):
    k=ez(u); p1=p0 if p1 is None else p1; t1=t0 if t1 is None else t1; p=[lp(a,b,k) for a,b in zip(p0,p1)]; t=[lp(a,b,k) for a,b in zip(t0,t1)]; return (p,t,lens,roll,foc,ap)
def orb(c,r,z,a0,a1,u,lens=35,ap=.05,z1=None,r1=None,ez=lambda x:x):
    k=ez(u); a=math.radians(lp(a0,a1,k)); R=lp(r,r if r1 is None else r1,k); return ((c[0]+R*math.cos(a),c[1]+R*math.sin(a),lp(z,z if z1 is None else z1,k)),c,lens,0,None,ap)
def inward(g,d,z,side=0.,tz=1.2,lens=50,ap=.022):
    "camera on the table side, looking at a god"
    a=math.radians(ANG[g]); c=P0(g,11.95,1.25+tz); rt=np.array([-math.sin(a),math.cos(a),0]); p=np.array([math.cos(a),math.sin(a),0])*(11.95-d)+rt*side; return ((p[0],p[1],z),tuple(c),lens,0,max(.6,np.linalg.norm(np.array([p[0],p[1],z])-c)-(.35 if tz>0 else .95)),ap)

def pick(g,f):
    "some pieces of a broken god, centred: f(centre, index, first extra index) -> keep"
    s=sim(g); n=int(np.load(f'mesh/k_{g}.npz')['n']); k=np.array([f(s['c'][i],i,n) for i in range(s['m'])])[s['I']]; P=s['P'][k]; c=(P.reshape(-1,3).min(0)+P.reshape(-1,3).max(0))/2; return Part(P-c,s['N'][k],s['C'][k],s['A'][k]),c
@functools.lru_cache(None)
def trident(): return pick('POSEIDON',lambda c,i,n:i>=n)[0]
@functools.lru_cache(None)
def sunhead():
    from st2 import clip
    q=M('g_HELIOS'); m=q.C[:,4]<.5; b=clip(q.P[m],q.N[m],q.C[m],(0,0,1),2.58); g=~m; P=np.concatenate([b[0],q.P[g]]); N=np.concatenate([b[1],q.N[g]]); C=np.concatenate([b[2],q.C[g]]); C[:len(b[0]),:3]=(.95,.82,.55); C[:len(b[0]),5]=.35; c=np.array([(P[:,:,0].min()+P[:,:,0].max())/2,b[0][:,:,1].mean(),b[0][:,:,2].mean()],'f4'); return Part((P-c).astype('f4'),N.astype('f4'),C.astype('f4'))
@functools.lru_cache(4)
def peaks(name,wl=.17,k=8,sep=.45):
    "highest dry places of a patch"
    L=land(name); m=512; a=cv2.resize(L.G,(m,m),interpolation=cv2.INTER_AREA); s=L.N/m/L.geo[2]; b=int(.35/s); a=a.copy(); a[:b]=a[-b:]=-9; a[:,:b]=a[:,-b:]=-9; out=[]; y,x=np.mgrid[0:m,0:m]
    for _ in range(k): j,i=np.unravel_index(a.argmax(),a.shape); out.append((L.geo[0]+(i+.5)*s,L.geo[1]-(j+.5)*s,float(a[j,i]))); a[(x-i)**2+(y-j)**2<(sep/s)**2]=-9
    return out
def crowd(L,c,n=9,r=.16,wl=.17,seed=1):
    "dry, not too steep places round c"
    R=np.random.default_rng(seed); o=[]; tr=0
    while len(o)<n and tr<900:
        tr+=1; q=r*(1+tr/300)*math.sqrt(R.random()); a=R.random()*6.283; x,y=c[0]+q*math.cos(a),c[1]+q*math.sin(a); z=gz(L,x,y)
        if z>wl+.02 and all(math.hypot(x-p[0],y-p[1])>.055 for p in o) and gz(L,x,y,True)-z<.01: o.append((x,y))
    return o
