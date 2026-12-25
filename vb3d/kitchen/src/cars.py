"""Our toy cars. Base mesh: 'Car Concept' by Eric Chadwick / DGG (CC BY 4.0, Khronos glTF sample assets), logos and interior removed, own paint.
car(kind) -> Car with .e (root on the ground, nose = -Y), .b (body empty for pitch/roll/squash), .w (4 wheel empties)"""
from kitchen import *
import random
CAR=.026          # scale: 4.35 m car -> 0.113 m toy
_T={}
def mat(n,col,rough=.3,metal=0,coat=0,em=0,ecol=None,sss=0):
    if n in D.materials: return D.materials[n]
    m=D.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.05
    if em: p.inputs['Emission Color'].default_value=(*(ecol or col),1); p.inputs['Emission Strength'].default_value=em
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.004,.002,.0015)
    return m
def _join(obs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    C.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=C.object; o.name=name; return o
DROP=('Interior','Wipers','License','BrakePad','Axles','HoodInterior','Engine')
def template():
    if _T.get('ok') and 'T_body' in D.meshes: return
    b=set(D.objects); bpy.ops.import_scene.gltf(filepath=R+'/con/CarConcept.glb'); o=[x for x in D.objects if x not in b]; C.view_layer.update(); keep=[]; wh=[]
    for x in o:
        if x.type!='MESH': continue
        if x.parent and x.parent.name.startswith('Wheel') : (wh.append(x) if x.parent.name=='WheelFrontL' and 'Pad' not in x.name else None); continue
        if any(k in x.name for k in DROP): continue
        keep.append(x)
    for x in keep: M=x.matrix_world.copy(); x.data=x.data.copy(); x.data.transform(M); x.parent=None; x.matrix_world=Matrix(); 
    for x in wh:
        L=x.matrix_local.copy(); x.data=x.data.copy(); x.data.transform(L); x.parent=None; x.matrix_world=Matrix()
    bo=_join(keep,'T_body'); we=_join(wh,'T_wheel'); bo.data.name='T_body'; we.data.name='T_wheel'
    bo.data.use_fake_user=True; we.data.use_fake_user=True; bo.data.transform(Matrix.Scale(CAR,4)); we.data.transform(Matrix.Scale(CAR,4)); _T['names']=[m.name if m else '' for m in bo.data.materials]; _T['wn']=[m.name if m else '' for m in we.data.materials]
    for x in list(o):
        try: D.objects.remove(x)
        except ReferenceError: pass
    _T['ok']=1
ROLE=lambda n: 'p1' if 'Paint 1' in n else 'p2' if 'Paint 2' in n else 'glass' if 'Glass' in n else 'head' if 'Headlight' in n else 'tail' if ('Brakelight' in n or 'Signal' in n) else 'mir' if 'Mirror' in n else 'dark'
WPOS=[(.98,-1.485),(-.98,-1.485),(.98,1.31),(-.98,1.31)]
class Car:
    def __init__(s,kind='red',seed=0):
        template(); s.kind=kind; e=lambda n,p=None: (lambda o:(C.collection.objects.link(o),setattr(o,'parent',p),o)[2])(D.objects.new(n,None)); s.e=e('car'); s.b=e('cb',s.e); s.obs=[]; s.i=seed
        P={'red':(mat('c_red',(.72,.012,.02),.28,.35,1),mat('c_blk',(.015,.015,.02),.3,.2,1)),'cop':(mat('c_wht',(.82,.84,.86),.3,0,1),mat('c_navy',(.012,.016,.035),.3,.2,1))}[kind if kind in('red','cop') else 'red']
        # each car needs its own light materials (they are keyed)
        s.head=mat(f'head{id(s)}',(1,.95,.85),.15,0,0,3,(1,.86,.62)); s.tail=mat(f'tail{id(s)}',(.8,.02,.02),.2,0,0,1.2,(1,.03,.02))
        me=D.meshes['T_body'].copy(); o=D.objects.new('body',me); C.collection.objects.link(o); o.parent=s.b; s.body=o; g=mat('c_glass',(.012,.016,.024),.06,.0,1); dk=mat('c_dark',(.02,.02,.022),.5); R_={'p1':P[0],'p2':P[1],'glass':g,'head':s.head,'tail':s.tail,'mir':mat('c_mir',(.7,.75,.8),.05,1),'dark':dk}
        for i,n in enumerate(_T['names']): me.materials[i]=R_[ROLE(n)]
        if kind=='cop': # doors stay white, bonnet + rear go navy
            i1=[i for i,n in enumerate(_T['names']) if ROLE(n)=='p1']; i2=[i for i,n in enumerate(_T['names']) if ROLE(n)=='p2'][0]
            for p in me.polygons:
                if p.material_index in i1 and not(-1.02<p.center.y/CAR<.70 and p.center.z/CAR<1.0): p.material_index=i2
                elif ROLE(_T['names'][p.material_index])=='p2' and p.center.z/CAR>.95: p.material_index=i1[0]
        s.w=[]; tm=mat('c_tyre',(.018,.018,.02),.75); rm=mat('c_rim',(.62,.64,.68),.25,.9) if kind!='cop' else mat('c_rimd',(.35,.37,.4),.35,.8)
        for i,(x,y) in enumerate(WPOS):
            h=e('hub',s.e); h.location=(x*CAR,y*CAR,.384*CAR); sp=e('spin',h); wm=D.meshes['T_wheel']; k='W_'+kind
            if k not in D.meshes:
                q=wm.copy(); q.name=k
                for j,n in enumerate(_T['wn']): q.materials[j]=tm if 'Tire' in n else rm
            q=D.objects.new('wheel',D.meshes[k]); C.collection.objects.link(q); q.parent=sp; q.scale=(-1 if x<0 else 1,1,1); s.w.append((h,sp))
        if kind=='cop': s.bar()
    def bar(s):
        s.lr=mat(f'lr{id(s)}',(.5,.01,.01),.2,0,1,1,(1,.02,.03)); s.lb=mat(f'lb{id(s)}',(.01,.03,.5),.2,0,1,1,(.03,.12,1)); z=1.20*CAR; base=box((.98*CAR,.26*CAR,.07*CAR),(0,.02*CAR,z-.02*CAR),mat('c_dark',(.02,.02,.022),.5),.0006)
        a=box((.44*CAR,.24*CAR,.17*CAR),(-.25*CAR,.02*CAR,z+.09*CAR),s.lr,.0012); b=box((.44*CAR,.24*CAR,.17*CAR),(.25*CAR,.02*CAR,z+.09*CAR),s.lb,.0012)
        for o in(base,a,b): o.parent=s.b
        for sd in(-1,1):   # COPS on the doors
            c=D.curves.new('t','FONT'); c.body='POLICE'; c.size=.36*CAR; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.004*CAR; c.font=D.fonts.load(R+'/bc8.ttf',check_existing=True); t=D.objects.new('t',c); C.collection.objects.link(t); t.data.materials.append(mat('c_navy',(.012,.016,.035),.3,.2,1)); t.parent=s.b; t.location=(sd*1.095*CAR,-.12*CAR,.66*CAR); t.rotation_euler=(math.radians(82),0,sd*math.pi/2)
        lamp=D.lights.new('cop','POINT'); lamp.shadow_soft_size=.01; s.lamp=D.objects.new('cop',lamp); C.collection.objects.link(s.lamp); s.lamp.parent=s.b; s.lamp.location=(0,.02*CAR,z+.4*CAR)
    def place(s,f,p,yaw,roll=0,pitch=0,q=0,dist=0,steer=0,lift=0):
        """p ground point, yaw rad (0 = nose to -Y), q squash (+ = taller), dist = travelled metres for the wheels"""
        key(s.e,f,(p[0],p[1],(p[2] if len(p)>2 else 0)),(0,0,yaw),(1,1,1)); s.b.location=(0,0,lift); s.b.rotation_euler=(pitch,roll,0); s.b.scale=(1-.45*q,1-.25*q,1+q)
        for d in('location','rotation_euler','scale'): s.b.keyframe_insert(d,frame=f)
        for i,(h,sp) in enumerate(s.w):
            if i<2: h.rotation_euler=(0,0,steer); h.keyframe_insert('rotation_euler',frame=f)
            sp.rotation_euler=(dist/(.384*CAR),0,0); sp.keyframe_insert('rotation_euler',frame=f)
    def em(s,f,head=None,tail=None,siren=None):
        for m,v in((s.head,head),(s.tail,tail)):
            if v is not None: i=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value=v; i.keyframe_insert('default_value',frame=f)
        if siren is not None:   # 0 off, else brightness; alternates every 3 frames
            on=siren>0; a=((f+s.i*2)//4)%2==0
            for m,v in((s.lr,a),(s.lb,not a)): i=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value=(7*siren if v else .25) if on else .05; i.keyframe_insert('default_value',frame=f)
            l=s.lamp.data; l.energy=.5*siren if on else 0; l.color=(1,.05,.04) if a else (.05,.16,1); l.keyframe_insert('energy',frame=f); l.keyframe_insert('color',frame=f)
def glaze(car,seed=1,n=150):
    """pink icing with drips over a car + sprinkles; returns objects parented to one empty (car.b child)"""
    r=random.Random(seed); src=D.objects.new('gz',D.meshes['T_body'].copy()); C.collection.objects.link(src); bm_=src.data
    import bmesh; bm=bmesh.new(); bm.from_mesh(bm_); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<.12*CAR],context='VERTS'); bm.to_mesh(bm_); bm.free(); bm_.materials.clear()
    C.view_layer.objects.active=src; src.select_set(True); so=src.modifiers.new('s','SOLIDIFY'); so.thickness=.10*CAR; so.offset=0; rm=src.modifiers.new('r','REMESH'); rm.mode='VOXEL'; rm.voxel_size=.045*CAR; sm_=src.modifiers.new('m','SMOOTH'); sm_.factor=.6; sm_.iterations=14
    dg=C.evaluated_depsgraph_get(); me=D.meshes.new_from_object(src.evaluated_get(dg)); D.objects.remove(src)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7)
    def low(x,y):  # wavy drip line
        a=math.atan2(y/2.2,x)*1.0; s_=math.atan2(y,x*2); return (.60+(.15 if y<-1.75*CAR else 0)+.13*math.sin(s_*9+1)+.10*math.sin(s_*17+2)+.05*math.sin(s_*31))*CAR
    for v in bm.verts: v.co+=v.normal*.045*CAR
    bm.normal_update()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<low(*f.calc_center_median().xy) or f.normal.z<-.35],context='FACES')
    # keep only the biggest (outer) island
    seen=set(); best=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; isl=[]; seen.add(v)
        while st:
            q=st.pop(); isl.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        if len(isl)>len(best): best=isl
    bs=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in bs],context='VERTS')
    me2=D.meshes.new('glaze'); bm.to_mesh(me2); bm.free(); o=D.objects.new('glaze',me2); C.collection.objects.link(o); [setattr(p,'use_smooth',True) for p in me2.polygons]
    me2.materials.append(mat('icing',(.93,.20,.40),.22,0,.6,0,None,.25)); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.07*CAR; so.offset=0; sb=o.modifiers.new('b','SMOOTH'); sb.iterations=4
    e=D.objects.new('gz_e',None); C.collection.objects.link(e); e.parent=car.b; o.parent=e
    cols=[(1,.78,.05),(.05,.62,.95),(.98,.98,.95),(.35,.85,.25),(.55,.2,.9),(1,.35,.05)]; fs=[p for p in me2.polygons if p.normal.z>.25]; w=[p.area for p in fs]; spr=[]
    for i,p in enumerate(r.choices(fs,w,k=n)):
        c=cols[i%6]; bpy.ops.mesh.primitive_cylinder_add(radius=.026*CAR,depth=.17*CAR,vertices=10); q=C.object; b=q.modifiers.new('b','BEVEL'); b.width=.02*CAR; b.segments=2; q.data.materials.append(mat('spr%d'%(i%6),c,.3,0,.4)); nn=Vector(p.normal); tdir=nn.orthogonal().normalized(); tdir.rotate(Matrix.Rotation(r.uniform(0,6.28),3,nn)); q.rotation_euler=tdir.to_track_quat('Z','Y').to_euler(); q.location=Vector(p.center)+nn*.05*CAR; spr.append(q)
    sp=_join(spr,'sprinkles'); sp.parent=e; return e,o,sp
