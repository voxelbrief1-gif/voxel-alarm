# Blender Cycles on a free Kaggle GPU: same small test scene on CPU, CUDA, OPTIX. Prints seconds per frame.
import subprocess,sys,os,time
if '--in' not in sys.argv:
    L=open('/kaggle/working/summary.txt','w') if os.path.isdir('/kaggle/working') else open('summary.txt','w')
    def sh(c): r=subprocess.run(c,shell=True,capture_output=True,text=True); L.write('$ '+c[:120]+'\n'+(r.stdout+r.stderr)[-3500:]+'\n'); L.flush(); return r
    t=time.time(); sh('nvidia-smi; python --version; nproc; free -g | head -2')
    sh('pip -q install uv; uv venv -q --python 3.13 /tmp/v; uv pip install -q --python /tmp/v/bin/python bpy==5.3.1 pillow'); sh('(apt-get -qq update; apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1) 2>&1 | tail -3')
    L.write('setup %.0fs\n'%(time.time()-t)); me=os.path.abspath(__file__) if '__file__' in globals() else sys.argv[0]
    for d in ('OPTIX','CUDA','CPU'): sh(f'/tmp/v/bin/python "{me}" --in {d} 2>&1 | grep -E "R:|Error|error|Fail" | tail -8')
    L.close(); print(open(L.name).read()); sys.exit()
import bpy,random,math
D=sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
s.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; c=s.cycles
if D!='CPU':
    p.compute_device_type=D; p.get_devices(); [setattr(x,'use',x.type==D) for x in p.devices]; print('R: devices',[(x.name,x.type) for x in p.devices if x.use]); c.device='GPU'
R=random.Random(1)
def mt(n,col,ro,me=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me; t=m.node_tree.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=300; u=m.node_tree.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.1; m.node_tree.links.new(t.outputs[0],u.inputs['Height']); m.node_tree.links.new(u.outputs[0],b.inputs['Normal']); return m
M=[mt('a',(.8,.8,.82),.4),mt('b',(.02,.02,.02),.2),mt('c',(.7,.7,.7),.25,1)]
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(M[1])
for i in range(9):
    bpy.ops.mesh.primitive_monkey_add(location=((i%3-1)*2.4,(i//3-1)*2.4,1)); o=bpy.context.object; o.modifiers.new('s','SUBSURF').render_levels=4; o.modifiers[0].levels=4; o.data.materials.append(M[i%3])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.02,location=(0,0,-5)); g=bpy.context.object.data; g.materials.append(M[0])
for i in range(6000): o=bpy.data.objects.new('d',g); s.collection.objects.link(o); o.location=(R.gauss(0,2.5),R.gauss(0,2.5),abs(R.gauss(0,1)))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.8,1)
for l,e in (((4,-5,6),900),((-5,3,4),500)): bpy.ops.object.light_add(type='AREA',location=l); q=bpy.context.object; q.data.size=3; q.data.energy=e; q.rotation_euler=(-__import__('mathutils').Vector(l)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-11,5),rotation=(1.17,0,0)); s.camera=bpy.context.object; s.render.resolution_x=1080; s.render.resolution_y=1920; s.render.use_persistent_data=True; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
try: c.denoising_use_gpu=D!='CPU'
except Exception as e: print('R:',e)
for spp in ((64,64,128,256) if D!='CPU' else (24,24,64)):
    c.samples=spp; c.use_adaptive_sampling=False; s.camera.location.x+=.02; s.render.filepath=f'/tmp/{D}_{spp}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('R:',D,spp,'spp %.1fs'%(time.time()-t),flush=True)
