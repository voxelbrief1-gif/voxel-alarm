import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/user/dl/con/CarConcept.glb'); bpy.context.view_layer.update()
for o in bpy.data.objects:
    if 'heel' in o.name or 'Mesh_' in o.name or o.type=='EMPTY': print(o.name,o.type,o.parent and o.parent.name,[round(x,2) for x in o.matrix_world.translation],[round(x,2) for x in o.matrix_world.to_euler()],[round(x,3) for x in o.dimensions])
