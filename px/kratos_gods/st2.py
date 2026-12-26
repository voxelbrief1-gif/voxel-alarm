# statues for the nine plinths: cut to busts where needed, own gold details, broken into pieces for the ones that die. Local space: base z=0, looks to +y.
import bpy,bmesh
import numpy as np,math,os,sys
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
import mk; from mk import wipe,lathe,arr,obj,box
import bpy,bmesh
from me import Part,Sc,bake_ao,cat
GOL=(.86,.58,.20)
def weldN(v,t):
    P=v[t]; fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n=np.zeros_like(v); [np.add.at(n,t[:,k],fn) for k in range(3)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def loops(E):
    "directed-less segments (m,2,3) -> closed loops of points"
    key=lambda p:tuple(np.round(p,5)); adj={}; pt={}
    for a,b in E:
        ka,kb=key(a),key(b)
        if ka==kb: continue
        pt[ka]=a; pt[kb]=b; adj.setdefault(ka,[]).append(kb); adj.setdefault(kb,[]).append(ka)
    out=[]; seen=set()
    for s in adj:
        if s in seen: continue
        L=[s]; seen.add(s); c=s
        while True:
            n=[q for q in adj[c] if q not in seen]
            if not n: break
            c=n[0]; seen.add(c); L.append(c)
        if len(L)>5: out.append(np.array([pt[k] for k in L]))
    return out
def cap(E,n,inner):
    "flat lid over the cut"
    L=loops(E)
    if not L: return None
    n=np.asarray(n,float); u=np.cross(n,(0,0,1) if abs(n[2])<.9 else (1,0,0)); u/=np.linalg.norm(u); w=np.cross(n,u); Q=np.concatenate(L); f=[[Vector((float(p@u),float(p@w),0)) for p in l] for l in L]
    try: T=np.array(tessellate_polygon(f))
    except Exception: return None
    if len(T)==0: return None
    P=Q[T].astype('f4'); return P,np.broadcast_to(n.astype('f4'),P.shape).copy(),np.tile(np.array([inner],'f4'),(len(P),1))
def clip(P,N,C,n,d,inner=None):
    "keep n.p>=d; lid closes the cut"
    n=np.asarray(n,'f8'); s=(P@n-d).astype('f8'); pos=s>=0; k=pos.sum(1); A=k==3; oP,oN,oC=[P[A]],[N[A]],[C[A]]; E=[]
    for want in(1,2):
        ix=np.nonzero(k==want)[0]
        if not len(ix): continue
        r=pos[ix].argmax(1) if want==1 else (~pos[ix]).argmax(1); o=np.stack([r,(r+1)%3,(r+2)%3],1); a=np.arange(len(ix))[:,None]; p,q,z=P[ix][a,o],N[ix][a,o],s[ix][a,o]; f1=(z[:,0]/(z[:,0]-z[:,1]))[:,None]; f2=(z[:,0]/(z[:,0]-z[:,2]))[:,None]; e1=p[:,0]+(p[:,1]-p[:,0])*f1; e2=p[:,0]+(p[:,2]-p[:,0])*f2; m1=q[:,0]+(q[:,1]-q[:,0])*f1; m2=q[:,0]+(q[:,2]-q[:,0])*f2; E.append(np.stack([e1,e2],1))
        if want==1: oP.append(np.stack([p[:,0],e1,e2],1)); oN.append(np.stack([q[:,0],m1,m2],1)); oC.append(C[ix])
        else: oP+=[np.stack([e1,p[:,1],p[:,2]],1),np.stack([e1,p[:,2],e2],1)]; oN+=[np.stack([m1,q[:,1],q[:,2]],1),np.stack([m1,q[:,2],m2],1)]; oC+=[C[ix],C[ix]]
    if E:
        c=cap(np.concatenate(E),-n,C[0] if inner is None else inner)
        if c: oP.append(c[0]); oN.append(c[1]); oC.append(c[2])
    return np.concatenate(oP).astype('f4'),np.concatenate(oN).astype('f4'),np.concatenate(oC).astype('f4')
def close(P,N,C):
    "lids over the holes a scan leaves open"
    e=np.concatenate([P[:,[0,1]],P[:,[1,2]],P[:,[2,0]]]); K=np.round(e,5); a=K[:,0]; b=K[:,1]; sw=np.array([tuple(x)>tuple(y) for x,y in zip(a,b)]); q=np.where(sw[:,None],np.concatenate([b,a],1),np.concatenate([a,b],1)); _,ix,ct=np.unique(q,axis=0,return_index=True,return_counts=True); B=e[ix[ct==1]]
    for l in loops(B):
        if len(l)<3: continue
        c=l.mean(0); r=np.roll(l,-1,0); T=np.stack([l,r,np.broadcast_to(c,l.shape)],1).astype('f4'); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; P=np.concatenate([P,T]); N=np.concatenate([N,np.repeat(n[:,None],3,1).astype('f4')]); C=np.concatenate([C,np.tile(C[:1],(len(T),1))])
    return P,N,C
def get(name,front,rgb,rough=.36):
    q=np.load(f'st/{name}.npz'); v=q['v'].astype('f8'); t=q['t'].astype(int); a=math.radians(90-front); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); v=v@R.T; z=v[:,2]; s=1/np.ptp(z); v=(v-[0,0,z.min()])*s; v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2; n=weldN(v,t); return v[t].astype('f4'),n[t].astype('f4'),np.tile(np.array([[*rgb,rough,0,0]],'f4'),(len(t),1))
