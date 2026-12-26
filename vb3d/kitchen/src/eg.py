"""Fortnite kitchen Short: our own eggs, cracker walls, waffle floors, hotel tower, frying pan. No game art."""
from kn import *
from cars import _join
def setx():
    neon((.42,.10,1),(.05,.62,1),8,7); box((4,7,.04),(0,0,-.02),texmat('kitchen_wood',1.6,.8,(1,.70,.42)),.004); world('kiara_interior_2k.hdr',.34,1.2,(1,.95,.98)); C.scene.view_settings.look='AgX - Punchy'; C.scene.view_settings.exposure=.50
def back2(y=1.0):
    box((14,.04,14),(0,y+.55,6.9),texmat('interior_tiles',2.2,.6,(.22,.56,1)),.002); model('vintage_microwave',(.34,y+.22,0),-.12,.8); model('vintage_electric_kettle',(-.14,y+.12,0),.7,.9); model('brass_pot_01',(-.42,y+.18,0),.4,1.0); model('jug_01',(-.66,y+.25,0),.6,1.0); model('potted_plant_04',(.78,y+.25,0),.2,1.1); bulbs(n=11,y=y+.30,z=.62,seed=5,pw=9,xr=1.0,col=(1,.75,.4))
    box((1.7,.012,.014),(0,y+.50,.50),D.materials['neon'],.004); box((1.7,.012,.014),(0,y+.50,.555),D.materials['neon2'],.004)
