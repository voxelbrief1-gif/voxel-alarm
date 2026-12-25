import bpy,sys
from mathutils import Vector
for f in ('toy/ToyCar.glb','con/CarConcept.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/user/dl/'+f); print('==',f); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type=='MESH':
            P=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=[round(min(p[i] for p in P),3) for i in range(3)]; hi=[round(max(p[i] for p in P),3) for i in range(3)]
            print(o.name,len(o.data.polygons),lo,hi,[m.name for m in o.data.materials])
