import bpy, math, os, sys, numpy as np
from mathutils import Vector, Matrix, Euler
R=os.path.dirname(os.path.abspath(__file__)); D=bpy.data; C=bpy.context
def reset(w=1080,h=1920,samples=48,scale=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=C.scene
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=0.03
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=24
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    s.render.resolution_x=int(w*scale); s.render.resolution_y=int(h*scale); s.render.fps=30; s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='PNG'
    return s
def model(n,loc=(0,0,0),rot=0,scale=1,pick=None):
    b=set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{R}/a/models/{n}/{n}.gltf'); o=[x for x in D.objects if x not in b]
    e=D.objects.new('E_'+n,None); C.collection.objects.link(e)
    for x in o:
        if x.parent is None: x.parent=e
    if pick is not None:
        for x in list(o):
            if x.type=='MESH' and not any(p in x.name for p in pick): D.objects.remove(x); o.remove(x)
    e.location=loc; e.rotation_euler=(0,0,rot); e.scale=(scale,)*3; e['p']=1
    return e,[x for x in o if x.type=='MESH']
def bbox(obs):
    C.view_layer.update(); P=[x.matrix_world@Vector(c) for x in obs for c in x.bound_box]
    return Vector([min(p[i] for p in P) for i in range(3)]),Vector([max(p[i] for p in P) for i in range(3)])
def world(hdr,strength=1,rot=0,tint=(1,1,1),bg=None,bgs=1,bgt=(1,1,1),sat=1):
    w=D.worlds.new('w'); C.scene.world=w; w.use_nodes=True; T=w.node_tree; N=T.nodes; K=T.links; N.clear()
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=rot; K.new(tc.outputs['Generated'],mp.inputs['Vector'])
    def br(f,st,ti):
        e=N.new('ShaderNodeTexEnvironment'); e.image=D.images.load(f'{R}/a/hdri/{f}'); K.new(mp.outputs[0],e.inputs[0]); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; K.new(e.outputs[0],hs.inputs['Color'])
        m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type='MULTIPLY'; m.inputs[0].default_value=1; K.new(hs.outputs[0],m.inputs[6]); m.inputs[7].default_value=(*ti,1)
        b=N.new('ShaderNodeBackground'); K.new(m.outputs[2],b.inputs[0]); b.inputs[1].default_value=st; return b
    a=br(hdr,strength,tint); o=N.new('ShaderNodeOutputWorld')
    if bg:
        b=br(bg,bgs,bgt); lp=N.new('ShaderNodeLightPath'); x=N.new('ShaderNodeMixShader'); K.new(lp.outputs['Is Camera Ray'],x.inputs[0]); K.new(a.outputs[0],x.inputs[1]); K.new(b.outputs[0],x.inputs[2]); K.new(x.outputs[0],o.inputs[0])
    else: K.new(a.outputs[0],o.inputs[0])
def area(loc,target,size,power,color=(1,1,1),spread=180):
    l=D.lights.new('L','AREA'); l.size=size; l.energy=power; l.color=color; l.spread=math.radians(spread); o=D.objects.new('L',l); C.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,target,lens=50,fstop=2.8,focus=None):
    c=D.cameras.new('cam'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=D.objects.new('cam',c); C.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.scene.camera=o; c.clip_start=0.005
    c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus if focus else (Vector(target)-Vector(loc)).length; return o
def texmat(n,scale=1,rough=1,tint=(1,1,1),bump=1):
    m=D.materials.new(n); m.use_nodes=True; T=m.node_tree; N=T.nodes; K=T.links; p=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; K.new(tc.outputs['Object'],mp.inputs[0])
    def im(k,nc):
        t=N.new('ShaderNodeTexImage'); t.image=D.images.load(f'{R}/a/tex/{n}_{k}.jpg'); t.projection='BOX'; t.projection_blend=.1; K.new(mp.outputs[0],t.inputs[0])
        if nc: t.image.colorspace_settings.name='Non-Color'
        return t
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); K.new(im('Diffuse',0).outputs[0],x.inputs[6]); K.new(x.outputs[2],p.inputs['Base Color'])
    q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=rough; K.new(im('Rough',1).outputs[0],q.inputs[0]); K.new(q.outputs[0],p.inputs['Roughness'])
    nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=bump; K.new(im('nor_gl',1).outputs[0],nm.inputs[1]); K.new(nm.outputs[0],p.inputs['Normal']); return m
def box(size,loc,mat,bevel=.003):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=C.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; o.data.materials.append(mat); return o
def render(f): C.scene.render.filepath=f; bpy.ops.render.render(write_still=True)
