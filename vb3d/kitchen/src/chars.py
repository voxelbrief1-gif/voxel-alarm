from lib import *
import zlib
def cmat(img,emit=.42,rough=.75,puff=.9):
    k='c_'+img
    if k in D.materials: return D.materials[k]
    m=D.materials.new(k); m.use_nodes=True; T=m.node_tree; N=T.nodes; K=T.links; N.clear()
    t=N.new('ShaderNodeTexImage'); t.image=D.images.load(f'{R}/art/{img}.png',check_existing=True); t.interpolation='Cubic'; t.extension='CLIP'
    d=N.new('ShaderNodeBsdfDiffuse'); tr=N.new('ShaderNodeBsdfTranslucent'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.3
    nf=f'{R}/art/n_{img}.png'
    if os.path.exists(nf):
        ni=N.new('ShaderNodeTexImage'); ni.image=D.images.load(nf,check_existing=True); ni.image.colorspace_settings.name='Non-Color'; nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=puff; K.new(ni.outputs[0],nm.inputs[1]); K.new(nm.outputs[0],d.inputs['Normal'])
    em=N.new('ShaderNodeEmission'); em.inputs[1].default_value=emit; ad=N.new('ShaderNodeAddShader'); tp=N.new('ShaderNodeBsdfTransparent'); o=N.new('ShaderNodeOutputMaterial'); al=N.new('ShaderNodeMixShader')
    for q in (d.inputs[0],tr.inputs[0],em.inputs[0]): K.new(t.outputs[0],q)
    K.new(d.outputs[0],mx.inputs[1]); K.new(tr.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],ad.inputs[0]); K.new(em.outputs[0],ad.inputs[1])
    K.new(t.outputs[1],al.inputs[0]); K.new(tp.outputs[0],al.inputs[1]); K.new(ad.outputs[0],al.inputs[2]); K.new(al.outputs[0],o.inputs[0]); return m
MESH={}
def sheet(img,piv,s,keys={},n=(26,26),name=None,emit=.42):
    """image plane in XZ, origin = pivot pixel, s = metres per pixel; keys: name -> f(u,v) -> (du,dw) in plane units of the image height"""
    k=(img,tuple(piv),s,tuple(keys))
    if k in MESH: me=MESH[k]
    else:
        im=D.images.load(f'{R}/art/{img}.png',check_existing=True); W,H=im.size; nx,nz=n; V=[];F=[];U=[]
        for j in range(nz+1):
            for i in range(nx+1): u,v=i/nx,j/nz; V.append(((u*W-piv[0])*s,0,(v*H-(H-piv[1]))*s)); U.append((u,v))
        for j in range(nz):
            for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
        me=D.meshes.new(img); me.from_pydata(V,[],F); uv=me.uv_layers.new()
        for l in me.loops: uv.data[l.index].uv=U[l.vertex_index]
        for p in me.polygons: p.use_smooth=True
        me.materials.append(cmat(img,emit)); MESH[k]=me; me['H']=H*s
        me['uv']=[c for q in U for c in q]
    if keys: me=me.copy()
    o=D.objects.new(name or img,me); C.collection.objects.link(o)
    if keys:
        o.shape_key_add(name='B',from_mix=False); uvs=me['uv']; H=me['H']
        for kn,f in keys.items():
            q=o.shape_key_add(name=kn,from_mix=False); q.value=0; q.slider_min=-5; q.slider_max=5
            for i,vv in enumerate(q.data): du,dw=f(uvs[2*i],uvs[2*i+1]); vv.co.x+=du*H; vv.co.z+=dw*H
    return o
def kv(o,name,val,f): kb=o.data.shape_keys.key_blocks[name]; kb.value=val; kb.keyframe_insert('value',frame=f)
def key(o,f,loc=None,rot=None,scl=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=f)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=f)
    if scl is not None: o.scale=scl; o.keyframe_insert('scale',frame=f)
def hide(o,f,h):
    for x in [o]+list(o.children_recursive): x.hide_render=h; x.keyframe_insert('hide_render',frame=f)
sm=lambda x: max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
# ---- fleas: ears lag, body leans, legs kick
FL={'yawn':((357,900),.235),'sing':((301,590),.17),'big':((452,960),.24),'roll':((422,905),.33)}
def flea(kind,scale=1.0,name=None):
    piv,ear=FL[kind]; e0=1-ear; sp={'yawn':.38,'sing':.5,'big':.52,'roll':.60}[kind]
    ks={'ear':lambda u,v:(.35*max(0,(v-e0)/ear)**1.6*ear,-.12*max(0,(v-e0)/ear)**2*ear*abs(u-sp)),
        'earw':lambda u,v:(.45*math.tanh((u-sp)*28)*max(0,(v-e0)/ear)**1.5*ear,-.35*max(0,(v-e0)/ear)**2*ear),
        'lean':lambda u,v:(.25*v**1.4,0),'leg':lambda u,v:(.10*max(0,1-v/.2)*math.sin(u*9),.05*max(0,1-v/.2)*math.cos(u*11)),
        'puff':lambda u,v:((u-.5)*.22*math.sin(math.pi*min(1,v/e0)) if v<e0 else 0,.05*v)}
    return sheet('p_f_'+kind,piv,5.6e-5*scale,ks,name=name or 'flea_'+kind)
class Hornet:
    def __init__(s,h=1.0):
        k=5.4e-5*h; s.k=k; s.root=D.objects.new('hornet',None); C.collection.objects.link(s.root); s.body=D.objects.new('hbody',None); C.collection.objects.link(s.body); s.body.parent=s.root
        s.hip=150*k; s.neck=(150+545)*k
        s.cl=sheet('p_cloak',(245+9,77+9),k*.86,{'sway':lambda u,v:(.30*(1-v)**1.6,.04*(1-v)**2),'flare':lambda u,v:((u-.42)*.5*(1-v)**1.3,.10*(1-v)*abs(u-.42)*2)},name='h_cloak'); s.cl.parent=s.body; s.cl.location=(0,0,s.neck)
        s.hd=sheet('p_head',(300,850),k*.92,{'horn':lambda u,v:(.10*max(0,v-.35)**2/.42,0)},name='h_head'); s.hd.parent=s.body; s.hd.location=(-20*k,-.0012,s.neck-20*k)
        s.nd=sheet('p_needle',(91,560),k*.92,{'flex':lambda u,v:(.05*(1-v)**2,0)},name='h_needle'); s.nd.parent=s.body
        s.lg=[]
        for i,x in enumerate((-55,60)):
            l=sheet('p_leg',(32,40),k*.95,name=f'h_leg{i}'); l.parent=s.body; l.location=(x*k,.0008,470*k); s.lg.append(l)
        s.needle(215,500,34,.0015)
    def needle(s,x,z,deg,y=.0015): s.nd.location=(x*s.k,y,z*s.k); s.nd.rotation_euler=(0,math.radians(deg),0)
