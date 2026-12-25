"""Elden Ring kitchen Short: our own tin knight with a fork, the toaster boss, toast, tea light, fork graveyard. No game art."""
from stage import *
from cars import _join
TAU=2*math.pi
def shoot(fn,f0,f1,lens=40,fst=7):
    """like stage.shoot, but the camera angle never jumps by a full turn"""
    c=camera((0,0,.1),(0,1,0),lens,fst,.4); pr=None
    for f in range(f0-1,f1+2):
        L,T,F=[Vector(q) for q in fn(f)]; q=(T-L).to_track_quat('-Z','Y'); e=q.to_euler('XYZ',pr) if pr else q.to_euler(); pr=e; key(c,f,L,e); c.data.dof.focus_distance=(F-L).length; c.data.dof.keyframe_insert('focus_distance',frame=f)
    return c
def neon(a,b,pa=7,pb=6): mat('neon',a,.4,0,0,pa,a); mat('neon2',b,.4,0,0,pb,b)
def glow4(c=(0,0,0),k=1,K_=(1,.74,.44),A=(1,.42,.10),B_=(.16,.45,1),T_=(1,.80,.55)):
    x,y,_=c; return [area((x-.42,y-.50,.62),(x,y,.02),.34,9.5*k,K_),area((x+.55,y+.10,.40),(x,y,.03),.28,6.5*k,A),area((x-.60,y+.30,.36),(x,y,.03),.28,8*k,B_),area((x+.10,y+.65,.55),(x,y,.04),.40,6*k,T_)]
def link(o,p=None): C.collection.objects.link(o); o.parent=p; return o
def emp(n,p=None,loc=(0,0,0),rot=(0,0,0)): o=link(D.objects.new(n,None),p); o.location=loc; o.rotation_euler=rot; return o
def mesh(n,V,F,m,p=None,smooth=True,sub=0):
    me=D.meshes.new(n); me.from_pydata(V,[],F); me.materials.append(m); me.validate(); me.update(); o=link(D.objects.new(n,me),p)
    if smooth: [setattr(q,'use_smooth',True) for q in me.polygons]
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=sub
    return o
def lathe(pr,m,p=None,n=48,f=None,sub=0,cap=True):
    """pr = [(r,z)..] turned round z; f(angle,i)->radius factor"""
    V=[(r*(f(TAU*k/n,i) if f else 1)*math.cos(TAU*k/n),r*(f(TAU*k/n,i) if f else 1)*math.sin(TAU*k/n),z) for i,(r,z) in enumerate(pr) for k in range(n)]
    F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pr)-1) for k in range(n)]
    if cap: F+=[tuple(range(n))[::-1],tuple((len(pr)-1)*n+k for k in range(n))]
    return mesh('lathe',V,F,m,p,True,sub)
def loft(P,m,p=None,n=14,sub=0):
    """P = [((x,y,z),rx,ry)..] tube with elliptic section; rx along side axis X"""
    V=[]; F=[]; pts=[Vector(a) for a,_,_ in P]
    for i,(a,rx,ry) in enumerate(P):
        t=(pts[min(i+1,len(P)-1)]-pts[max(i-1,0)]).normalized(); sx=Vector((1,0,0)); sx=(sx-t*sx.dot(t)); sx=sx.normalized() if sx.length>.05 else Vector((0,1,0)); sy=t.cross(sx)
        V+=[tuple(pts[i]+sx*rx*math.cos(TAU*k/n)+sy*ry*math.sin(TAU*k/n)) for k in range(n)]
    for i in range(len(P)-1): F+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
    F+=[tuple(range(n))[::-1],tuple((len(P)-1)*n+k for k in range(n))]; return mesh('loft',V,F,m,p,True,sub)
def caps(a,b,r,m,p=None,r2=None,n=16):
    a,b=Vector(a),Vector(b); r2=r2 or r; d=(b-a); L=d.length; d.normalize(); P=[]
    for t in (-90,-60,-30,0): P.append((tuple(a+d*r*math.sin(math.radians(t))),max(r*math.cos(math.radians(t)),r*.02),max(r*math.cos(math.radians(t)),r*.02)))
    for t in (0,30,60,90): P.append((tuple(b+d*r2*math.sin(math.radians(t))),max(r2*math.cos(math.radians(t)),r2*.02),max(r2*math.cos(math.radians(t)),r2*.02)))
    return loft(P,m,p,n)
