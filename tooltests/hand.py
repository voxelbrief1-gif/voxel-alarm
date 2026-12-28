import bpy,sys,glob,math
bpy.ops.wm.read_factory_settings(use_empty=True)
f=sorted(glob.glob('hb/**/*.blend',recursive=True)); print('RESULT files',f)
from mathutils import Vector
names=[]
for p in f:
    with bpy.data.libraries.load(p,link=False) as (a,b): names=[n for n in a.objects]; print('RESULT objects',names); b.objects=[n for n in names if 'hand' in n.lower() and 'real' in n.lower()] or [n for n in names if 'hand' in n.lower()]
    for o in b.objects:
        if o and o.type=='MESH': print('RESULT mesh',o.name,len(o.data.vertices),[round(x,3) for x in o.dimensions],[m.type for m in o.modifiers],[m.name for m in o.data.materials if m],'uv',len(o.data.uv_layers))
H=[o for o in bpy.data.objects if o.type=='MESH' and 'hand' in o.name.lower()]
o=sorted(H,key=lambda o:('real' not in o.name.lower(),-len(o.data.vertices)))[0]; s=bpy.context.scene; s.collection.objects.link(o); o.parent=None; o.hide_render=False
for m in o.modifiers: 
    if m.type=='MULTIRES': m.render_levels=m.total_levels
    if m.type=='SUBSURF': m.render_levels=2
bpy.context.view_layer.update(); bb=[o.matrix_world@Vector(c) for c in o.bound_box]; c=sum(bb,Vector())/8; R=max((b-c).length for b in bb)
m=bpy.data.materials.new('skin'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF'].inputs; b['Base Color'].default_value=(.62,.36,.26,1); b['Roughness'].default_value=.42; b['Subsurface Weight'].default_value=.25; b['Subsurface Radius'].default_value=(1,.35,.2); b['Subsurface Scale'].default_value=R*.03
t=n.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value=90/R; tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],t.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=R*.004; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b['Normal']); o.data.materials.clear(); o.data.materials.append(m)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
def L(d,e,sz):
    k=bpy.data.lights.new('k','AREA'); k.size=R*sz; k.energy=e*R*R; q=bpy.data.objects.new('k',k); s.collection.objects.link(q); q.location=c+Vector(d)*R; q.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
L((-3,-2,4),260,2); L((4,1,1.5),90,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.lens=70; r=s.render; r.engine='CYCLES'; r.resolution_x=600; r.resolution_y=600; s.cycles.samples=64; s.cycles.use_denoising=True; s.view_settings.view_transform='AgX'; r.image_settings.file_format='JPEG'
for i,d in enumerate(((.3,-5,1.2),(.5,1.5,5),(0,-1.5,-5))):
    cam.location=c+Vector(d)*R*.95; cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler(); r.filepath='//hand%d.jpg'%i if 0 else __import__('os').path.abspath('hand%d.jpg'%i); bpy.ops.render.render(write_still=True)
print('RESULT used',o.name)
