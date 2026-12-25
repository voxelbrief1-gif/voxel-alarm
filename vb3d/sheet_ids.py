# python sheet_ids.py <dir> : check sheet (6 views incl. underside) of the glb files, and a light glb copy with 1k textures
import bpy, sys, math, os, glob
from mathutils import Vector
out = sys.argv[1]; R0 = []
for p in sorted(glob.glob(f'{out}/*.glb')):
    uid = os.path.basename(p)[:-4]; bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=p)
    except Exception as e: print('import fail', uid, e); continue
    sc = bpy.context.scene; ob = [o for o in sc.objects if o.type == 'MESH']; bpy.context.view_layer.update()
    for im in bpy.data.images:
        m = max(im.size) if im.size[0] else 0
        if m > 1024: im.scale(int(im.size[0]*1024/m), int(im.size[1]*1024/m))
    os.makedirs(f'{out}/light', exist_ok=True)
    try: bpy.ops.export_scene.gltf(filepath=f'{out}/light/{uid}.glb', export_format='GLB', export_image_format='JPEG', export_animations=False)
    except Exception as e: print('export fail', uid, e)
    P = [o.matrix_world @ Vector(c) for o in ob for c in o.bound_box]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo+hi)/2; R = (hi-lo).length/2
    print('MODEL', uid, 'size', [round(x,3) for x in hi-lo], 'meshes', len(ob), [(o.name[:24], len(o.data.polygons)) for o in ob][:16], 'light', os.path.getsize(f'{out}/light/{uid}.glb')//1000, 'kB')
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.3,.36,.45,1)
    for a,e in ((3,(.9,0,.6)),(2,(1.1,0,-1.8)),(2,(3.0,0,.3))):
        L = bpy.data.lights.new('s','SUN'); L.energy=a; l=bpy.data.objects.new('s',L); l.rotation_euler=e; sc.collection.objects.link(l)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = R*50+100; cam.clip_start = R/100
    sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.resolution_x=sc.render.resolution_y=400
    for i,(az,el) in enumerate(((35,25),(145,20),(-35,20),(-90,5),(20,-50),(180,-80))):
        a=math.radians(az-90); e=math.radians(el); d=Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)))
        co.location = c + d*R*2.7; co.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}/s_{uid}_{i}.png'; bpy.ops.render.render(write_still=True)
    R0.append(uid)
from PIL import Image, ImageDraw
for k in range(0, len(R0), 7):
    r=R0[k:k+7]; S=Image.new('RGB',(6*260,len(r)*275)); D=ImageDraw.Draw(S)
    for j,u in enumerate(r):
        for i in range(6): S.paste(Image.open(f'{out}/s_{u}_{i}.png').convert('RGB').resize((260,260)),(i*260,j*275+15))
        D.text((4,j*275+2),u,fill='white')
    S.save(f'{out}/light/SHEET_{r[0][:6]}.jpg',quality=82)
