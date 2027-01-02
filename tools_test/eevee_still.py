import bpy, time, sys
t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=False)
s=bpy.context.scene
eng=[e for e in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE') if e in {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items}][0]
s.render.engine=eng; s.render.resolution_x=540; s.render.resolution_y=960; s.render.resolution_percentage=100
try: s.eevee.taa_render_samples=16
except Exception: pass
s.render.filepath='/tmp/eevee_test.png'
bpy.ops.render.render(write_still=True)
print("EEVEE_RESULT engine=%s secs=%.1f"%(eng,time.time()-t))
