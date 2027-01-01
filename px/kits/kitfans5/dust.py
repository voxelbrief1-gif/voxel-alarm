# PC dust Short: scenes on look3 + pc.py. python dust.py still SHOT t d out w h spp | sheet dir w h spp SHOT,t,d ... | farm w h spp
import sys,os,math,random,json; import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import drift_base as DB; from drift_base import *; import pc; from pc import *
S=DB.S; S.clear(); shot=DB.shot
RD=(1,.03,.01); CY=(.05,.75,1)
TR=-1.05                                   # tower turned so the glass side and the front fans face the camera
def lit(k=1): soft((-11,-9,17),(0,2,6),7,2300*k,(1,.90,.78)); soft((13,-7,9),(0,3,5),5,900*k,(.75,.87,1)); soft((16,14,13),(0,3,6),6,1400*k,(1,.93,.82),'win')   # warm window behind-right
def bedroom():
    "teen bedroom: painted wall with two blurred posters, a shelf, desk by a window"
    w=grain(new('wall',(.30,.34,.40),.85),.35,30,.02); box('wl',(80,.4,60),(0,14,20),w,0); box('wl2',(.4,80,60),(-20,0,20),w,0)
    for i,(x,c) in enumerate(((-9,(.85,.25,.12)),(8.5,(.10,.35,.80)))): box('po',(5.2,.05,7.2),(x,13.75,19),new('pos%d'%i,c,.7),.02); box('pi',(4.2,.04,3.0),(x,13.70,20),new('pi%d'%i,(.95,.8,.3) if i else (.9,.9,.85),.6),.01)
    box('sh',(9,1.6,.4),(-5,13,12.8),wood('shf'),.05); [box('bk',(.5,1.2,2.2+.4*(i%3)),(-8.8+.62*i,13,14.1+.2*(i%3)),new('bk%d'%i,((.6,.2,.15),(.15,.3,.5),(.2,.45,.25),(.8,.7,.3))[i%4],.6),.03) for i in range(9)]
    soft((14,13.6,14),(0,6,5),9,260,(1,.95,.85),'sky')
    desk(-.21,size=46,depth=24,y=2.0,th=.8)
def dirt(on=True):
    "thin patchy dust on every surface that faces up, thicker on fans"
    if not on: return
    for m in bpy.data.materials:
        if m.name.split('.')[0] in ('case','fw','dark','card','alu','fins','steel'): dustfilm(m,1.0 if m.name.startswith(('fw','dark','card')) else .7,6,(.40,.37,.33))
def bunnies(R,on=True,seed=4):
    "grey lint clumps: case floor, fan hubs, card shroud; parented to the tower"
    L=[]
    if not on: return L
    Rn=random.Random(seed); fm=new('lint',(.19,.18,.165),.97)
    spots=[((x,y,2.36),.16) for x,y in ((-1.2,1.5),(.8,2.6),(-.3,5.2),(1.2,6.8),(-1.5,7.9),(.4,8.3))]+[((.2,8.35,3.6+2.6*i+dz),.11) for i in range(2) for dz in (-.5,.4)]+[((-.9,1.2+2.12*i,4.0),.10) for i in range(3)]
    for k,(p,r) in enumerate(spots):
        o=fluff('fl%d'%k,r*2.6*Rn.uniform(.8,1.3),900,k+seed,fm); o.parent=R['root']; o.location=p; o.scale=(1,1,Rn.uniform(.45,.7)); L.append(o)
    return L
def pcset(dirty=True,front=True,glass=True):
    room('interior',.55,60); lit(); bedroom(); m=M(); R=tower(m); R['root'].location=(.55,0,0); R['root'].rotation_euler=(0,0,TR); dirt(dirty); R['lint']=bunnies(R,dirty)
    for o in list(bpy.data.objects):
        if (not front and o.name.startswith(('frt','il2'))) or (not glass and o.name.startswith('gl')): o.hide_render=True
    R['front']=[o for o in bpy.data.objects if o.name.startswith('SPIN') and o.parent==R['root'] and o.location.y>8]
    return R
def spin(R,a,b=None,fr=None):
    b=a if b is None else b
    for f in R['gfans']: f.rotation_euler=(0,0,a)
    for f in [R['cool'],R['ex']]+R['front']: f.rotation_euler=(0,b if fr is None else fr,0)