def mv(p,s=1,x=0,y=0,z=0): return (p[0]*s+np.array([x,y,z],'f4')).astype('f4'),p[1],p[2]
def bust(p,cz,zb,w,sl=1.1,yb=None,x0=None):
    "classic bust: flat foot at zb, slanted shoulders; cz neck height"
    P=p[0]; h=P[P[...,2]>cz]; cx=(h[:,0].min()+h[:,0].max())/2 if x0 is None else x0
    p=clip(*p,(0,0,1),zb)
    for sg in(-1,1): n=np.array([-sg,0,sl]); n/=np.linalg.norm(n); p=clip(*p,n,float(n@np.array([cx+sg*w,0,zb])))
    return mv(p,1,-cx,-(h[:,1].min()+h[:,1].max())/2,-zb)
def E(o,rgb,rough=.25,metal=1.,glow=0.,ang=35): P,N=arr(o,ang); return P,N,np.tile(np.array([[*rgb,rough,metal,glow]],'f4'),(len(P),1))
def join(L): return tuple(np.concatenate([l[k] for l in L]) for k in range(3))
def socle(h,r,rgb,rough=.36): wipe(); return E(lathe([(0,0),(r*1.25,0),(r*1.25,h*.16),(r*1.05,h*.24),(r*.72,h*.42),(r*.60,h*.60),(r*.74,h*.78),(r*1.0,h*.86),(r*1.0,h),(0,h)],64),rgb,rough,0.)
def cone(a,b,r1,r2,seg=12):
    a,b=Vector(a),Vector(b); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=(b-a).length); m=(b-a).to_track_quat('Z','Y').to_matrix(); bmesh.ops.rotate(bm,matrix=m,verts=bm.verts); bmesh.ops.translate(bm,vec=(a+b)/2,verts=bm.verts); return obj(bm)
def rods(L,rgb=GOL,**k):
    wipe(); return join([E(cone(*l),rgb,**k) for l in L])
def tines(x,y,z0,z1,n=3,w=.17,l=.42):
    L=[((x,y,z0),(x,y,z1),.028,.028),((x-w-.02,y,z1),(x+w+.02,y,z1),.03,.03)]
    for i in range(n): q=x-w+2*w*i/(n-1); L+=[((q,y,z1-.02),(q,y,z1+l*(1.12 if n==3 and i==1 else 1)),.026,.022),((q,y,z1+l*(1.12 if n==3 and i==1 else 1)),(q,y,z1+l*(1.12 if n==3 and i==1 else 1)+.14),.05,.0)]
    return L
def plate(pts,th=.03):
    "flat shape in the x-z plane"
    bm=bmesh.new(); f=[bm.verts.new((x,-th/2,z)) for x,z in pts]; b=[bm.verts.new((x,th/2,z)) for x,z in pts]; n=len(pts); bm.faces.new(f); bm.faces.new(b[::-1]); [bm.faces.new((f[i],b[i],b[(i+1)%n],f[(i+1)%n])) for i in range(n)]; bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return bm
