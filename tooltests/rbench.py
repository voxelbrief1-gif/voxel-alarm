# generic Cycles speed test: same scene on every free runner type (own scene, no kit files)
import os,sys,time,math,random
import bpy
dev=sys.argv[-1] if sys.argv[-1] in('CPU','METAL') else 'CPU'
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; random.seed(1)
def mat(c,r,m=0):
    x=bpy.data.materials.new('m'); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value=(*c,1); b['Roughness'].default_value=r; b['Metallic'].default_value=m
    n=x.node_tree.nodes; t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=40; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.15; x.node_tree.links.new(t.outputs[0],bp.inputs['Height']); x.node_tree.links.new(bp.outputs[0],n['Principled BSDF'].inputs['Normal']); return x
M=[mat((.8,.8,.82),.35),mat((.05,.05,.06),.2),mat((.6,.35,.2),.5),mat((.9,.9,.9),.15,1)]
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(M[2])
for i in range(120):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.25+.2*random.random(),location=(random.uniform(-3,3),random.uniform(-3,3),.35)); o=bpy.context.object; o.data.materials.append(M[i%4]); bpy.ops.object.shade_smooth()
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.4,.45,.5,1)
L=bpy.data.lights.new('k','AREA'); L.size=3; L.energy=600; o=bpy.data.objects.new('k',L); s.collection.objects.link(o); o.location=(3,-3,5); o.rotation_euler=(.7,.4,.7)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.location=(0,-8,4.5); c.rotation_euler=(1.1,0,0)
r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=540,960; s.cycles.samples=32; s.cycles.use_adaptive_sampling=False; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; r.use_persistent_data=True
if dev!='CPU':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=dev; p.get_devices(); print('DEVICES',[(d.name,d.type) for d in p.devices]); [setattr(d,'use',d.type==dev) for d in p.devices]; s.cycles.device='GPU'
print('RESULT',sys.platform,os.cpu_count(),'cores',dev,flush=True)
for k in range(3):
    r.filepath=os.path.abspath('b%s%d.png'%(dev,k)); c.location.x=.05*k; t=time.time(); bpy.ops.render.render(write_still=True); print('RESULT',dev,'frame',k,round(time.time()-t,1),'s',flush=True)
