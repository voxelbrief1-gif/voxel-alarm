# Licence-checked statue scans (CC BY / CC0 in Objaverse), thinned to 60k triangles, plus a check sheet.
import sys,json,gzip,urllib.request,urllib.parse,os,math
UA={'User-Agent':'Mozilla/5.0 render-check'}; get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=180).read(); out='out'; os.makedirs(out,exist_ok=True)
Q=[l.strip().split('=') for l in open(sys.argv[1]) if '=' in l]; HF='https://huggingface.co/datasets/allenai/objaverse/resolve/main/'; paths=json.loads(gzip.decompress(get(HF+'object-paths.json.gz'))); rows=[]; seen=set()
for tag,q in Q:
    F={}; u='https://api.sketchfab.com/v3/search?type=models&downloadable=true&count=24&q='+urllib.parse.quote(q)
    for _ in range(5):
        try: d=json.loads(get(u))
        except Exception as e: print('search',q,e); break
        for m in d.get('results',[]): F[m['uid']]=m
        u=d.get('next')
        if not u: break
    c=[m for m in F.values() if m['uid'] in paths and m['uid'] not in seen and (m.get('license') or {}).get('label') in ('CC Attribution','CC0 Public Domain')]; c.sort(key=lambda m:-m['likeCount']); print(tag,len(F),'in set',len(c)); k=0
    for m in c:
        if k>=4: break
        try: b=get(HF+paths[m['uid']])
        except Exception as e: print('dl',e); continue
        if len(b)>160e6: continue
        open(f"{out}/{m['uid']}.glb",'wb').write(b); seen.add(m['uid']); k+=1; rows.append(dict(tag=tag,uid=m['uid'],name=m['name'],lic=m['license']['label'],user=m['user']['username'],by=m['user'].get('displayName'),url=m['viewerUrl'],faces=m['faceCount'])); print(tag,m['uid'],m['name'][:60],'|',m['license']['label'],'|',m['user']['username'],m['faceCount'])
import bpy,numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw
good=[]
for r in rows:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{out}/{r['uid']}.glb"); sc=bpy.context.scene; ob=[o for o in sc.objects if o.type=='MESH']; bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
        for o in ob: o.select_set(True)
        bpy.context.view_layer.objects.active=ob[0]
        if len(ob)>1: bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); n=len(o.data.polygons)
        if n>60000: m=o.modifiers.new('d','DECIMATE'); m.ratio=60000/n; bpy.ops.object.modifier_apply(modifier='d')
        me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); np.savez_compressed(f"{out}/st_{r['uid']}.npz",v=v,t=t.reshape(-1,3)); lo,hi=v.min(0),v.max(0); c=Vector((lo+hi)/2); R=float(np.linalg.norm(hi-lo))/2; r['size']=[float(x) for x in hi-lo]; r['src']=n
        for p in o.data.polygons: p.use_smooth=True
        ma=bpy.data.materials.new('m'); ma.use_nodes=True; o.data.materials.clear(); o.data.materials.append(ma); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.35,.45,1)
        L=bpy.data.lights.new('s','SUN'); L.energy=3.5; l=bpy.data.objects.new('s',L); l.rotation_euler=(.8,0,.7); sc.collection.objects.link(l); ca=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',ca); sc.collection.objects.link(co); sc.camera=co; ca.clip_end=R*50+100; ca.clip_start=R/100; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.render.resolution_x=sc.render.resolution_y=360
        for i,az in enumerate((0,90,180,270)): a=math.radians(az-90); d=Vector((math.cos(a),math.sin(a),.15)).normalized(); co.location=c+d*R*3; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f"{out}/s_{r['uid']}_{i}.png"; bpy.ops.render.render(write_still=True)
        good.append(r)
    except Exception as e: print('FAIL',r['uid'],e)
json.dump(good,open(f'{out}/statues.json','w'),indent=1); n=9
for k in range(0,len(good),n):
    g=good[k:k+n]; S=Image.new('RGB',(4*230,len(g)*250)); D=ImageDraw.Draw(S)
    for j,r in enumerate(g):
        for i in range(4): S.paste(Image.open(f"{out}/s_{r['uid']}_{i}.png").convert('RGB').resize((230,230)),(i*230,j*250+20))
        D.text((4,j*250+4),f"{r['tag']} {r['uid'][:8]} {r['name'][:60]} | {r['lic']} | {r['user']} | {r['src']}",fill='white')
    S.save(f'{out}/SHEET_{k//n}.jpg',quality=85)
