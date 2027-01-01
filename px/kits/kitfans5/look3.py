# LOOK 3 (Dec 27 2026): real room light + micro surfaces + real camera, for every VoxelBrief / Playnox 3D scene.
# world axes: Z up. All pictures/HDRIs used here are CC0 (Poly Haven, shipped inside bpy) or drawn by us.
import bpy,math,os,random,numpy as np
from mathutils import Vector,Matrix
from parts import link,mesh,box,cyl,bevel
W=os.path.join(os.path.dirname(bpy.__file__),'5.3/datafiles/studiolights/world') if os.path.isdir(os.path.join(os.path.dirname(bpy.__file__),'5.3')) else os.path.join(bpy.utils.system_resource('DATAFILES'),'studiolights/world')
def room(hdri='interior',strength=1.0,rot=0,cam=None,camrot=None,blur=0,tint=(1,1,1),camgain=1):
    "light from a real room; the camera sees the same room (soft) or cam=(top,bottom) colours"
    w=bpy.data.worlds.new('w3'); S=bpy.context.scene; S.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputWorld'); b=n.new('ShaderNodeBackground'); e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{W}/{hdri}.exr',check_existing=True); m=n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,math.radians(rot)); t=n.new('ShaderNodeTexCoord'); l.new(t.outputs['Generated'],m.inputs[0]); l.new(m.outputs[0],e.inputs[0]); mu=n.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; l.new(e.outputs[0],mu.inputs[6]); mu.inputs[7].default_value=(*tint,1); l.new(mu.outputs[2],b.inputs[0]); b.inputs[1].default_value=strength
    if cam:
        c=n.new('ShaderNodeBackground'); r=n.new('ShaderNodeValToRGB'); s=n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Window'],s.inputs[0]); r.color_ramp.elements[0].color=(*cam[1],1); r.color_ramp.elements[1].color=(*cam[0],1); r.color_ramp.interpolation='EASE'; l.new(s.outputs[1],r.inputs[0]); l.new(r.outputs[0],c.inputs[0]); lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(c.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    else: l.new(b.outputs[0],o.inputs[0])
    return b
def soft(loc,to,size,e,col=(1,1,1),name='k',spread=None):
    L=bpy.data.lights.new(name,'AREA'); L.size=size; L.energy=e; L.color=col; o=link(bpy.data.objects.new(name,L)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    if spread: L.spread=math.radians(spread)
    return o
def cam(loc,to,lens=70,focus=None,f=2.8,roll=0,o=None):
    "real camera: long lens, focus point, small roll. scene unit = 4 cm"
    s=bpy.context.scene; c=o or s.camera
    if not c: c=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); s.camera=c
    d=c.data; d.sensor_fit='VERTICAL'; d.sensor_height=36; d.lens=lens; d.clip_start=.02; c.location=loc; q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); c.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
    d.dof.use_dof=focus is not None
    if focus is not None: d.dof.focus_distance=(Vector(focus)-Vector(loc)).length if not isinstance(focus,(int,float)) else focus; d.dof.aperture_fstop=f; d.dof.aperture_blades=9
    return c
def eng(w,h,spp,gpu=None,mb=False):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=10; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; r.use_persistent_data=True; r.use_motion_blur=mb; r.motion_blur_shutter=.45
    v=s.view_settings; v.view_transform='AgX'; v.look='AgX - Medium High Contrast'; v.exposure=.35; v.gamma=1
    g=gpu or os.environ.get('GPU')
    if g: p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=g; p.get_devices(); [setattr(x,'use',x.type==g) for x in p.devices]; c.device='GPU'; c.denoising_use_gpu=True
# ---------- surfaces
def _n(m): return m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def new(name,col,rough,metal=0,coat=0,spec=.5):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value=(*col,1); b['Roughness'].default_value=rough; b['Metallic'].default_value=metal; b['Coat Weight'].default_value=coat; b['Coat Roughness'].default_value=.08; b['Specular IOR Level'].default_value=spec; return m
def smudge(m,lo,hi,scale=2.5):
    "roughness is never one number"
    n,l,b=_n(m); t=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=scale; a.inputs['Detail'].default_value=7; a.inputs['Roughness'].default_value=.62; a.inputs['Distortion'].default_value=.6; r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.33; r.inputs[2].default_value=.67; r.inputs[3].default_value=lo; r.inputs[4].default_value=hi; l.new(t.outputs['Object'],a.inputs[0]); l.new(a.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness']); return m
def grain(m,strength=.12,scale=140,edge=.012,img=None,iscale=4.0,istr=.5):
    "moulded grain + rounded edges; img = our own drawn height picture (box projected)"
    n,l,b=_n(m); t=n.new('ShaderNodeTexCoord'); w=n.new('ShaderNodeBevel'); w.samples=4; w.inputs[0].default_value=edge; v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=scale; u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=strength; u.inputs['Distance'].default_value=.003; l.new(t.outputs['Object'],v.inputs[0]); l.new(v.outputs[0],u.inputs['Height']); l.new(w.outputs[0],u.inputs['Normal']); last=u
    if img:
        i=n.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(img,check_existing=True); i.image.colorspace_settings.name='Non-Color'; i.projection='BOX'; i.projection_blend=.25; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(iscale,)*3; l.new(t.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],i.inputs[0]); k=n.new('ShaderNodeBump'); k.inputs['Strength'].default_value=istr; k.inputs['Distance'].default_value=.006; l.new(i.outputs[0],k.inputs['Height']); l.new(u.outputs[0],k.inputs['Normal']); last=k
    l.new(last.outputs[0],b.inputs['Normal']); return m
