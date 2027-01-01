# Own geometry for the Short: materials, inner side panel with the two dust ports, blower fan, dust, vacuum nozzle, plug, screw. Units: 1 = 10 cm.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
S=bpy.context.scene
def link(o,col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mat(name,col,rough=.5,metal=0,coat=0,emit=None,es=0,bump=0,bscale=400,sss=0,alpha=1,trans=0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; b=n['Principled BSDF']; i=b.inputs
    i['Base Color'].default_value=(*col,1); i['Roughness'].default_value=rough; i['Metallic'].default_value=metal; i['Coat Weight'].default_value=coat; i['Subsurface Weight'].default_value=sss; i['Alpha'].default_value=alpha; i['Transmission Weight'].default_value=trans
    if emit: i['Emission Color'].default_value=(*emit,1); i['Emission Strength'].default_value=es
    if bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=2; c=n.new('ShaderNodeTexCoord'); u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.002
        l=m.node_tree.links; l.new(c.outputs['Object'],t.inputs['Vector']); l.new(t.outputs['Fac'],u.inputs['Height']); l.new(u.outputs['Normal'],i['Normal'])
    return m
def mesh(name,V,F,m=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update(); o=link(bpy.data.objects.new(name,me))
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    return o
def bevel(o,w=.02,seg=3,ang=.6):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=ang; b.harden_normals=False; o.data.shade_smooth(); return o
def box(name,sz,loc=(0,0,0),m=None,bv=.02):
    x,y,z=[s/2 for s in sz]; V=[(a,b,c) for a in(-x,x) for b in(-y,y) for c in(-z,z)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=mesh(name,V,F,m); o.location=loc
    return bevel(o,bv) if bv else o
def cyl(name,r,h,loc=(0,0,0),m=None,axis='Z',n=64,r2=None,bv=.01):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); me.materials.append(m) if m else 0
    me.transform({'X':Matrix.Rotation(math.pi/2,4,'Y'),'Y':Matrix.Rotation(-math.pi/2,4,'X'),'Z':Matrix()}[axis]); o.location=loc; return bevel(o,bv) if bv else o
def rpoly(P,r,n=6):
    "rounded polygon: list of (x,y) corners -> smooth outline"
    out=[]; k=len(P)
    for i in range(k):
        a,b,c=Vector(P[i-1]),Vector(P[i]),Vector(P[(i+1)%k]); u=(a-b).normalized(); v=(c-b).normalized(); ang=u.angle(v); d=min(r/math.tan(ang/2),(a-b).length*.45,(c-b).length*.45); p0=b+u*d; p1=b+v*d
        for j in range(n+1): t=j/n; out.append(tuple(p0*(1-t)**2+b*2*t*(1-t)+p1*t*t))
    return out
def prism(name,P,z0,z1,m=None,flip=False):
    n=len(P); V=[(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; o=mesh(name,V,F,m)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def boolean(o,c,op='DIFFERENCE'):
    b=o.modifiers.new('bool','BOOLEAN'); b.object=c; b.operation=op; b.solver='EXACT'; c.hide_render=True; c.hide_viewport=True; return b
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def join(L,name):
    "merge objects (keeps materials, applies modifiers and transforms)"
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); mats=[]
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); idx=[]
        for q in me.materials:
            if q not in mats: mats.append(q)
            idx.append(mats.index(q))
        a=len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[a:]: f.material_index=idx[f.material_index] if idx else 0
        bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(q) for q in mats]; o=bpy.data.objects.new(name,me); link(o)
    for x in L: bpy.data.objects.remove(x)
    return o
# ---- dust
def fluff(name,r=.1,strands=700,seed=1,m=None,curl=1.0,th=.0006,core=True):
    "a dust bunny: tangled fine curly fibres around a lumpy soft core, with grit caught in it"
    R=random.Random(seed); cu=bpy.data.curves.new(name+'_c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=th; cu.bevel_resolution=0
    g=lambda:Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))
    sq=Vector((1,.8,.72)); off=Vector((seed*3.1,1,2))
    for s in range(strands):
        n0=g().normalized(); lump=1+.35*noise.noise(n0*1.6+off); p=n0*r*lump*(R.random()**.45)*.78; d=(g()+n0*.2).normalized(); ax=g().normalized(); w=R.uniform(.15,.5)*curl; n=R.randint(12,22); st=r*R.uniform(.05,.1); sp=cu.splines.new('POLY'); sp.points.add(n-1)
        for i in range(n):
            q=Vector((p.x*sq.x,p.y*sq.y,p.z*sq.z)); sp.points[i].co=(*q,1); sp.points[i].radius=R.uniform(.7,1.2)*(1-.6*i/n); d=(Matrix.Rotation(w,3,ax)@d+g()*.10-p*(.8/r*max(0,p.length/r-.8))).normalized(); p=p+d*st
    if m: cu.materials.append(m)
    L=[link(bpy.data.objects.new(name+'_c',cu))]
    if core:
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=r*.60)
        for v in bm.verts:
            u=v.co.normalized(); k=1+.35*noise.noise(u*1.6+off)+.28*noise.noise(u*5+off)+.16*noise.noise(u*14+off); v.co=Vector((v.co.x*sq.x,v.co.y*sq.y,v.co.z*sq.z))*k
        me=bpy.data.meshes.new(name+'_k'); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); L.append(link(bpy.data.objects.new(name+'_k',me)))
    for i in range(14): o=crumb(name+'_g',r*R.uniform(.02,.055),i,m); p=g().normalized()*r*R.uniform(.55,.95); o.location=Vector((p.x*sq.x,p.y*sq.y,p.z*sq.z)); L.append(o)
    bpy.context.view_layer.update(); return join(L,name)
