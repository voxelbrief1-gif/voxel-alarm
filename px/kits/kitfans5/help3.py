# small helpers from guts.py and pad.py (no extra packages needed)
import bpy,math,os; from parts import *; from mathutils import Vector,Matrix; pi=math.pi
def E(name='E',loc=(0,0,0),rot=(0,0,0),par=None): e=link(bpy.data.objects.new(name,None)); e.location=loc; e.rotation_euler=rot; e.parent=par; return e
def par(o,e): o.parent=e; return o
def tube(Q,r,m,parent=None,cyc=False):
    c=bpy.data.curves.new('tube','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; c.resolution_u=10; s=c.splines.new('BEZIER'); s.bezier_points.add(len(Q)-1); s.use_cyclic_u=cyc
    for b,p in zip(s.bezier_points,Q): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    c.materials.append(m); o=link(bpy.data.objects.new('tube',c)); o.parent=parent; return o
def torus(R,r,m,loc=(0,0,0),rot=(0,0,0),n=96,k=12,parent=None):
    V=[((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b)) for a in[2*pi*i/n for i in range(n)] for b in[2*pi*j/k for j in range(k)]]; F=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]
    o=mesh('tor',V,F,m,True); o.location=loc; o.rotation_euler=rot; o.parent=parent; return o
def cv(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=link(bpy.data.objects.new(o.name,me)); n.matrix_world=o.matrix_world; bpy.data.objects.remove(o); return n
def text3(t,size,loc,m,ex=.004,rot=(0,0,0),font='Inter-Black.otf',al='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=size; c.extrude=ex; c.align_x=al; c.align_y='CENTER'; c.font=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts',font),check_existing=True); o=link(bpy.data.objects.new('t',c)); c.materials.append(m); o.location=loc; o.rotation_euler=rot; return o