def W(R,x,y,z): bpy.context.view_layer.update(); return R['root'].matrix_world@Vector((x,y,z))
# ---- heat view: every surface turns into a heat picture around the card
def heatmat(hot):
    m=bpy.data.materials.new('HEAT'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); em=n.new('ShaderNodeEmission'); g=n.new('ShaderNodeNewGeometry'); d=n.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=hot
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.2; ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35
    r=n.new('ShaderNodeValue'); r.name='R'; r.outputs[0].default_value=4.0; dv=n.new('ShaderNodeMath'); dv.operation='DIVIDE'; cr=n.new('ShaderNodeValToRGB'); E_=cr.color_ramp.elements
    for i,(p,c) in enumerate(((0,(1,1,.92)),(.18,(1,.85,.12)),(.38,(1,.22,.02)),(.62,(.45,.02,.35)),(1,(.006,.01,.07)))):
        e=E_[i] if i<2 else E_.new(p); e.position=p; e.color=(*c,1)
    l.new(g.outputs['Position'],d.inputs[0]); l.new(g.outputs['Position'],nz.inputs['Vector']); l.new(nz.outputs[0],ad.inputs[0]); l.new(d.outputs['Value'],ad.inputs[2]); l.new(ad.outputs[0],dv.inputs[0]); l.new(r.outputs[0],dv.inputs[1]); l.new(dv.outputs[0],cr.inputs[0]); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; sh=n.new('ShaderNodeMix'); sh.data_type='RGBA'; sh.blend_type='MULTIPLY'; sh.inputs[0].default_value=.55; l.new(cr.outputs[0],sh.inputs[6]); l.new(lw.outputs['Facing'],sh.inputs[7]); iv=n.new('ShaderNodeInvert'); l.new(lw.outputs['Facing'],iv.inputs[1]); l.new(iv.outputs[0],sh.inputs[7]); l.new(sh.outputs[2],em.inputs[0]); em.inputs[1].default_value=1.4; l.new(em.outputs[0],o.inputs[0]); return m
def heat_on(R,hot):
    "swap: keep normal materials in R['norm']; returns the heat material (node 'R' = hot radius)"
    hm=heatmat(hot); R['norm']={}
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE','FONT') and o.data.materials and not o.name.startswith(('gl','AIR','LBL','pt')):
            R['norm'][o.name]=[s for s in o.data.materials]; [o.data.materials.__setitem__(i,hm) for i in range(len(o.data.materials))]
    return hm
def heat_off(R):
    for k,v in R.get('norm',{}).items():
        o=bpy.data.objects[k]; [o.data.materials.__setitem__(i,m) for i,m in enumerate(v)]
def airpaths(R,clean):
    "air streams in tower coordinates: in through the front fans; dusty = they hit the lint and turn back"
    P=[]
    for i in range(6):
        z=3.2+.55*i; x=-.6+.35*(i%3)
        if clean: P.append([(x,11.5,z),(x,8.6,z),(x*.7,6.0,z+.25),(0,3.2,z+.6),(.4,1.0,min(z+1.4,8.2)),(.58,-1.5,7.15)])
        else: P.append([(x,11.5,z),(x,9.3,z),(x+.15,8.75,z+.1),(x+.7,9.4,z+.5),(x+1.6,11.0,z+.9)])
    return P
def dashes(R,P,mat,k=7,r=.055):
    D=[]
    for j,pts in enumerate(P):
        for q in range(k): c=cyl('AIRd',r,.55,(0,0,0),mat,'Y',10,None,.02); c.parent=R['root']; D.append((c,pts,q/k,j))
    def upd(t,speed=.35):
        for c,pts,ph,j in D:
            u=(ph+t*speed+j*.13)%1; n=len(pts)-1; s=u*n; i=min(int(s),n-1); f=s-i; a=Vector(pts[i]); b=Vector(pts[i+1]); c.location=a.lerp(b,f); dv=(b-a).normalized(); c.rotation_euler=dv.to_track_quat('Y','Z').to_euler(); c.scale=(1,1,.4+.6*math.sin(math.pi*u))
    return upd
H0=((34,30,17),(0,4.5,5.0),40); HA=((9.0,11.0,7.0),(0,5.0,4.5),45)   # far in the room -> close on the dusty card and front fans
from mathutils import Matrix
LM=Matrix.Translation((.55,0,0))@Matrix.Rotation(TR,4,'Z')
L=lambda p:tuple(LM@Vector(p))
def hc(u,a,b,f=6,foc=None):
    "camera in TOWER coordinates (+x glass side, +y front, z up)"
    e=.6*ez(u)+.4*u; return cam(L(mix(a[0],b[0],e)),L(mix(a[1],b[1],e)),a[2]+(b[2]-a[2])*e,L(foc or mix(a[1],b[1],e)),f)
