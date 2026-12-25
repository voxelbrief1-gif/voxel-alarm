from chars import *
def pulp():
    if 'pulp' in D.materials: return D.materials['pulp']
    m=D.materials.new('pulp'); m.use_nodes=True; T=m.node_tree; N=T.nodes; K=T.links; p=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=900; a.inputs['Detail'].default_value=6; b=N.new('ShaderNodeTexNoise'); b.inputs['Scale'].default_value=60; b.inputs['Detail'].default_value=5
    for q in(a,b): K.new(tc.outputs['Object'],q.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.30; r.color_ramp.elements[0].color=(.17,.185,.205,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(.255,.275,.30,1); K.new(b.outputs[0],r.inputs[0])
    v=N.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=420; v.inputs['Detail'].default_value=2; K.new(tc.outputs['Object'],v.inputs['Vector']); r2=N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.60; r2.color_ramp.elements[0].color=(1,1,1,1); r2.color_ramp.elements[1].position=.70; r2.color_ramp.elements[1].color=(.55,.56,.60,1); K.new(v.outputs[0],r2.inputs[0]); mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; K.new(r.outputs[0],mu.inputs[6]); K.new(r2.outputs[0],mu.inputs[7]); K.new(mu.outputs[2],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.95; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.0012; K.new(a.outputs[0],bu.inputs['Height']); K.new(bu.outputs[0],p.inputs['Normal']); return m
PI=.047; NX,NY=4,3; TH=.026
def cell(i,j): return ((i-(NX-1)/2)*PI,(j-(NY-1)/2)*PI)
lerp_=lambda a,b,t: a+(b-a)*t
def trayz(x,y):
    """12-egg carton: round flat-bottomed cups, low saddles, tall blunt posts between the cups"""
    hx,hy=NX*PI/2,NY*PI/2; e=min(hx-abs(x),hy-abs(y)); i=min(NX-1,max(0,int((x+hx)/PI))); j=min(NY-1,max(0,int((y+hy)/PI))); cx,cy=cell(i,j); h=PI/2; dx,dy=abs(x-cx)/h,abs(y-cy)/h; d=math.hypot(dx,dy)
    z=.004+.0140*sm((d-.60)/.34)                          # cup wall up to the saddle
    k=math.hypot(1-min(1,dx),1-min(1,dy)); inner=(abs(x)<hx-PI*.45 and abs(y)<hy-PI*.45)
    if inner: z+=.0205*sm((.60-k)/.44)                    # tall posts between four cups
    out=max(abs(x)-(hx-PI/2),abs(y)-(hy-PI/2))            # beyond the outer row of cup centres: scalloped side walls
    if out>0:
        w=sm(out/(PI*.30)); z=lerp_(z,.0012+(z-.0012)*(1-sm((d-1.07)/.17)),w)
    return z
def tray(loc=(0,0,0),rot=0):
    st=.0014; hx,hy=NX*PI/2+.0155,NY*PI/2+.0155; nx,ny=int(2*hx/st),int(2*hy/st); V=[];F=[]
    for j in range(ny+1):
        for i in range(nx+1): x,y=-hx+2*hx*i/nx,-hy+2*hy*j/ny; V.append((x,y,trayz(x,y)))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    F=[q for q in F if max(V[i][2] for i in q)>.00122]   # no flat skirt on the counter
    me=D.meshes.new('tray'); me.from_pydata(V,[],F); me.materials.append(pulp()); [setattr(p,'use_smooth',True) for p in me.polygons]; o=D.objects.new('tray',me); C.collection.objects.link(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.0018; o.location=loc; o.rotation_euler[2]=rot; return o
def counter(top='kitchen_wood',sc=1.6,rough=.8,size=(2.4,.75),y=.12,tint=(1,1,1)):
    m=texmat(top,sc,rough,tint); return box((size[0],size[1],.04),(0,y,-.02),m,.004)
def night(rot=0,key=9,rim=7,warm=(1,.62,.30),cool=(.35,.58,1.0),bgs=.35,amb=.10,kpos=(-.5,-.35,.75),rpos=(.65,.5,.55)):
    world('brown_photostudio_02_2k.hdr',amb,0,(.45,.65,1.0),'blinds_tm.jpg',bgs,(.16,.42,1.25),.55)
    for n in C.scene.world.node_tree.nodes:
        if n.type=='MAPPING': n.inputs['Rotation'].default_value[2]=rot
    a=area(kpos,(0,0,.04),.28,key,warm); b=area(rpos,(0,0,.05),.22,rim,cool); return a,b

def egg(loc,rot=(0,0,0),col=(.72,.42,.26),R_=.0215):
    k='egg%.2f'%col[0]
    if k in D.materials: m=D.materials[k]
    else:
        m=D.materials.new(k); m.use_nodes=True; T=m.node_tree; N=T.nodes; K=T.links; p=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=260; n.inputs['Detail'].default_value=3; K.new(tc.outputs['Object'],n.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.28; r.color_ramp.elements[0].color=(col[0]*.55,col[1]*.45,col[2]*.4,1); r.color_ramp.elements[1].position=.42; r.color_ramp.elements[1].color=(*col,1); K.new(n.outputs[0],r.inputs[0]); K.new(r.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; p.inputs['Subsurface Weight'].default_value=.12; p.inputs['Subsurface Radius'].default_value=(.004,.002,.001)
        b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.08; b.inputs['Distance'].default_value=.0005; K.new(n.outputs[0],b.inputs['Height']); K.new(b.outputs[0],p.inputs['Normal'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R_,segments=48,ring_count=32,location=loc,rotation=rot); o=C.object
    for v in o.data.vertices: t=v.co.z/R_; v.co.z*=1.32; q=1-.13*t; v.co.x*=q; v.co.y*=q
    for p_ in o.data.polygons: p_.use_smooth=True
    o.data.materials.append(m); return o