def crumb(name,r=.01,seed=0,m=None):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r)
    for v in bm.verts: v.co*=1+.55*noise.noise(v.co*(1.6/r)+Vector((seed,0,0)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m) if m else 0; return link(bpy.data.objects.new(name,me))
# ---- blower fan (axis = X, so it faces the side of the console)
def fan(R=.6,h=.45,n=39,m=None,mh=None):
    L=[]
    for i in range(n):
        a=2*math.pi*i/n; V=[]; F=[]; k=5
        for j in range(k):
            t=j/(k-1); rr=R*(.70+.28*t); aa=a+.20*t*t+.02; dx=.012
            for s in(-1,1):
                for z in(-h/2,h/2): V.append((z,(rr)*math.cos(aa+s*dx/rr),(rr)*math.sin(aa+s*dx/rr)))
        for j in range(k-1):
            q=j*4; F+=[(q,q+1,q+5,q+4),(q+2,q+6,q+7,q+3),(q,q+4,q+6,q+2),(q+1,q+3,q+7,q+5)]
        F+=[(0,2,3,1),(k*4-4,k*4-3,k*4-1,k*4-2)]; L.append(mesh('bl',V,F,m,True))
    hub=cyl('hub',R*.40,h*.72,(0,0,0),mh or m,'X',64,R*.34,.03); back=cyl('back',R*.70,.03,(h*.1,0,0),m,'X',64); L+=[hub,back]
    for x in(-h/2,h/2):
        bm=bmesh.new(); N=96
        ri,ro=R*.93,R*1.0; vs=[[bm.verts.new((x+dx,r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N))) for i in range(N)] for dx,r in((-.02,ri),(-.02,ro),(.02,ro),(.02,ri))]
        for a in range(4):
            for i in range(N): bm.faces.new((vs[a][i],vs[a][(i+1)%N],vs[(a+1)%4][(i+1)%N],vs[(a+1)%4][i]))
        me=bpy.data.meshes.new('ring'); bm.normal_update(); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); L.append(link(bpy.data.objects.new('ring',me)))
    for k in range(6): a=k*math.pi/3; L.append(cyl('dot',.014,.02,(-h*.36,R*.24*math.cos(a),R*.24*math.sin(a)),mat('steel',(.7,.7,.72),.3,1),'X',16,None,.003))
    return join(L,'FAN')
# ---- world / lights / camera
def world(top,bot,strength=1.0,light=None,ls=.6):
    "screen gradient for the camera, soft light for everything else"
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; n.clear(); out=n.new('ShaderNodeOutputWorld'); mx=n.new('ShaderNodeMixShader'); lp=n.new('ShaderNodeLightPath'); a=n.new('ShaderNodeBackground'); b=n.new('ShaderNodeBackground')
    tc=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ'); rp=n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(*bot,1); rp.color_ramp.elements[1].color=(*top,1); rp.color_ramp.elements[0].position=.12; rp.color_ramp.elements[1].position=.9
    l.new(tc.outputs['Window'],sep.inputs[0]); l.new(sep.outputs['Y'],rp.inputs[0]); l.new(rp.outputs[0],b.inputs[0]); b.inputs[1].default_value=strength; a.inputs[0].default_value=(*(light or (.75,.85,1)),1); a.inputs[1].default_value=ls
    l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(a.outputs[0],mx.inputs[1]); l.new(b.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0]); return w
def area(loc,to,size,power,col=(1,1,1),name='A'):
    L=bpy.data.lights.new(name,'AREA'); L.size=size; L.energy=power; L.color=col; o=link(bpy.data.objects.new(name,L)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
CAM=None
def camera(loc,to,lens=60,dof=None,f=4,roll=0):
    global CAM
    sc=bpy.context.scene
    if CAM is None or CAM.name not in sc.objects: c=bpy.data.cameras.new('cam'); CAM=link(bpy.data.objects.new('cam',c)); sc.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_start=.01
    CAM.location=loc; CAM.rotation_euler=((Vector(to)-Vector(loc)).to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),roll)).to_euler(); CAM.data.lens=lens*(float(__import__('os').environ.get('LENSK','.47')) if sc.render.resolution_y>sc.render.resolution_x else 1); CAM.data.dof.use_dof=dof is not None
    if dof is not None: CAM.data.dof.focus_distance=dof; CAM.data.dof.aperture_fstop=f
    return CAM
def engine(w=1080,h=1920,spp=48,look='AgX - Medium High Contrast'):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=8; c.caustics_reflective=c.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.fps=30; s.render.use_persistent_data=True; s.render.image_settings.file_format='PNG'; s.view_settings.view_transform='AgX'
    try: s.view_settings.look=look
    except Exception as e: print(e)
ease=lambda t:0 if t<=0 else 1 if t>=1 else t*t*(3-2*t)
eout=lambda t:0 if t<=0 else 1 if t>=1 else 1-(1-t)**3
lerp=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b)) if isinstance(a,(tuple,list,Vector)) else a+(b-a)*t