P0=((3.8,14.5,6.4),(.2,8.3,3.9),50); P1=((3.2,13.4,5.6),(.2,8.3,3.7),55); PW=((24,34,15),(0,6.0,4.6),34)
def fanspin(R,ang):
    for f in R['front']: f.rotation_euler=(0,ang,0)
@shot
def A():
    "frame 0 = loop point: air blasts the dusty front fan, it whips into a red blur, lint flies"
    R=pcset(True,front=False); c,bl,bd=fanrig(R); up=burst(R,(.2,8.2,3.6),40,7); lb=label('TOO FAST',.34,RD); lb.parent=R['root']; lb.location=(.2,8.7,5.2); lb.rotation_euler=(0,0,pi)
    def pose(t,d):
        k=ez(sg(t,.05,.85)); fanspin(R,1.2*t+k*k*t*38); setglow(bl,.55*k); bd.hide_render=k<.05; q=ez(sg(t,.7,.95)); lb.scale=(max(.001,q),)*3; lb.hide_render=q<=0
        up(t-.25); hc(min(1,t/d),P0,P1,4,(.2,8.3,3.6))
    return pose
@shot
def D():
    "the same fan, air on it, but it stays still while the lint bursts off in slow motion"
    R=pcset(True,front=False); c,bl,bd=fanrig(R); bd.hide_render=True; up=burst(R,(.2,8.2,3.6),80,3)
    def pose(t,d): fanspin(R,2.0); up(t*.55); hc(t/d,P1,((2.9,12.9,5.3),(.2,8.3,3.6),58),4,(.2,8.3,3.6))
    return pose
@shot
def G():
    "a friend's dusty PC: camera flies from the bedroom across the desk into the front fan = frame 0 of A"
    R=pcset(True,front=False); c,bl,bd=fanrig(R); bd.hide_render=True
    def pose(t,d): fanspin(R,1.2*(t-d)); hc(min(1,t/d),PW,P0,6,None if t/d<.7 else (.2,8.3,3.6))
    return pose
def heatshot(clean,cam0,cam1,flip=None):
    R=pcset(not clean); bpy.context.view_layer.update(); hot=W(R,-.4,3.4,4.5); hm=heat_on(R,tuple(hot)); am=glow('airm',CY,2.2); upd=dashes(R,airpaths(R,clean),am)
    def pose(t,d):
        u=t/d; k=ez(sg(t,0,.35)) if flip else 1; hm.node_tree.nodes['R'].outputs[0].default_value=(1.7 if clean else 3.0+1.4*u)*(1 if k>.5 else .25); upd(t,.45 if clean else .30); spin(R,t*(3 if clean else 1.2),t*(6 if clean else 1.5)); hc(u,cam0,cam1,6)
    return pose
@shot
def B():
    "heat view: air hits the lint and turns back, the card gets white-hot"
    return heatshot(False,((11,15,8.5),(0,7.2,4.8),36),((10,13.5,7.8),(0,7.0,4.7),40),True)
@shot
def B2():
    "closer on the hot card; its fans barely turn: it slows itself down"
    return heatshot(False,((5.5,4.5,4.2),(-.4,3.2,4.4),55),((5.0,4.2,4.0),(-.4,3.2,4.4),60))
@shot
def C():
    "back of the PC: power switch flips to O, then the cord slides out"
    R=pcset(True); e=R['root']; sw=E('SW'); sw.parent=e; sw.location=(.92,-.06,.72); rk=par(bevel(box('rk',(.26,.10,.16),(0,0,0),new('rock',(.02,.02,.02),.35),0),.02,2),sw); par(text3('I  O',.07,(0,-.06,0),glow('io',(1,1,1),.6),.004,(pi/2,0,0)),sw)
    pl=E('PLG'); pl.parent=e; cm=smudge(new('cord',(.015,.015,.017),.45),.35,.55,3); par(bevel(box('pb',(.50,.90,.34),(0,-.45,0),cm,0),.06,3),pl); par(cyl('pc',.11,2.5,(0,-2.1,-.5),cm,'Y',20,None,.02),pl)
    def pose(t,d):
        a=ez(sg(t,pose.a,pose.a+.18)); sw.rotation_euler=(0,0,0); rk.rotation_euler=(0,.35-.70*a,0); o=ez(sg(t,pose.b,pose.b+.55)); pl.location=(.92,-.02-2.2*o,1.42-.25*o); spin(R,0,t*5*(1-a))
        hc(t/d,((3.8,-9,3.2),(.9,0,1.2),50),((3.0,-7.6,2.7),(.9,0,1.1),55),5,(.92,0,1.1))
    pose.a=1.0; pose.b=2.0; return pose
