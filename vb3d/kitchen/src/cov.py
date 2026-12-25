import sys
from anim import *
import chars,cars,sc_df,stage
s=reset(1080,1920,int(sys.argv[2]),float(sys.argv[1])); sc_df.build(0); linear()
D.objects.remove(C.scene.camera); f=62
c=camera((-.050,-.375,.165),(-.0025,-.010,.027),36.3,9,.3); C.scene.camera=c
c.data.dof.focus_distance=(Vector((0,-.10,.03))-c.location).length
s.frame_set(f); s.render.use_motion_blur=False; render(R+'/'+sys.argv[3])