def donut(loc,r_=.034,seed=0,rot=(0,0,0),glz=(.93,.20,.40)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r_*.62,minor_radius=r_*.38,major_segments=72,minor_segments=36); o=C.object; o.scale=(1,1,.86); m=mat('dough',(.62,.33,.12),.6,0,0,0,None,.15); o.data.materials.append(m); rr=random.Random(seed)
    for p in o.data.polygons: p.use_smooth=True
    bpy.ops.mesh.primitive_torus_add(major_radius=r_*.62,minor_radius=r_*.405,major_segments=144,minor_segments=48); g=C.object; import bmesh; bm=bmesh.new(); bm.from_mesh(g.data)
    def cut(v):
        a=math.atan2(v.y,v.x); d=math.hypot(v.x,v.y)-r_*.62; return v.z<r_*(-.02+.10*math.sin(a*5+seed)+.07*math.sin(a*11+2))*(1 if d>0 else .6)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if cut(f.calc_center_median())],context='FACES'); bm.to_mesh(g.data); bm.free(); g.scale=(1,1,.88)
    for p in g.data.polygons: p.use_smooth=True
    s_=g.modifiers.new('s','SOLIDIFY'); s_.thickness=r_*.05; q=g.modifiers.new('m','SMOOTH'); q.iterations=6; g.data.materials.append(mat('icing%.2f'%glz[0],glz,.22,0,.6,0,None,.25)); e=D.objects.new('donut',None); C.collection.objects.link(e); o.parent=e; g.parent=e
    cols=[(1,.78,.05),(.05,.62,.95),(.98,.98,.95),(.35,.85,.25),(.55,.2,.9),(1,.35,.05)]; spr=[]
    for i in range(46):
        a=rr.uniform(0,6.283); t=rr.uniform(.25,2.9); R1=r_*.62+r_*.42*math.cos(t); nn=Vector((math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t))); bpy.ops.mesh.primitive_cylinder_add(radius=r_*.022,depth=r_*.15,vertices=10); k=C.object; td=nn.orthogonal().normalized(); td.rotate(Matrix.Rotation(rr.uniform(0,6.28),3,nn)); k.rotation_euler=td.to_track_quat('Z','Y').to_euler(); k.location=(R1*math.cos(a),R1*math.sin(a),r_*.42*.88*math.sin(t)); k.data.materials.append(mat('spr%d'%(i%6),cols[i%6],.3,0,.4)); spr.append(k)
    k=_join(spr,'dspr'); k.parent=e; e.location=loc; e.rotation_euler=rot; return e