def fanrig(R):
    "compressed-air can with its straw aimed at the lower front fan; a red blur disk for overspin"
    e=R['root']; c=E('CAN'); c.parent=e; c.location=(-.6,11.3,.27); c.rotation_euler=(0,0,.26); cm=new('canm',(.86,.88,.90),.3,.6); par(cyl('cb',.55,3.2,(0,0,1.6),cm,'Z',40,None,.05),c); par(cyl('cl',.56,1.2,(0,0,1.9),new('canl',(.05,.30,.75),.4),'Z',40,None,0),c); par(cyl('cn',.2,.35,(0,0,3.3),new('noz',(.9,.9,.9),.4),'Z',20,None,.02),c); par(cyl('st',.035,1.6,(0,-.8,3.35),new('straw',(.85,.08,.06),.35),'Y',12,None,0),c)
    bl=glow('blur',RD,.0); bd=cyl('bd',1.15,.05,(.2,8.28,3.6),bl,'Y',48,None,0); bd.parent=e; return c,bl,bd
def burst(R,c0,n=60,seed=3):
    "lint flakes that fly off the fan in slow motion"
    Rn=random.Random(seed); fm=new('flk',(.55,.52,.48),.95); B=[]
    for i in range(n):
        o=crumb('fk',Rn.uniform(.025,.06),i,fm); o.parent=R['root']; v=Vector((Rn.uniform(-1,1),Rn.uniform(-.2,-1.4),Rn.uniform(-.6,1.2))); B.append((o,Vector(c0)+Vector((Rn.uniform(-.9,.9),0,Rn.uniform(-.9,.9))),v,Rn.uniform(0,6)))
    def upd(t):
        for o,p,v,w in B: o.hide_render=t<=0; o.location=p+v*max(t,0)*1.3+Vector((0,0,-.25*max(t,0)**2)); o.rotation_euler=(w*t,w*.7*t,0)
    return upd
@shot
def D2():
    "x-ray of the fan hub: the bearing inside spins red-hot"
    R=pcset(True,front=False); c,bl,bd=fanrig(R); e=R['root']; hub=E('HUB'); hub.parent=e; hub.location=(.2,8.15,3.6); hot=glow('brg',(1,.35,.03),0.); par(torus(.22,.05,hot),hub).rotation_euler=(pi/2,0,0); balls=[par(sph if False else cyl('bl',.045,.09,(.22*math.cos(a),0,.22*math.sin(a)),hot,'Y',12,None,.04),hub) for a in [2*pi*i/8 for i in range(8)]]
    def pose(t,d):
        k=ez(sg(t,.2,1.2)); hub.rotation_euler=(0,t*t*9,0); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('hub') and o.parent in R['front'] and o.parent.location.z<4]; setglow(hot,1.6*k); bd.hide_render=True
        for f in R['front']: f.rotation_euler=(0,t*t*9,0)
        hc(t/d,((1.6,11.0,4.4),(.2,8.2,3.6),60),((1.1,10.2,4.0),(.2,8.2,3.6),70),3,(.2,8.2,3.6))
    return pose
