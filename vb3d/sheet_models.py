import bpy, sys, json, math, os
from mathutils import Vector
out = sys.argv[1]; ms = json.load(open(f'{out}/models.json'))
for r in ms:
    uid = r[2]; bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=f'{out}/{uid}.glb')
    except Exception as e: print('import fail', uid, e); continue
    sc = bpy.context.scene; ob = [o for o in sc.objects if o.type == 'MESH']
    bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in ob for c in o.bound_box]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo+hi)/2; R = (hi-lo).length/2
    print('MODEL', uid, r[3], r[7], 'size', [round(x,3) for x in hi-lo], 'meshes', len(ob), [ (o.name[:24], len(o.data.polygons)) for o in ob][:24])
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.25,.35,.5,1)
    for a,e in ((3,(.9,0,.6)),(2,(1.1,0,-1.8))):
        L = bpy.data.lights.new('s','SUN'); L.energy=a; lo_=bpy.data.objects.new('s',L); lo_.rotation_euler=e; sc.collection.objects.link(lo_)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = R*50+100; cam.clip_start = R/100
    sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x=480; sc.render.resolution_y=480
    for i,(az,el) in enumerate(((35,20),(145,20),(-35,15),(-90,5),(90,5))):
        a=math.radians(az-90); e=math.radians(el); d=Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)))
        co.location = c + d*R*3.0; co.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}/s_{uid}_{i}.png'; bpy.ops.render.render(write_still=True)
from PIL import Image, ImageDraw
rows=[r for r in ms if os.path.exists(f'{out}/s_{r[2]}_0.png')]
S=Image.new('RGB',(5*300,len(rows)*320)); D=ImageDraw.Draw(S)
for j,r in enumerate(rows):
    for i in range(5): S.paste(Image.open(f'{out}/s_{r[2]}_{i}.png').convert('RGB').resize((300,300)),(i*300,j*320+20))
    D.text((4,j*320+4),f'{r[2][:8]} {r[3]} | {r[4]} | {r[5]} faces | {r[7]}',fill='white')
S.save(f'{out}/SHEET.jpg',quality=85)
