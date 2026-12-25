from kitchen import *; import random
S,E_=math.sin,math.pi
def lerp(a,b,t): return a+(b-a)*t
def ease(a,b,f,f0,f1): return lerp(a,b,sm((f-f0)/(f1-f0)))
def back(t,s=1.9): t=max(0,min(1,t))-1; return t*t*((s+1)*t+s)+1        # overshoot
def out3(t): t=max(0,min(1,t)); return 1-(1-t)**3
def spring(t,fr=3.2,d=5.5): return 0 if t<=0 else math.exp(-d*t)*S(2*E_*fr*t)     # t in s, rings down
def linear():
    for a in D.actions:
        try: cs=a.fcurves
        except AttributeError: cs=[c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
        for c in cs:
            for k in c.keyframe_points: k.interpolation='CONSTANT' if 'hide' in c.data_path else 'LINEAR'
class Flea:
    """one flea; several official poses as swappable sheets under one empty"""
    def __init__(s,kinds,scale=1,seed=0):
        s.r=random.Random(seed); s.e=D.objects.new('fl',None); C.collection.objects.link(s.e); s.k={}
        for k in kinds: o=flea(k,scale); o.parent=s.e; s.k[k]=o
        s.flip=1; s.last=None; s.ph=s.r.random()
    def pose(s,f,p,rot=0,q=0,ear=0,earw=0,lean=0,leg=0,puff=0,kind=None,sc=1,yaw=0):
        key(s.e,f,p,(0,math.radians(rot),yaw),(sc*(1-.55*q)*s.flip,sc,sc*(1+q)))
        kind=kind or list(s.k)[0]
        for k,o in s.k.items():
            if k==kind:
                for n,v in (('ear',ear),('earw',earw),('lean',lean),('leg',leg),('puff',puff)): kv(o,n,v*(s.flip if n in('ear','lean') else 1),f)
            if s.last!=kind: hide(o,f,k!=kind)
        s.last=kind
    def show(s,f,on):
        for k,o in s.k.items(): hide(o,f,not(on and k==(s.last or list(s.k)[0])))
def hop(u,H,q=.22):
    """u in 0..1 over one hop: height, squash"""
    if u<.16: t=u/.16; return 0,-q*S(E_*t)
    if u>.90: t=(u-.90)/.10; return 0,-q*.7*S(E_*t*.5)
    t=(u-.16)/.74; return H*4*t*(1-t),q*.8*abs(1-2*t)*(1 if t<.95 else .3)
def hornet_idle(h,f,sway=0,horn=0,head=0,flare=0,flex=0,bob=0,lean=0):
    kv(h.cl,'sway',sway+.10*S(2*E_*f/60),f); kv(h.cl,'flare',flare,f); kv(h.hd,'horn',horn,f); kv(h.nd,'flex',flex,f)
    h.hd.rotation_euler=(0,math.radians(head),0); h.hd.keyframe_insert('rotation_euler',frame=f)
    h.body.rotation_euler=(0,math.radians(lean),0); h.body.scale=(1-.4*bob,1,1+bob); h.body.keyframe_insert('rotation_euler',frame=f); h.body.keyframe_insert('scale',frame=f)
def bulbs(n=9,y=1.5,z=.52,seed=4,col=(1,.55,.2),pw=9,xr=1.1):
    r=random.Random(seed); m=D.materials.new('bulb'); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); e=T.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=pw; o=T.nodes.new('ShaderNodeOutputMaterial'); T.links.new(e.outputs[0],o.inputs[0])
    for i in range(n):
        x=-xr+2*xr*(i+.5+r.uniform(-.25,.25))/n; bpy.ops.mesh.primitive_uv_sphere_add(radius=.011,segments=12,ring_count=8,location=(x,y+r.uniform(-.2,.2),z-.10*math.cos(x*2.2)+r.uniform(-.03,.03))); C.object.data.materials.append(m); C.object.visible_diffuse=False; C.object.visible_glossy=True
def blur(sh=.45): s=C.scene; s.render.use_motion_blur=True; s.render.motion_blur_shutter=sh; s.render.motion_blur_position='CENTER'