@shot
def E_():
    "can upright, short puffs at the card; then a vacuum nozzle comes in and gets a red no-sign with static sparks"
    R=pcset(True,glass=False); e=R['root']; c=E('CAN2'); c.parent=e; cm=new('canm',(.86,.88,.90),.3,.6); par(cyl('cb',.55,3.2,(0,0,1.6),cm,'Z',40,None,.05),c); par(cyl('cl',.56,1.2,(0,0,1.9),new('canl',(.05,.30,.75),.4),'Z',40,None,0),c); par(cyl('st',.035,1.6,(0,-.8,3.35),new('straw',(.85,.08,.06),.35),'Y',12,None,0),c)
    pm=mat('puff',(.95,.96,.98),.9,alpha=.28); P=[par(bpy.data.objects.new('pf',bpy.data.meshes.new('pf')) if False else cyl('pf',.3,.3,(0,-1.9,3.35),pm,'Y',16,None,.14),c) for _ in range(3)]
    vm=smudge(new('vac',(.18,.19,.21),.45),.35,.5,3); v=E('VAC'); v.parent=e; par(cyl('vt',.38,6,(0,-3,0),vm,'Y',28,None,.05),v); par(bevel(box('vn',(1.4,.5,.5),(0,0,0),vm,0),.08,3),v)
    no=glow('no',RD,1.2); ns=E('NO'); ns.parent=e; par(torus(1.0,.09,no),ns).rotation_euler=(pi/2,0,0); par(box('nb',(1.9,.12,.16),(0,0,0),no,.03),ns).rotation_euler=(0,-.78,0)
    sk=glow('spark',(.55,.8,1),2.5); SP=[cyl('sp',.02,.5,(0,0,0),sk,'Z',6,None,0) for _ in range(6)]; [setattr(s,'parent',e) for s in SP]
    def pose(t,d):
        c.location=(3.4,2.6,3.0+.05*math.sin(t*5)); c.rotation_euler=(0,0,-pi/2); vv=ez(sg(t,pose.v,pose.v+.45)); v.rotation_euler=(0,0,pi/2); v.location=(9.0-5.6*vv,4.2,6.0); v.hide_render=vv<=0; q=ez(sg(t,pose.v+.35,pose.v+.6)); ns.location=(3.6,4.2,6.0); ns.scale=(max(.001,q),)*3; ns.hide_render=q<=0; ns.rotation_euler=(0,0,-1.17)
        for i,p in enumerate(P):
            ph=(t-.15-.45*i); on=0<ph<.5 and t<pose.v; s=.3+ph*2.2; p.scale=(s,s*1.6,s) if on else (.001,)*3; p.hide_render=not on; p.location=(0,-1.9-ph*2.5,3.35)
        for j,s in enumerate(SP):
            r=random.Random(int(t*12)+j*31); s.hide_render=q<.5; s.location=(3.4+r.uniform(-.5,.5),4.2+r.uniform(-.8,.8),6.0+r.uniform(-.8,.8)); s.rotation_euler=(r.uniform(0,3),r.uniform(0,3),0)
        spin(R,t*2,t*4); hc(t/d,((13,8.5,8.5),(.8,3.6,4.8),40),((12.2,8.0,8.0),(.9,3.6,4.8),43),5)
    pose.v=1.9; return pose
S['E']=S.pop('E_')
@shot
def F():
    "clean PC: heat view cool blue, smooth air through to the back, then the normal clean glass side"
    return heatshot(True,((10,12.5,7.8),(0,5.0,4.7),40),((11.5,14.5,8.6),(0,5.0,4.9),36))
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        w,h,spp=map(int,sys.argv[3:6]); last=None
        for q in sys.argv[6:]:
            n,t,d=q.split(',')
            if n!=last: bpy.ops.wm.read_factory_settings(use_empty=True); pose=S[n](); DB.eng(w,h,spp); last=n
            DB.run(n,float(t),float(d),f'{sys.argv[2]}/{n}_{float(t):.2f}.jpg',w,h,spp,pose)
        sys.exit()
    if sys.argv[1]=='still': DB.run(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],*map(int,sys.argv[6:9]))
    else:
        TL=json.load(open('tl_use.json')); MAP=dict(A1='A',B1='B',B2='B2',C1='C',D1='D',D2='D2',E1='E',F1='F',G1='G'); SH={x[3]:x for x in TL['shots']}
        W_=lambda sh,w:next(q[1] for q in TL['lines']['l'+SH[sh][0][1:]]['words'] if q[0].lower().startswith(w))-SH[sh][1]
        MK=dict(C1=dict(a=W_('C1','switch')-.1,b=W_('C1','unplug')-.1),E1=dict(v=W_('E1','house')-.15))
        TL['marks']={SH[k][0]:v for k,v in MK.items()}
        for x in TL['shots']: x[3]=MAP.get(x[3],x[3])
        json.dump(TL,open('tl_farm.json','w')); DB.TLF='tl_farm.json'; DB.farm(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5].split(',') if len(sys.argv)>5 and sys.argv[5]!='all' else None)