def wings(x,z,s):
    wipe(); L=[]
    for sg in(-1,1):
        for i in range(5):
            a=math.radians(38+i*17); l=s*(1-.13*i); w=s*.15; c,q=math.cos(a),math.sin(a); f=[(0,0),(l*.45*c-w*q,l*.45*q+w*c),(l*c,l*q),(l*.6*c+w*.7*q,l*.6*q-w*.7*c)]; bm=plate([(px*sg,pz) for px,pz in f],.035-.004*i); bmesh.ops.rotate(bm,matrix=mk.Matrix.Rotation(-.55*sg,3,'Z'),verts=bm.verts); bmesh.ops.translate(bm,vec=(sg*x,-.05-.02*i,z),verts=bm.verts); L.append(E(obj(bm),GOL))
    return join(L)
def rays(z,r0,r1,n=16,y=-.06):
    L=[]
    for i in range(n): a=2*math.pi*(i+.5)/n; r=r1 if i%2 else r0+(r1-r0)*.62; L.append(((r0*math.cos(a),y,z+r0*math.sin(a)),(r*math.cos(a),y,z+r*math.sin(a)),.034,.004))
    wipe(); a=join([E(cone(*l),GOL,glow=.25) for l in L]); wipe(); bm=bmesh.new(); m=48; k=8; R=[[bm.verts.new(((r0+.03*math.cos(2*math.pi*j/k))*math.cos(2*math.pi*i/m),y+.03*math.sin(2*math.pi*j/k),z+(r0+.03*math.cos(2*math.pi*j/k))*math.sin(2*math.pi*i/m))) for j in range(k)] for i in range(m)]; [bm.faces.new((R[i][j],R[(i+1)%m][j],R[(i+1)%m][(j+1)%k],R[i][(j+1)%k])) for i in range(m) for j in range(k)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return join([a,E(obj(bm),GOL,glow=.25)])
def crown(r,h,n=14):
    wipe(); m=n*8; bm=bmesh.new(); R=[]
    for i in range(m):
        a=2*math.pi*i/m; f=.5+.5*math.cos(a*n); fr=.62+.38*max(0,math.sin(a)); top_=h*(.42+.58*f**1.6)*(.55+.75*fr); R.append([bm.verts.new(((r+k)*math.cos(a)*(1+.18*z/h),(r+k)*math.sin(a)*(1+.18*z/h),z)) for k,z in((0,-.10),(0,top_),(-.035,top_),(-.035,-.10))])
    [bm.faces.new((R[i][j],R[(i+1)%m][j],R[(i+1)%m][(j+1)%4],R[i][(j+1)%4])) for i in range(m) for j in range(4)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); L=[E(obj(bm),GOL)]; wipe(); L.append(E(lathe([(r-.03,-.12),(r+.035,-.12),(r+.045,-.08),(r+.035,-.04),(r-.03,-.04)],64),GOL)); wipe(); L.append(E(lathe([(0,.05),(r-.03,.02)],32),(.45,.40,.33),.8,1.)); return join(L)
def bolt(x,y,z,s):
    wipe(); f=[(.10,1.0),(-.26,.05),(-.04,.08),(-.20,-.95),(.24,.18),(.03,.16),(.30,1.0)]; bm=plate([(px*s,pz*s) for px,pz in f],.06); bmesh.ops.rotate(bm,matrix=mk.Matrix.Rotation(.45,3,'Y'),verts=bm.verts); bmesh.ops.translate(bm,vec=(x,y,z),verts=bm.verts); return [E(obj(bm),(1.,.80,.36),.2,1.,.9)]
def top(m): V=m[0].reshape(-1,3); return V[V[:,2].argmax()]
def head(m,h):
    V=m[0].reshape(-1,3); q=V[V[:,2]>V[:,2].max()-h]; return (q.min(0)+q.max(0))/2,np.ptp(q,0)
def make(g):
    if g=='ARES': m=get('ares',270,(.66,.52,.47)); return [mv(m,2.45)]
    if g=='ATHENA': return [mv(get('athena',270,(.80,.77,.71)),3.35)]
    if g=='POSEIDON':
        m=get('beard',270,(.58,.66,.67)); m=close(*clip(*m,(0,0,1),.10)); m=mv(m,1.75,0,0,.42-.17); return [m,socle(.44,.42,(.58,.66,.67)),rods(tines(.98,-.10,0,2.05))]
    if g=='HADES': m=mv(get('zeus',0,(.17,.17,.20),.30),3.35); return [m]
    if g=='ZEUS': m=mv(get('seated',90,(.86,.82,.74)),3.3); t=top(m); return [m]+bolt(t[0],t[1]+.02,t[2]+.02,.62)
    if g=='HERA':
        m=get('hs0',270,(.74,.76,.69)); m=mv(bust(m,.90,.82,.078),8.6,0,0,.42); m=close(*m); c,e=head(m,.42); t=m[0][...,2].max(); r=max(e[0],e[1])*.5; return [m,socle(.44,.40,(.74,.76,.69)),mv(crown(r*.98,.30),1,c[0],c[1],t-.17)]
    if g=='HERMES': m=get('hermes',270,(.80,.72,.56)); m=mv(bust(m,.88,.79,.075),7.6,0,0,.42); c,e=head(m,.7); return [m,socle(.44,.40,(.80,.72,.56)),mv(wings(e[0]*.46,0,.62),1,c[0],c[1],c[2]-.02)]
    if g=='HELIOS': m=mv(get('apollo',270,(.86,.76,.56)),3.2); c,e=head(m,.36); q=rays(c[2],.36,.86); return [m,mv(q,1,c[0],c[1]-.02,0)]
    if g=='APHRODITE': m=get('aphro',270,(.82,.72,.69)); m=mv(bust(m,.90,.815,.075),8.0,0,0,.42); return [m,socle(.44,.40,(.82,.72,.69))]
def shatter(p,n,seed=1):
    "cut into n pieces with planes; inside of the stone is lighter and rough"
    R=np.random.default_rng(seed); L=[p]
    while len(L)<n:
        L.sort(key=lambda q:-np.prod(np.ptp(q[0].reshape(-1,3),0)+.05)); q=L.pop(0); V=q[0].reshape(-1,3); c=(V.min(0)+V.max(0))/2+R.normal(0,.08,3)*np.ptp(V,0); e=np.ptp(V,0); d=np.eye(3)[e.argmax()]+R.normal(0,.42,3); d/=np.linalg.norm(d); i=q[2][0].copy(); i[:3]=np.minimum(1,i[:3]*1.12+.02); i[3]=.75; a=clip(*q,d,float(d@c),i); b=clip(*q,-d,float(-d@c),i); L+=[x for x in(a,b) if len(x[0])>3]
    return L
DIE=dict(ARES=26,ATHENA=26,POSEIDON=30,HADES=26,HELIOS=26,HERMES=28,HERA=30,ZEUS=34)
if __name__=='__main__':
    for g in (sys.argv[1:] or ['ARES','ATHENA','POSEIDON','HADES','ZEUS','HERA','HERMES','HELIOS','APHRODITE']):
        L=make(g); body=join([l for l in L if l[2][0,4]<.5]); extra=[l for l in L if l[2][0,4]>.5]; pc=shatter(body,DIE.get(g,1),3)
        whole=join([body]+extra); occ=Sc(Part(*[a.astype('f4') for a in whole])); w=bake_ao(Part(*[a.astype('f4') for a in whole]),occ,40,1.2); np.savez(f'mesh/g_{g}.npz',P=w.P,N=w.N,C=w.C,A=w.A.astype('f4'))
        P,N,C,I=[],[],[],[]
        for i,q in enumerate(pc+extra): P.append(q[0]); N.append(q[1]); C.append(q[2]); I.append(np.full(len(q[0]),i))
        p=Part(np.concatenate(P).astype('f4'),np.concatenate(N).astype('f4'),np.concatenate(C).astype('f4')); p=bake_ao(p,occ,24,1.2); inn=p.C[:,3]>.7; p.A[inn]=.8; np.savez(f'mesh/k_{g}.npz',P=p.P,N=p.N,C=p.C,A=p.A.astype('f4'),I=np.concatenate(I),n=len(pc),m=len(pc)+len(extra)); print(g,len(w.P),len(p.P),np.ptp(w.P.reshape(-1,3),0).round(2),flush=True)