def ball(r,loc,m,p=None,sc=(1,1,1),seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=seg,ring_count=seg//2); o=C.object; [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.data.materials.append(m); o.parent=p; o.location=loc; o.scale=sc; return o
def bx(size,loc,m,p=None,bev=.002,rot=(0,0,0)): o=box(size,(0,0,0),m,bev); o.parent=p; o.location=loc; o.rotation_euler=rot; [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
def torus(R_,r,m,p=None,loc=(0,0,0),rot=(0,0,0)): bpy.ops.mesh.primitive_torus_add(major_radius=R_,minor_radius=r,major_segments=48,minor_segments=14); o=C.object; [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.data.materials.append(m); o.parent=p; o.location=loc; o.rotation_euler=rot; return o
def steel(n='steel',c=(.60,.62,.66),rough=.30,scale=300,wear=.25):
    """brushed, a little worn metal"""
    if n in D.materials: return D.materials[n]
    m=mat(n,c,rough,1.0); T=m.node_tree; N=T.nodes; K=T.links; q=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=scale; a.inputs['Detail'].default_value=5; K.new(tc.outputs['Object'],a.inputs['Vector'])
    r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.7; r.inputs[3].default_value=rough; r.inputs[4].default_value=min(1,rough+wear); K.new(a.outputs[0],r.inputs[0]); K.new(r.outputs[0],q.inputs['Roughness'])
    b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.0004; K.new(a.outputs[0],b.inputs['Height']); K.new(b.outputs[0],q.inputs['Normal']); return m
def P_(soot=False):
    if soot=='x':
        k=mat('xray',(.04,.12,.6),.4,0,0,.55,(.05,.25,1)); k.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.20; return dict(st=k,dk=k,br=k,red=k,lea=k,eye=k)
    if soot=='rust': k=steel('rust',(.20,.13,.09),.55,160,.3); return dict(st=k,dk=mat('kdark',(.012,.012,.016),.6),br=steel('rust2',(.30,.17,.07),.5),red=mat('krust',(.17,.030,.025),.9),lea=k,eye=mat('noeye',(.012,.012,.016),.6))
    if soot: k=mat('soot',(.018,.016,.015),.85); return dict(st=k,dk=k,br=mat('soot2',(.03,.026,.024),.8),red=mat('soot3',(.024,.018,.016),.95),lea=k,eye=mat('eyew',(1,1,1),.4,0,0,2.2,(1,1,1)))
    return dict(st=steel(),dk=mat('kdark',(.012,.012,.016),.6),br=steel('brass',(.80,.52,.18),.28),red=mat('kred',(.62,.018,.022),.75,0,0,0,None,.05),lea=mat('klea',(.16,.07,.03),.65),eye=mat('eye',(1,.62,.12),.4,0,0,5,(1,.42,.05)))
def helmet(M,p=None,frizz=False,seed=1):
    """great helm, 34 mm high, visor slit on -Y, brush crest"""
    h=emp('helm',p); lathe([(.0168,0),(.0180,.0008),(.0182,.010),(.0190,.0165),(.0190,.0235),(.0170,.0300),(.0110,.0338),(.0004,.0350)],M['st'],h,64); torus(.0181,.0011,M['br'],h,(0,0,.0012)); 
    def band(r,z0,z1,a0,a1,m,n=20,t=0): V=[(r*math.sin(lerp(a0,a1,i/n)),-r*math.cos(lerp(a0,a1,i/n)),z) for z in(z0,z1) for i in range(n+1)]; o=mesh('band',V,[(i,i+1,n+2+i,n+1+i) for i in range(n)],m,h); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=t or .0010; s.offset=1; return o
    band(.0189,.0150,.0212,-1.02,1.02,M['dk'],t=.0006); band(.0190,.0212,.0236,-1.15,1.15,M['br'],t=.0013); band(.0190,.0126,.0150,-1.15,1.15,M['br'],t=.0013); band(.0183,.0010,.0310,-.085,.085,M['br'],6,.0021)
    for sx in(-1,1):
        for i in range(3):
            for j in range(2): a=sx*(.36+.20*i); ball(.0009,(.0184*math.sin(a),-.0184*math.cos(a),.0050+.0036*j),M['dk'],h,seg=10)
    e=[ball(.0030,(sx*.0074,-.0182,.0181),M['eye'],h,(1.15,.55,.80)) for sx in(-1,1)]; h['e0']=e[0].name; h['e1']=e[1].name
    r=random.Random(seed)
    for i in range(26):   # crest from forehead to neck
        t=i/25; a=lerp(-.55,1.75,t); c=Vector((0,.0165*math.sin(a),.0175+.0170*math.cos(a))); d=Vector((r.uniform(-.10,.10) if not frizz else r.uniform(-.9,.9),math.sin(a)*1.0+.42,math.cos(a)+.10)).normalized(); L=(.0150+.0060*math.sin(E_*min(1,t*1.15)))*(r.uniform(.9,1.08) if not frizz else r.uniform(.6,1.25)); b=Vector((r.uniform(-.12,.12),.55,-.25)) if not frizz else Vector((r.uniform(-.6,.6),r.uniform(-.6,.6),.2))
        loft([(tuple(c+d*L*u+b*L*.45*u*u),w,w*1.5) for u,w in((0,.0016),(.3,.0024),(.65,.0022),(.9,.0012),(1,.0002))],M['red'],h,8)
    return h
def fork(m=None,p=None,L=.092):
    """tines at +Z, grip near 0"""
    m=m or steel('forkst',(.78,.79,.82),.16,120,.12); f=emp('fork',p); G=.030
    loft([((0,.0002,-G),.0020,.0010),((0,0,-G+.004),.0038,.0013),((0,0,-G+.016),.0034,.0013),((0,0,.004),.0017,.0012),((0,0,.022),.0014,.0013),((0,-.0006,.030),.0030,.0010),((0,-.0016,.036),.0068,.0008),((0,-.0020,.041),.0074,.0008),((0,-.0020,.0425),.0072,.0008)],m,f,16,1)
    for i in range(4): x=(i-1.5)*.0040; loft([((x,-.0020,.041),.0013,.0008),((x,-.0016,.050),.0011,.0008),((x,.0002,.058),.0010,.0007),((x,.0018,.0635),.0003,.0003)],m,f,8)
    return f
def cap_(m1,m2,p=None):
    """bottle cap shield, open side towards the arm, front = -Y"""
    e=emp('cap',p); g=lambda a,i: 1+(.055*math.cos(21*a) if i<2 else 0); o=lathe([(.0205,0),(.0200,.0022),(.0178,.0050),(.0150,.0060),(.0002,.0062)],m1,e,126,g); o.rotation_euler=(E_/2,0,0)
    s=mesh('star',[(0,0,0)]+[((.0112 if k%2==0 else .0050)*math.sin(k*E_/5),0,(.0112 if k%2==0 else .0050)*math.cos(k*E_/5)) for k in range(10)],[(0,k+1,(k+1)%10+1) for k in range(10)],m2,e,False); s.location=(0,-.0064,0); return e
class Knight:
    """root e on the ground, facing -Y, 88 mm with crest"""
    def __init__(s,soot=False,shield=True,weapon=True,seed=1):
        M=P_(soot); s.M=M; s.e=emp('knight'); s.b=emp('kb',s.e,(0,0,.030)); s.t=emp('kt',s.b)
        lathe([(.0120,-.004),(.0150,.001),(.0138,.007),(.0162,.016),(.0150,.0205),(.0070,.0240)],M['st'],s.t,48,cap=True); torus(.0143,.0016,M['lea'],s.t,(0,0,.0065)); bx((.0060,.0025,.0052),(0,-.0150,.0065),M['br'],s.t,.0008)
        for a in range(8): q=a*TAU/8+.39; o=bx((.0098,.0016,.0120),(.0142*math.sin(q),-.0142*math.cos(q),-.0045),M['red'] if a%2 else M['st'],s.t,.0005,(-.28*math.cos(q),-.28*math.sin(q)*1,q)); 
        s.h=emp('kh',s.t,(0,0,.0215)); s.hm=helmet(M,s.h,soot,seed); s.hm.location=(0,0,-.0005)
        s.al=[]; s.lg=[]
        for sx in(1,-1):
            a=emp('arm',s.t,(sx*.0172,0,.0165)); lathe([(.0001,.0072),(.0050,.0060),(.0078,.0015),(.0082,-.0030),(.0070,-.0034)],M['st'],a,28).rotation_euler=(0,sx*.35,0); caps((0,0,0),(sx*.002,0,-.0150),.0042,M['lea'],a,.0036); lathe([(.0040,-.0150),(.0056,-.0120),(.0050,-.0070)],M['st'],a,24); ball(.0052,(sx*.002,-.0003,-.0185),M['st'],a); s.al.append(a)
            l=emp('leg',s.b,(sx*.0078,0,-.002)); caps((0,0,0),(0,0,-.0190),.0052,M['st'],l,.0046); bx((.0112,.0185,.0090),(0,-.0030,-.0233),M['st'],l,.0036); ball(.0052,(0,-.0016,-.0100),M['br'],l,(1,.8,1)); s.lg.append(l)
        s.wp=emp('wp',s.al[0],(.002,-.0006,-.0185)); s.fk=fork(M['st'] if soot else None,s.wp) if weapon else None
        s.sh=emp('sh',s.al[1],(-.0050,-.0030,-.0160)); s.cp=cap_(M['br'] if soot else mat('capred',(.70,.03,.03),.28,.3,.8),mat('capw',(.92,.88,.80),.4) if not soot else M['br'],s.sh) if shield else None
        s._cape(M['red'])
    def _cape(s,m):
        nx,ny=14,14; W0,W1,L=.0125,.0215,.043
        def P(k):
            V=[]
            for j in range(ny+1):
                v=j/ny
                for i in range(nx+1):
                    u=i/nx*2-1; w=lerp(W0,W1,v**.8); x=u*w; z=.0205-L*v; y=.0125+.006*sm(v*2)-.0065*(abs(u)**2)*(1-v*.55)+.0016*S(u*9+1)*v
                    if k=='back': an=1.15*v; y+=L*v*math.sin(an)*.95; z+=L*v*(1-math.cos(an))+.004*S(v*7)*v
                    if k=='w1': y+=.0060*S(v*6.5+u*1.2)*v
                    if k=='w2': y+=.0060*math.cos(v*6.5-u*1.5)*v-.006*v
                    if k=='side': x+=.022*v*v
                    V.append((x,y,z))
            return V
        F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; o=mesh('cape',P(''),F,m,s.t); o.shape_key_add(name='Basis')
        for k in('back','w1','w2','side'):
            kb=o.shape_key_add(name=k); kb.slider_min=-3; kb.slider_max=3
            for q,v in zip(kb.data,P(k)): q.co=v
        q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.0009; q=o.modifiers.new('d','SUBSURF'); q.levels=1; q.render_levels=2; s.cape=o
    def place(s,f,p,yaw=0,pitch=0,roll=0,q=0,head=(0,0,0),torso=(0,0,0),R_=(0,0,0),L_=(0,0,0),legs=(0,0),wp=(0,0,0),sh=(0,0,0),back=0,wv=None,side=0,sc=1,spread=0):
        """pitch>0 = leans/rolls forward (towards -Y)"""
        key(s.e,f,p,(0,0,yaw),(sc,)*3); key(s.b,f,(0,0,.030*(1+q)),(pitch,roll,0),(1-.45*q,1-.45*q,1+q)); key(s.t,f,None,torso); key(s.h,f,None,head)
        key(s.al[0],f,None,R_); key(s.al[1],f,None,L_); key(s.lg[0],f,None,(legs[0],-spread,0)); key(s.lg[1],f,None,(legs[1],spread,0)); key(s.wp,f,None,wp); key(s.sh,f,None,sh)
        w=f*.55 if wv is None else wv
        for n,v in(('back',back),('w1',.8*S(w)*(.35+abs(back))),('w2',.8*math.cos(w)*(.35+abs(back))),('side',side)): kv(s.cape,n,v,f)
    def show(s,f,on): hide(s.e,f,not on)
    def run(s,f,p,yaw=0,ph=None,amp=1,lean=.28,**k):
        """run cycle, about 9 frames a stride"""
        a=(f if ph is None else ph)*TAU/9.5; hop=abs(S(a))*.0060*amp; d=dict(pitch=lean,q=.05*S(2*a),legs=(-.95*S(a)*amp,.95*S(a)*amp),R_=(-1.15+.25*S(a),0,-.25),L_=(-.55-.45*S(a),0,.30),back=.85+.12*S(2*a),head=(-.20,0,.06*S(a)),wp=(1.25,0,0)); d.update(k); s.place(f,(p[0],p[1],p[2]+hop if len(p)>2 else hop),yaw,**d)
def bread_mats():
    if 'crumb' in D.materials: return D.materials['crumb'],D.materials['crust']
    m=mat('crumb',(.80,.50,.20),.85); T=m.node_tree; N=T.nodes; K=T.links; q=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=38; a.inputs['Detail'].default_value=8; K.new(tc.outputs['Object'],a.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); E=r.color_ramp.elements; E[0].position=.36; E[0].color=(.17,.055,.012,1); E[1].position=.66; E[1].color=(.86,.56,.24,1); x=E.new(.50); x.color=(.62,.29,.075,1); K.new(a.outputs[0],r.inputs[0]); K.new(r.outputs[0],q.inputs['Base Color'])
    b=N.new('ShaderNodeTexNoise'); b.inputs['Scale'].default_value=420; b.inputs['Detail'].default_value=4; K.new(tc.outputs['Object'],b.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.8; u.inputs['Distance'].default_value=.0016; K.new(b.outputs[0],u.inputs['Height']); K.new(u.outputs[0],q.inputs['Normal'])
    c=mat('crust',(.20,.065,.015),.7); return m,c
def toast(w=.082,t=.0125,p=None):
    """slice standing in the XZ plane, centre origin"""
    a,c=bread_mats(); k=f'TOAST{w:.3f}'
    if k in D.meshes: return link(D.objects.new('toast',D.meshes[k]),p)
    pts=[]; h=w/2
    def arc(cx,cz,r,a0,a1,n): return [(cx+r*math.cos(math.radians(lerp(a0,a1,i/n))),cz+r*math.sin(math.radians(lerp(a0,a1,i/n)))) for i in range(n+1)]
    pts+=arc(h*.80,-h*.80,h*.14,-90,0,5)+arc(h*.72,h*.55,h*.34,-35,110,12)+arc(-h*.72,h*.55,h*.34,70,215,12)+arc(-h*.80,-h*.80,h*.14,180,270,5); n=len(pts)
    V=[(x*s_,y,z*s_) for y,s_ in((-t/2,.93),(-t*.36,1),(t*.36,1),(t/2,.93)) for x,z in pts]; F=[tuple(range(n)),tuple(range(3*n,4*n))[::-1]]+[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(3) for i in range(n)]
    o=mesh('toast',V,F,a,p,False); o.data.materials.append(c); 
    for i,q in enumerate(o.data.polygons): q.material_index=0 if i<2 else 1; q.use_smooth=i>=2
    o.data.name=k; o.data.use_fake_user=True; return o
class Toaster:
    """boss, 25 cm wide, face on -Y"""
    W,DP,H,Z=.215,.130,.150,.012
    def __init__(s):
        W,DP,H,Z=s.W,s.DP,s.H,s.Z; s.e=emp('toaster'); s.b=emp('tb',s.e); en=mat('enamel',(.035,.20,.185),.20,0,1); ch=steel('chrome',(.80,.81,.84),.10,60,.08); dk=mat('tdark',(.010,.009,.010),.55); s.gl=mat('coil',(.9,.2,.03),.5,0,0,3,(1,.20,.02)); s.em_=mat('beye',(.9,.20,.01),.35,0,.6,9,(1,.13,.004))
        bo=box((W,DP,H),(0,0,0),en,.034); bo.modifiers['b'].segments=10
        for y in(-.026,.026):
            c=box((.150,.0215,.20),(0,y,.045),dk,.004); m=bo.modifiers.new('x','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'; m.material_mode='TRANSFER'; c.name='cut'
        C.view_layer.objects.active=bo; bpy.ops.object.select_all(action='DESELECT'); bo.select_set(True); [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(bo.modifiers)]
        for o in [o for o in D.objects if o.name.startswith('cut')]: D.objects.remove(o)
        bo.parent=s.b; bo.location=(0,0,Z+H/2); bpy.ops.object.shade_auto_smooth(angle=.7) if hasattr(bpy.ops.object,'shade_auto_smooth') else None
        for y in(-.026,.026):   # chrome slot rims + coils
            for (sx,sy,x_,y_) in((.158,.0035,0,y-.0125),(.158,.0035,0,y+.0125),(.0040,.0285,-.077,y),(.0040,.0285,.077,y)): bx((sx,sy,.0045),(x_,y_,Z+H),ch,s.b,.0014)
            for sd in(-1,1):
                for k in range(6): caps((-.068,y+sd*.0088,Z+.030+k*.021),(.068,y+sd*.0088,Z+.030+k*.021),.0011,s.gl,s.b,n=8)
        bx((W+.006,DP+.006,.016),(0,0,Z+.010),ch,s.b,.007); [lathe([(.010,0),(.011,.004),(.009,Z+.006)],dk,s.b,20).__setattr__('location',(sx*.080,sy*.045,0)) for sx in(-1,1) for sy in(-1,1)]
        y=-DP/2
        s.ey=[]
        for sx in(-1,1):   # dials = eyes, heavy chrome brows
            e=emp('eye',s.b,(sx*.043,y-.001,Z+.098)); torus(.0205,.0036,ch,e,rot=(E_/2,0,0)); q=lathe([(.0195,0),(.0190,.0015),(.012,.0035),(.0002,.0042)],s.em_,e,40); q.rotation_euler=(E_/2,0,0); pu=emp('pu',e,(0,-.0050,0)); ball(.0062,(0,0,0),dk,pu,(.62,.35,1.75)); br=emp('br',s.b,(sx*.043,y-.0050,Z+.1220)); caps((-.0235,0,0),(.0235,0,0),.0046,ch,br,n=14); br.rotation_euler=(0,sx*-.36,0); s.ey.append((e,pu,br))
        mo=bx((.112,.006,.030),(0,y-.0005,Z+.046),dk,s.b,.0028); s.mg=mat('mouth',(.9,.16,.01),.5,0,0,5,(1,.10,.004)); bx((.100,.004,.020),(0,y-.0022,Z+.046),s.mg,s.b,.0015)
        for i in range(9): x=(i-4)*.0122; V=[(x-.0052,y-.0060,Z+.0620),(x+.0052,y-.0060,Z+.0620),(x,y-.0078,Z+.0450)]; loft([((x,y-.0058,Z+.0610),.0050,.0022),((x,y-.0062,Z+.0540),.0036,.0018),((x,y-.0066,Z+.0455 if i%2 else Z+.0475),.0004,.0004)],ch,s.b,10); x2=x+.0061; i<8 and loft([((x2,y-.0058,Z+.0305),.0050,.0022),((x2,y-.0062,Z+.0375),.0034,.0018),((x2,y-.0066,Z+.0440),.0004,.0004)],ch,s.b,10)
        bx((.003,.010,.085),(W/2+.0005,0,Z+.085),dk,s.b,.001); s.lv=emp('lv',s.b,(W/2+.012,0,Z+.120)); bx((.024,.007,.007),(0,0,0),ch,s.lv,.002); bx((.014,.034,.013),(.014,0,0),dk,s.lv,.005)
        s.li=D.lights.new('tl','AREA'); s.li.size=.08; s.li.color=(1,.35,.08); lo=link(D.objects.new('tl',s.li),s.b); lo.location=(0,0,Z+H-.03); lo.rotation_euler=(E_,0,0); s.li.energy=1
    def place(s,f,p=(0,0,0),rot=(0,0,0),sc=(1,1,1),lev=1,glow=1,eye=1,look=(0,0),brow=0,mouth=1):
        key(s.b,f,p,rot,sc); s.lv.location.z=s.Z+.055+.065*lev; s.lv.keyframe_insert('location',frame=f)
        for m,v in((s.gl,5*glow),(s.em_,1.5*eye),(s.mg,1.3*mouth)): i=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value=v; i.keyframe_insert('default_value',frame=f)
        s.li.energy=1.6*glow; s.li.keyframe_insert('energy',frame=f)
        for sx,(e,pu,br) in zip((-1,1),s.ey): pu.location=(.0085*look[0],-.0050,.0085*look[1]); pu.keyframe_insert('location',frame=f); br.rotation_euler=(0,sx*(-.36-.25*brow),0); br.location.z=s.Z+.1220-.004*brow; br.keyframe_insert('rotation_euler',frame=f); br.keyframe_insert('location',frame=f)
class Candle:
    def __init__(s,loc=(0,0,0),k=1):
        s.e=emp('cd',None,loc); al=steel('alu',(.8,.8,.82),.25,200,.1); lathe([(.0215,0),(.0220,.001),(.0222,.0150),(.0232,.0165),(.0222,.0166),(.0214,.0150),(.0212,.0130)],al,s.e,64,lambda a,i:1+.012*math.cos(a*32),cap=False); lathe([(.0212,.0125),(.014,.0118),(.004,.0125),(.0002,.0126)],mat('wax',(.93,.86,.72),.4,0,0,.35,(1,.6,.25),.6),s.e,48,cap=False); caps((0,0,.012),(0,.001,.019),.0008,mat('wick',(.02,.02,.02),.9),s.e,n=8)
        s.fl=emp('fl',s.e,(0,0,.0185)); m=mat('flame',(1,.6,.2),.5,0,0,26,(1,.52,.12)); m2=mat('flame2',(1,.9,.6),.5,0,0,60,(1,.80,.42)); lathe([(.0002,-.001),(.0030,.0004),(.0050,.004),(.0060,.009),(.0052,.015),(.0036,.021),(.0020,.027),(.0009,.031),(.0001,.034)],m,s.fl,24,cap=False,sub=2); 
        s.lt=D.lights.new('cl','POINT'); s.lt.shadow_soft_size=.012; s.lt.color=(1,.62,.28); o=link(D.objects.new('cl',s.lt),s.e); o.location=(0,-.004,.055)
    def burn(s,f,k=1,e=1): key(s.fl,f,None,(.10*S(f*.7),.12*S(f*.93+1),0),(k*(1+.06*S(f*1.9)),k*(1+.06*S(f*1.9)),k*(1+.10*S(f*1.3)))); s.lt.energy=.55*e*(1+.08*S(f*1.7)); s.lt.keyframe_insert('energy',frame=f)

def arm(A,T,out=0,sw=0): return dict(R_=(math.radians(A),0,sw),wp=(math.radians(T-A),0,out))      # A: arm 0 down, -90 forward, -180 up; T: fork 0 up, 90 forward, 180 down
def mixd(a,b,t):
    r={}
    for k in set(a)|set(b):
        z=(0,0,0) if isinstance(a.get(k,b.get(k)),tuple) and len(a.get(k,b.get(k)))==3 else (0,0) if isinstance(a.get(k,b.get(k)),tuple) else 0; x,y=a.get(k,z),b.get(k,z); r[k]=tuple(lerp(p,q,t) for p,q in zip(x,y)) if isinstance(x,tuple) else lerp(x,y,t)
    return r
def poses(f,ks):
    """ks = [(frame,pose dict,ease)] ; ease: 's' smooth, 'f' fast in, 'o' ease out"""
    if f<=ks[0][0]: return dict(ks[0][1])
    for (a,p,_),(b,q,e) in zip(ks,ks[1:]):
        if f<=b: t=(f-a)/(b-a); return mixd(p,q,{'s':sm(t),'f':t*t*t,'o':1-(1-t)**3,'l':t}[e])
    return dict(ks[-1][1])
class Skel:
    def __init__(s,k):
        """bones that sit inside knight k (same empties)"""
        w=mat('bone',(1,1,1),.5,0,0,7,(.80,.92,1)); d=mat('hole',(.01,.02,.08),.9); n0=set(D.objects)
        q=lambda *a: caps(*a[:3],w,a[3],n=10)
        h=k.h; ball(.0150,(0,0,.0205),w,h,(1,1,.98)); bx((.0165,.0150,.0085),(0,-.0035,.0070),w,h,.003); [ball(.0044,(sx*.0062,-.0125,.0190),d,h,(1,1,1.1)) for sx in(-1,1)]; ball(.0020,(0,-.0146,.0132),d,h,(.8,1,1.2)); [bx((.0011,.003,.0060),(x*.0030,-.0108,.0068),d,h,.0002) for x in(-1.5,-.5,.5,1.5)]
        q((0,.002,-.004),(0,.002,.021),.0019,k.t); [torus(.0098-.0006*i,.00125,w,k.t,(0,0,.0185-.0044*i)).__setattr__('scale',(1,.72,1)) for i in range(4)]; ball(.0070,(0,0,-.002),w,k.t,(1.2,.7,.6))
        for a in k.al: q((0,0,0),(0,0,-.0165),.0017,a); ball(.0032,(0,0,-.0185),w,a)
        for l in k.lg: q((0,0,0),(0,0,-.0205),.0019,l); bx((.0060,.0125,.0036),(0,-.0030,-.0245),w,l,.0012)
        s.o=[o for o in D.objects if o not in n0]
    def show(s,f,on):
        for o in s.o: o.hide_render=not on; o.keyframe_insert('hide_render',frame=f)
def spark_m(): return mat('spark',(1,.7,.2),.5,0,0,22,(1,.55,.12))
def sparks(n,f0,pos,sp=(.3,.9),up=(.2,1.1),dirs=(0,TAU),seed=0,life=9,m=None,r=(.0007,.0016),fa=-1,fb=100,g=3.2):
    q=random.Random(seed); m=m or spark_m()
    for i in range(n):
        o=blob(q.uniform(*r),m,1); a=q.uniform(*dirs); s_=q.uniform(*sp); v=Vector((math.cos(a)*s_,math.sin(a)*s_,q.uniform(*up))); L=life*q.uniform(.6,1.2); t0=f0+q.uniform(0,1)
        for f in range(fa,fb+1):
            t=(f-t0)/30; on=0<=t*30<L; o.hide_render=not on; o.keyframe_insert('hide_render',frame=f)
            if on: vv=v+Vector((0,0,-g*t)); p=Vector(pos)+v*t+Vector((0,0,-.5*g*t*t)); p.z=max(.001,p.z); key(o,f,p,vv.to_track_quat('Z','Y').to_euler(),(1,1,3.5*(1-t*30/L)+.6))
def crumbs(n,f0,pos,seed=0,sp=(.1,.6),up=(.3,1.1),r=(.0010,.0030),**k): burst(n,f0,pos,bread_mats()[1],sp,up,r,seed,flat=False,**k)
def bolt(a,b,f,n=9,j=.020,seed=0,r=.0011,hold=2,fa=-1,fb=100,m=None):
    q=random.Random(seed); a,b=Vector(a),Vector(b); P=[a.lerp(b,i/n)+(Vector((q.uniform(-j,j),q.uniform(-j,j),q.uniform(-j,j))) if 0<i<n else Vector()) for i in range(n+1)]; o=loft([(tuple(p),r*(1-.5*abs(i/n*2-1)),r*(1-.5*abs(i/n*2-1))) for i,p in enumerate(P)],m or mat('bolt',(.6,.8,1),.5,0,0,30,(.45,.68,1)),None,6)
    for g in range(fa,fb+1): o.hide_render=not(f<=g<f+hold); o.keyframe_insert('hide_render',frame=g)
def smoke(n=8,seed=2):
    from sc_pot import steam; L=steam(0,n,seed); return L
def puff(L,f,at,on,rate=30,rise=.16,size=1,drift=.02,al=.55):
    for q,sx,ph,sz,rr in L:
        life=(f/rate+ph)%1; s_=(.010+.036*life)*sz*size; key(q,f,(at[0]+sx*(.010+drift*life),at[1]-.004+.006*ph,at[2]+rise*life),(E_/2,rr+life*1.4,0),(s_,)*3); q.color=(1,1,1,al*on*S(E_*life)); q.keyframe_insert('color',frame=f)
def tstick(o,f0,f1,a,b,vz=None,yaw=0,tilt=.5,spin=2,fa=-1,fb=100,h=.034,g=3.2,hide0=True):
    """toast flies from a (frame f0) to the table point b (frame f1), corner bites into the wood and it quivers"""
    a,b=Vector(a),Vector((b[0],b[1],h)); T=(f1-f0)/30; vz=(b.z-a.z+.5*g*T*T)/T
    for f in range(fa,fb+1):
        t=(f-f0)/30; hide(o,f,t<0 and hide0)
        if t<0: key(o,f,a,(0,0,yaw)); continue
        if f<f1: u=t/T; p=a+(b-a)*u; p.z=a.z+vz*t-.5*g*t*t; key(o,f,p,(spin*TAU*(u-1),tilt*u,yaw))
        else: u=(f-f1)/30; w=math.exp(-9*u)*math.cos(u*70); key(o,f,b,(.10*w,tilt+.05*w,yaw))