def dustfilm(m,amt=.35,scale=4,col=(.45,.40,.34)):
    "thin patchy dust, thicker on what faces up"
    n,l,b=_n(m); out=next(x for x in n if x.type=='OUTPUT_MATERIAL'); d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*col,1); mx=n.new('ShaderNodeMixShader'); g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=scale; a.inputs['Detail'].default_value=9; s=n.new('ShaderNodeSeparateXYZ'); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY'; r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.28; r.inputs[2].default_value=.62; r.inputs[4].default_value=amt; l.new(t.outputs['Object'],a.inputs[0]); l.new(g.outputs['Normal'],s.inputs[0]); l.new(a.outputs[0],q.inputs[0]); l.new(s.outputs[2],q.inputs[1]); l.new(q.outputs[0],r.inputs[0]); l.new(r.outputs[0],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(d.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0]); return r.inputs[4]
def symbols(path,n=16,s=1024):
    "own drawn micro pattern: tiny triangle, ring, cross, square in a jittered grid (tileable)"
    if os.path.exists(path): return path
    from PIL import Image,ImageDraw,ImageFilter
    q=3; im=Image.new('L',(s*q,s*q),0); d=ImageDraw.Draw(im); R=random.Random(5); c=s*q/n
    for i in range(n):
        for j in range(n):
            x=(i+.5+(j%2)*.5)*c; y=(j+.5)*c; r=c*.34; k=R.randrange(4); w=int(c*.13); a=R.uniform(-.2,.2)
            for ox in(0,-s*q):
                X=x+ox; P=lambda A,rr=r:[(X+rr*math.cos(t+a),y+rr*math.sin(t+a)) for t in A]
                if k==0: p=P([math.pi/2+2*math.pi*u/3+math.pi for u in range(3)]); d.line(p+[p[0],p[1]],fill=255,width=w,joint='curve')
                elif k==1: d.ellipse([X-r*.9,y-r*.9,X+r*.9,y+r*.9],outline=255,width=w)
                elif k==2: p=P([math.pi/4+math.pi/2*u for u in range(4)]); d.line([p[0],p[2]],fill=255,width=w); d.line([p[1],p[3]],fill=255,width=w)
                else: p=P([math.pi/4+math.pi/2*u for u in range(4)]); d.line(p+[p[0],p[1]],fill=255,width=w,joint='curve')
    im.resize((s,s),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)).save(path); return path
def wood(name='desk3',a=(.17,.085,.042),b_=(.42,.235,.125),scale=1.0):
    m=new(name,b_,.38,0,.15); n,l,b=_n(m); t=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35*scale,4.2*scale,1); g=n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=1.6; g.inputs['Detail'].default_value=12; g.inputs['Roughness'].default_value=.66; g.inputs['Distortion'].default_value=.5; f=n.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=14; f.inputs['Detail'].default_value=6; r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.30; r.color_ramp.elements[1].position=.70; r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].color=(*b_,1); l.new(t.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],g.inputs[0]); l.new(mp.outputs[0],f.inputs[0]); mx=n.new('ShaderNodeMix'); mx.inputs[0].default_value=.35; l.new(g.outputs[0],mx.inputs[2]); l.new(f.outputs[0],mx.inputs[3]); l.new(mx.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.22; u.inputs['Distance'].default_value=.01; l.new(f.outputs[0],u.inputs['Height']); l.new(u.outputs[0],b.inputs['Normal']); h=n.new('ShaderNodeMapRange'); h.inputs[3].default_value=.30; h.inputs[4].default_value=.52; l.new(g.outputs[0],h.inputs[0]); l.new(h.outputs[0],b.inputs['Roughness']); return m
def desk(z=0,m=None,size=9,depth=5,y=0,th=.5):
    o=box('desk',(size,depth,th),(0,y,z-th/2),m or wood(),.05); return o
def scatter(obj_list,pts,name='sc',seed=1,s=(.6,1.4)):
    "thousands of copies of a few source objects (one mesh in memory each)"
    R=random.Random(seed); e=link(bpy.data.objects.new(name,None)); O=[]
    for p in pts: b=R.choice(obj_list); o=link(bpy.data.objects.new(name,b.data)); o.location=p; k=R.uniform(*s); o.scale=(k,k,k*R.uniform(.7,1.2)); o.rotation_euler=(R.uniform(0,6.3),R.uniform(0,6.3),R.uniform(0,6.3)); o.parent=e; O.append(o)
    return e,O