def day(c=(0,0,0),k=1): return glow4(c,k,(1,.90,.74),(.62,.22,1),(.16,.62,1),(1,.92,.80))
def shell(n,c):
    if n in D.materials: return D.materials[n]
    m=mat(n,c,.38,0,.15,0,None,.18); T=m.node_tree; N=T.nodes; K=T.links; tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=420; K.new(tc.outputs['Object'],a.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.07; b.inputs['Distance'].default_value=.0005; K.new(a.outputs[0],b.inputs['Height']); K.new(b.outputs[0],N['Principled BSDF'].inputs['Normal']); return m
EH=.056; ER=.0225
def esurf(a,z):
    """point on the shell, a = angle from -Y towards +X, z over the egg's own bottom"""
    t=z/EH*2-1; r=ER*math.sqrt(max(0,1-t*t))*(1-.13*t); return Vector((r*S(a),-r*math.cos(a),z))
def straw(p,L=.085,r=.0026):
    e=emp('straw',p); a,b=mat('strw',(.95,.95,.93),.35,0,.3),mat('strr',(.85,.04,.10),.35,0,.3); n=11
    for i in range(n): loft([((0,0,L*i/n),r,r),((0,0,L*(i+1)/n),r,r)],b if i%2 else a,e,16)
    return e
class Egg:
    """root e on the ground, facing -Y, 70 mm. enemy=True: brown shell, green beret"""
    def __init__(s,enemy=False,seed=0):
        sh=shell('shb',(.52,.24,.10)) if enemy else shell('shw',(.93,.88,.80)); dk=mat('edk',(.012,.012,.016),.35,0,.5); wh=mat('ewh',(.95,.95,.95),.18,0,.6); gl=mat('glv',(.95,.93,.90),.55); lm=mat('limb2',(.10,.16,.06),.6) if enemy else mat('limb',(.10,.13,.42),.6); bo=mat('boot2',(.12,.07,.04),.5) if enemy else mat('boot',(1,.45,.03),.45,0,.3)
        s.e=emp('egg'); s.b=emp('eb',s.e,(0,0,.013)); s.t=emp('et',s.b)
        o=lathe([(max(.0002,ER*math.sqrt(max(0,1-(2*i/28-1)**2))*(1-.13*(2*i/28-1))),EH*i/28) for i in range(29)],sh,s.t,56,sub=1); s.body=o
        s.eyes=[]; s.br=[]
        for sx in(-1,1):
            q=esurf(sx*.40,.0335); e=emp('ey',s.t,tuple(q*1.0),(0,0,sx*.30)); ball(.0074,(0,.0012,0),wh,e,(.92,.55,1.12)); pu=emp('pu',e,(0,-.0032,0)); ball(.0036,(0,0,0),dk,pu,(1,.5,1.1)); ball(.0011,(.0012,-.0015,.0015),mat('spec',(1,1,1),.3,0,0,2,(1,1,1)),pu); s.eyes.append((e,pu)); b=emp('bw',s.t,tuple(esurf(sx*.40,.0450)*1.05)); caps((-.0056,0,0),(.0056,0,0),.0013,mat('brow',(.10,.05,.02),.7),b,n=10); s.br.append(b)
        s.mo=emp('mo',s.t,tuple(esurf(0,.0205)*1.0)); ball(.0044,(0,.0008,0),dk,s.mo,(1.25,.45,1)); s.tg=ball(.0026,(0,-.0008,-.0018),mat('tong',(.75,.10,.12),.4),s.mo,(1.2,.4,.7))
        s.al=[]; s.lg=[]; s.hd=[]
        for sx in(1,-1):
            a=emp('arm',s.t,(sx*.0205,0,.0265)); caps((0,0,0),(0,0,-.0165),.0024,lm,a); h=emp('hand',a,(0,0,-.0185)); ball(.0046,(0,0,0),gl,h); s.al.append(a); s.hd.append(h)
            l=emp('leg',s.b,(sx*.0085,0,.004)); caps((0,0,0),(0,0,-.0110),.0027,lm,l); bx((.0088,.0145,.0062),(0,-.0024,-.0138),bo,l,.0026); s.lg.append(l)
        if enemy:
            be=emp('beret',s.t,(0,.0005,.0500),(-.16,.20,0)); g=mat('bere',(.035,.13,.040),.9); lathe([(.0002,.0095),(.008,.0092),(.0185,.0066),(.0205,.0036),(.0175,.0008),(.0148,-.0006),(.0145,-.0030)],g,be,40,cap=False,sub=1); caps((0,0,.0090),(.001,0,.0125),.0010,g,be,n=8); torus(.0147,.0012,mat('bband',(.02,.02,.02),.6),be,(0,0,-.0030))
        else:
            hb=mat('hband',(1,.62,.02),.7); r=[esurf(a*TAU/48,.0470)*1.0 for a in range(48)]; V=[tuple(Vector((p.x,p.y,0))*1.03+Vector((0,0,z))) for z in(.0448,.0496) for p in [Vector(esurf(a*TAU/48,z)) for a in range(48)]]; o=mesh('hb',V,[(i,(i+1)%48,48+(i+1)%48,48+i) for i in range(48)],hb,s.t); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.0010; q.offset=1; s.tl=emp('tail',s.t,(0,.0175,.0472)); [loft([((0,0,0),.0010,.0012),((sx*.004,.010,-.001),.0006,.0030),((sx*.008,.020,-.005),.0005,.0032)],hb,s.tl,10) for sx in(-1,1)]
        # crack, plaster, sunglasses
        s.ck=emp('ck',s.t); P=[(-.62,.0520),(-.42,.0435),(-.22,.0500),(-.02,.0405),(.16,.0480),(.34,.0400),(.50,.0455)]; Q=[esurf(a,z)*1.0+Vector((0,-.0004,0)) for a,z in P]; W=[0,.0011,.0013,.0015,.0013,.0010,.0001]
        for i in range(6): loft([(tuple(Q[i]),max(W[i],.0002),max(W[i],.0002)),(tuple(Q[i+1]),max(W[i+1],.0002),max(W[i+1],.0002))],dk,s.ck,8)
        s.pl=emp('pl',s.t,tuple(esurf(.12,.0465)*1.03),(.42,0,.12)); [bx((.0150,.0010,.0044),(0,0,0),mat('plas',(.86,.55,.34),.7),s.pl,.0004,(0,ro,0)) for ro in(.7,-.7)]
        s.sg=glasses(s.t); s.sg.location=(0,-.0232,.0335)
        for x in(s.ck,s.pl,s.sg): s.vis(x,-1,False)
    def vis(s,x,f,on): hide(x,f,not on)
    def place(s,f,p,yaw=0,pitch=0,roll=0,q=0,R_=(0,0,-.25),L_=(0,0,.25),legs=(0,0),look=(0,0),wide=0,brow=0,mouth=(1,.25),lid=1,sc=1,tw=0):
        """look = pupils (x,z) -1..1; wide = eyes grow; brow: + = worried/up, - = angry; mouth = (width,height)"""
        key(s.e,f,p,(0,0,yaw),(sc,)*3); key(s.b,f,(0,0,.013+max(0,0)),(0,0,0)); key(s.t,f,(0,0,.0035),(pitch,roll,tw),(1-.45*q,1-.45*q,1+q)); key(s.al[0],f,None,R_); key(s.al[1],f,None,L_); key(s.lg[0],f,None,(legs[0],0,0)); key(s.lg[1],f,None,(legs[1],0,0))
        for sx,(e,pu),b in zip((-1,1),s.eyes,s.br):
            key(e,f,None,None,((1+.45*wide),1,(1+.55*wide)*lid)); key(pu,f,(.0030*look[0],-.0032,.0034*look[1]),None,(1-.42*wide,1,1-.42*wide)); q0=esurf(sx*.40,.0450)*1.05; key(b,f,(q0.x,q0.y,q0.z+.0034*max(0,brow)+.0014*wide-.0020*max(0,-brow)),(0,sx*(.42*brow),sx*.38))
        key(s.mo,f,None,None,(mouth[0],1,max(.10,mouth[1])))
    def walk(s,f,p,yaw=0,ph=None,amp=1,**k):
        a=(f if ph is None else ph)*TAU/8.5; d=dict(legs=(.85*S(a)*amp,-.85*S(a)*amp),roll=.13*S(a)*amp,q=.05*S(2*a)*amp,R_=(-.7*S(a)*amp,0,-.35),L_=(.7*S(a)*amp,0,.35)); d.update(k); s.place(f,(p[0],p[1],abs(S(a))*.0035*amp+(p[2] if len(p)>2 else 0)),yaw,**d)
def glasses(p=None,k=1):
    e=emp('sg',p); bl=mat('sgl',(.012,.012,.020),.08,0,1); go=steel('gold',(1,.70,.22),.18); 
    for sx in(-1,1): bx((.0158,.0028,.0112),(sx*.0092,0,0),go,e,.0030); bx((.0136,.0034,.0092),(sx*.0092,-.0006,0),bl,e,.0024); caps((sx*.0170,.0005,.002),(sx*.0205,.0150,.002),.0009,go,e,n=8)
    caps((-.003,0,.0022),(.003,0,.0022),.0012,go,e,n=8); return e
# ---- building material
SZ=.076; HF=.060
def _tex(n,c1,c2,sc=60,rough=.8,bs=.5,bd=.0012,bsc=300):
    if n in D.materials: return D.materials[n]
    m=mat(n,c1,rough); T=m.node_tree; N=T.nodes; K=T.links; q=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=sc; a.inputs['Detail'].default_value=6; K.new(tc.outputs['Object'],a.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(*c2,1); r.color_ramp.elements[1].position=.62; r.color_ramp.elements[1].color=(*c1,1); K.new(a.outputs[0],r.inputs[0]); K.new(r.outputs[0],q.inputs['Base Color'])
    b=N.new('ShaderNodeTexNoise'); b.inputs['Scale'].default_value=bsc; K.new(tc.outputs['Object'],b.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bs; u.inputs['Distance'].default_value=bd; K.new(b.outputs[0],u.inputs['Height']); K.new(u.outputs[0],q.inputs['Normal']); return m
CM=lambda: _tex('cracker',(.93,.66,.32),(.70,.36,.12),70)
WM=lambda: _tex('waffle',(.86,.48,.13),(.55,.22,.05),40)
def _bake(o,k): 
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
    for x in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=x.name)
    o.data.name=k; o.data.use_fake_user=True; D.objects.remove(o); return D.meshes[k]
def cracker(p=None,win=False,w=None,h=None):
    """wall panel in XZ, origin at its bottom centre, thickness on Y; scalloped edge, pricked holes"""
    k='CRW' if win else 'CR'
    if k not in D.meshes:
        W,H,T=SZ*.985,HF*.985,.0046; n=13; pts=[]
        def edge(a,b,m): 
            for i in range(m*6): u=i/(m*6); d=(b-a).normalized(); nn=Vector((d.y,-d.x)); pts.append(a+(b-a)*u+nn*(.0010*abs(S(E_*u*m))-.0006))
        A_,B_,C_,D_=Vector((-W/2,0)),Vector((W/2,0)),Vector((W/2,H)),Vector((-W/2,H)); edge(A_,B_,12); edge(B_,C_,9); edge(C_,D_,12); edge(D_,A_,9); n=len(pts)
        V=[(q.x*s_+0,y,(q.y-H/2)*s_+H/2) for y,s_ in((-T/2,.965),(-T*.30,1),(T*.30,1),(T/2,.965)) for q in pts]; F=[tuple(range(n)),tuple(range(3*n,4*n))[::-1]]+[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(3) for i in range(n)]; o=mesh('cr',V,F,CM(),None,False); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); cut=[]
        if win: c=box((.030,.03,.026),(0,0,H*.52),CM(),.004); cut.append(c)
        hd=mat('hole2',(.30,.13,.03),.9)
        for x in range(-3,4):
            for z in range(3):
                X,Z=x*.0102,H*(.2+.3*z)
                if win and abs(X)<.020 and abs(Z-H*.52)<.019: continue
                bpy.ops.mesh.primitive_cylinder_add(radius=.0011,depth=.0022,vertices=10,location=(X,-T/2,Z),rotation=(E_/2,0,0)); c=C.object; c.data.materials.append(hd); cut.append(c)
        if len(cut)>1: cj=_join(cut,'cj')
        else: cj=cut[0]
        m=o.modifiers.new('b','BOOLEAN'); m.object=cj; m.operation='DIFFERENCE'; m.solver='EXACT'; m.material_mode='TRANSFER'; _bake(o,k); D.objects.remove(cj)
    return link(D.objects.new('cracker',D.meshes[k]),p)
def waffle(p=None):
    """floor plate, origin at its centre bottom"""
    if 'WF' not in D.meshes:
        n=6; W=SZ*1.10; ri=.0032; c=W/n; V=[]; F=[]; me=[]
        m=WM(); parts=[bx((W,W,.0030),(0,0,.0026),m,None,.0010)]
        for i in range(n+1): x=-W/2+i*c; parts+=[bx((ri,W+ri,.0062),(x,0,.0031),m,None,.0011),bx((W+ri,ri,.0062),(0,x,.0031),m,None,.0011)]
        for o in parts:
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o; bpy.ops.object.transform_apply(); [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(o.modifiers)]
        o=_join(parts,'wf'); _bake(o,'WF')
    return link(D.objects.new('waffle',D.meshes['WF']),p)
def lamp(p,z=HF*.52):
    if 'LP' not in D.meshes: o=bx((.034,.0010,.030),(0,0,0),mat('winl',(1,.75,.30),.5,0,0,3.2,(1,.62,.18)),None,.0002); _bake(o,'LP')
    o=link(D.objects.new('lp',D.meshes['LP']),p); o.location=(0,.012,z); return o
SIDES=[(0,-1,0),(1,0,E_/2),(0,1,E_),(-1,0,-E_/2)]      # front, right, back, left
def floor_(p=None,z=0,win=True,seed=0):
    """one storey: waffle plate below, four walls. -> empty, [plate, walls..]"""
    r=random.Random(seed); e=emp('fl',p,(0,0,z)); L=[waffle(e)]
    for i,(x,y,a) in enumerate(SIDES):
        w=emp('w',e,(x*SZ*.5,y*SZ*.5,.0060),(0,0,a)); cracker(w,win and (i in(0,1,3)) and r.random()<.86); (i in(0,1,3)) and lamp(w); L.append(w)
    return e,L
def floor3(p=None,z=0,seed=0,back=False):
    """one hotel storey, three panels wide. -> empty, [plates.., walls..]; L[4] = middle front wall"""
    r=random.Random(seed); e=emp('fl',p,(0,0,z)); L=[]
    for i in(-1,0,1): w=waffle(e); w.location=(i*SZ,0,0); L.append(w)
    for i,(x,y,a) in enumerate([(-1,-.5,0),(0,-.5,0),(1,-.5,0),(1.5,0,E_/2),(-1.5,0,-E_/2)]+([(-1,.5,E_),(0,.5,E_),(1,.5,E_)] if back else [])):
        w=emp('w',e,(x*SZ,y*SZ,.0060),(0,0,a)); ok=i<5 and r.random()<.9; cracker(w,ok); ok and lamp(w); L.append(w)
    return e,L
def hotel(p,z,k=1):
    """neon sign + five stars, front -Y"""
    e=emp('sign',p,(0,-SZ*.62,z)); bd=mat('sbd',(.03,.02,.06),.5); pk=mat('spk',(1,.10,.55),.4,0,0,11,(1,.05,.42)); ye=mat('sye',(1,.75,.10),.4,0,0,8,(1,.60,.05)); bx((.150,.006,.052),(0,0,0),bd,e,.004); bx((.158,.004,.060),(0,.002,0),mat('scy',(.1,.8,1),.4,0,0,6,(.05,.7,1)),e,.005)
    c=D.curves.new('h','FONT'); c.body='HOTEL'; c.size=.046; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.0012; c.font=D.fonts.load(R+'/bc8.ttf',check_existing=True); t=link(D.objects.new('h',c),e); t.data.materials.append(pk); t.location=(0,-.0045,-.0065); t.rotation_euler=(E_/2,0,0)
    for i in range(5): q=mesh('st',[(0,-.0045,0)]+[((.0062 if j%2==0 else .0027)*S(j*E_/5),-.0045,(.0062 if j%2==0 else .0027)*math.cos(j*E_/5)) for j in range(10)],[(0,j+1,(j+1)%10+1) for j in range(10)],ye,e,False); q.location=((i-2)*.0165,0,.0175)
    return e
def terrace(p,z,k=1):
    """roof: jelly pool, lounger, cocktail umbrella, drink"""
    e=emp('ter',p,(0,0,z)); 
    for i in(-1,0,1):
        for j in(-1,0,1): w=waffle(e); w.location=(i*SZ*1.10*k,j*SZ*1.10*k,0); w.scale=(k,k,1)
    je=mat('jelly',(.02,.38,.75),.06,0,.5,.25,(0,.4,1)); je.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.45; bx((.072*k,.090,.010),(-.070*k,.010,.0085),steel('rimp',(.9,.92,.95),.25),e,.003); bx((.064*k,.082,.0112),(-.070*k,.010,.0086),je,e,.003)
    lo=emp('lounge',e,(.030,-.012,.0062)); wd=mat('wafer',(.80,.45,.18),.7); wt=mat('towel',(.95,.20,.35),.9); bx((.044,.060,.004),(0,-.004,.012),wd,lo,.0012); q=bx((.044,.046,.004),(0,.040,.0270),wd,lo,.0012,(.70,0,0)); bx((.034,.058,.0022),(0,-.004,.0150),wt,lo,.0008); bx((.034,.044,.0022),(0,.0385,.0294),wt,lo,.0008,(.70,0,0)); [caps((x,y,0),(x,y,.011),.0022,wd,lo,n=8) for x in(-.017,.017) for y in(-.028,.022)]
    um=emp('um',e,(.066*k,.044,.006),(-.10,-.10,0)); caps((0,0,0),(0,0,.150),.0016,mat('stick',(.72,.50,.28),.7),um,n=8); cs=[mat('um%d'%i,c,.7) for i,c in enumerate(((1,.75,.05),(.55,.12,.95)))]
    for i in range(12): a,b=TAU*i/12,TAU*(i+1)/12; am=(a+b)/2; rr=.078; mesh('u',[(0,0,.150),(rr*math.cos(a),rr*S(a),.121),(rr*1.02*math.cos(am),rr*1.02*S(am),.1235),(rr*math.cos(b),rr*S(b),.121)],[(0,1,2),(0,2,3)],cs[i%2],um,False)
    return e,lo
def fried(p=None):
    """fried egg, 11 cm, origin at the bottom"""
    e=emp('fried',p); w=mat('fwh',(.95,.94,.90),.28,0,.6,0,None,.35); g=lambda a,i: 1+(.10*S(a*3+.6)+.07*S(a*5+2)+.035*S(a*9))*(1 if i<6 else .4 if i==6 else 0); lathe([(.0002,0),(.040,0),(.052,.0006),(.0535,.0022),(.050,.0042),(.040,.0048),(.026,.0058),(.012,.0070),(.0002,.0072)],w,e,72,g,1,False)
    br=mat('fbr',(.55,.24,.05),.5); lathe([(.0490,.0004),(.0545,.0010),(.0548,.0018),(.0500,.0024)],br,e,72,g,0,False); yo=mat('yolk',(1,.42,.01),.10,0,1,.12,(1,.40,.0),.35); o=ball(.0215,(0,0,.0055),yo,e,(1,1,.72),40); return e,o
def pan(p=None):
    e=emp('pan',p); ir=mat('iron',(.022,.022,.026),.42,.6,.2); lathe([(.0002,.002),(.070,.002),(.076,.004),(.088,.024),(.091,.0250),(.0915,.0236),(.080,.002),(.074,0),(.0002,0)],ir,e,72,None,1,False); loft([((.086,0,.020),.004,.010),((.110,0,.026),.0035,.0075),((.170,0,.036),.0045,.0090),((.205,0,.040),.0040,.0080),((.209,0,.0405),.001,.003)],mat('hand',(.35,.06,.03),.5,0,.4),e,16,1); return e
