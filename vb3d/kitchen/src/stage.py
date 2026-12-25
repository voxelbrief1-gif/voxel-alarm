"""Kitchen island set + small helpers, shared by all shots. Swap the hero and the gag, keep this file."""
from gag import *; from cars import *
def stage(night_=False,wood='black_walnut_veneer_01',tint=(.62,.40,.27)):
    box((4,7,.04),(0,0,-.02),texmat(wood,1.6,.75,tint),.004)
    # warm evening key, pink + teal sides, soft top so nothing goes dark
    world('kiara_interior_2k.hdr',.20,1.2,(1,.84,.80)); C.scene.view_settings.look='AgX - Punchy'; C.scene.view_settings.exposure=.28
def lights(c=(0,0,0),k=1):
    x,y,_=c; o=[area((x-.42,y-.50,.62),(x,y,.02),.34,8.5*k,(1,.78,.55)),area((x+.55,y+.10,.40),(x,y,.03),.28,7*k,(1,.22,.58)),area((x-.60,y+.30,.36),(x,y,.03),.28,6.5*k,(.16,.62,1)),area((x+.10,y+.65,.55),(x,y,.04),.40,6*k,(1,.70,.50))]; return o
def turned(fn,rz,at=(0,0,0)):
    b=set(D.objects); fn(); e=D.objects.new('turn',None); C.collection.objects.link(e)
    for o in [x for x in D.objects if x not in b and x is not e and x.parent is None]: o.parent=e
    e.rotation_euler[2]=rz; e.location=at
def backdrop(y=1.0,z0=0,pink=True):
    """tiled wall, shelf things and warm bulbs; always out of focus"""
    box((4,.04,3.2),(0,y+.55,1.55),texmat('interior_tiles',2.2,.6,(1,.80,.82)),.002)
    model('vintage_microwave',(-.34,y+.22,0),.12,.8); model('vintage_electric_kettle',(.10,y+.12,0),.7,.9); model('brass_pot_01',(.36,y+.18,0),.4,1.0); model('jug_01',(.62,y+.25,0),.6,1.0); model('potted_plant_04',(-.72,y+.25,0),.2,1.1)
    bulbs(n=11,y=y+.30,z=.62,seed=5,pw=10,xr=1.0)
    m=mat('neon',(1,.12,.45),.4,0,0,9,(1,.10,.42)); box((1.7,.012,.014),(0,y+.50,.50),m,.004); m=mat('neon2',(.1,.7,1),.4,0,0,7,(.08,.6,1)); box((1.7,.012,.014),(0,y+.50,.555),m,.004)
def fly(o,f0,p,v,w=(0,0,0),f1=None,r=.004,g=3.2,hide0=True,fa=-1,fb=100,flat=False,sc=1):
    """ballistic: hidden before f0 (if hide0), bounces once, then lies still. v in m/s"""
    p=Vector(p); v=Vector(v); disc=v.z**2+2*g*max(0,p.z-r); T=(v.z+math.sqrt(disc))/g
    for f in range(fa,fb+1):
        t=(f-f0)/30
        if t<0: key(o,f,p,(0,0,0),(sc,)*3); hide(o,f,hide0); continue
        hide(o,f,False)
        if t<T: q=p+v*t+Vector((0,0,-.5*g*t*t)); s_=(sc,)*3
        else:
            u=min(t-T,.35); vz=.0 if flat else .28*abs(v.z-g*T); T2=2*vz/g; q=p+v*T; q=Vector((q.x+v.x*.45*u*(1-u),q.y+v.y*.45*u*(1-u),r+(vz*u-.5*g*u*u if 0<u<T2 else 0))); s_=(sc*1.5,sc*1.5,sc*.35) if flat else (sc,)*3
            if flat: q.z=r*.3
        tt_=min(t,T+.25); key(o,f,q,tuple(a*tt_ for a in w),s_)
def blob(r,m,sub=2): bpy.ops.mesh.primitive_ico_sphere_add(radius=r,subdivisions=sub); o=C.object; [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.materials.append(m); return o
def burst(n,f0,pos,m,sp=(.5,1.2),up=(.6,1.5),r=(.0015,.005),seed=0,dirs=(0,6.283),spread=0,flat=True,jit=(.02,.02),fa=-1,fb=100):
    q=random.Random(seed)
    for i in range(n):
        a=q.uniform(*dirs); s_=q.uniform(*sp); R0=q.uniform(*r); fly(blob(R0,m),f0+q.uniform(0,spread),(pos[0]+q.uniform(-1,1)*jit[0],pos[1]+q.uniform(-1,1)*jit[1],pos[2]),(math.cos(a)*s_,math.sin(a)*s_,q.uniform(*up)),r=R0,flat=flat,fa=fa,fb=fb)
def cube(loc,rot=0,s=.0135): 
    o=box((s,s,s),(0,0,0),mat('sugar',(.93,.92,.90),.8,0,0,0,None,.2),.0012); o.location=(loc[0],loc[1],s/2); o.rotation_euler[2]=rot; return o
def drive(car,f0,f1,pos,drift=0,off=0,roll=.10,q=0,z=None,steer=1.4,extra=None):
    """pos(f) -> (x,y); yaw follows the path, drift = extra yaw per curve"""
    d=0; prev=None
    for f in range(f0,f1+1):
        a,b,c=[Vector(pos(f+k)) for k in(-1,0,1)]; v=c-a; h=math.atan2(v.x,-v.y) if v.length>1e-6 else (prev or 0); v2=Vector(pos(f+2))-Vector(pos(f)); h2=math.atan2(v2.x,-v2.y) if v2.length>1e-6 else h; cur=(h2-h)
        d+=v.length/2; prev=h; yaw=h+drift*cur*6; ex=extra(f) if extra else {}
        car.place(f,(b.x,b.y,0),yaw+ex.get('yaw',0),roll=max(-.16,min(.16,roll*cur*14))+ex.get('roll',0),pitch=ex.get('pitch',0),q=q+ex.get('q',0)+.018*S(f*2.3+off),dist=d+ex.get('spin',0),steer=max(-.6,min(.6,steer*cur*4-drift*cur*4)),lift=ex.get('lift',0))
def shoot(fn,f0,f1,lens=40,fst=7):
    """fn(f) -> (camera point, target, focus point)"""
    c=camera((0,0,.1),(0,1,0),lens,fst,.4)
    for f in range(f0-1,f1+2):
        L,T,F=[Vector(q) for q in fn(f)]; key(c,f,L,(T-L).to_track_quat('-Z','Y').to_euler()); c.data.dof.focus_distance=(F-L).length; c.data.dof.keyframe_insert('focus_distance',frame=f)
    return c
