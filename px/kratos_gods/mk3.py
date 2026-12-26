# throne, Titan's stone hand, game pad, door of the dead, extra plinths (built at the origin, name looks to +y)
import bpy,bmesh; from mk import *; from st2 import cone,plate
import sys
G=(.86,.58,.20); MA=(.74,.70,.63)
def E(o,rgb,ro=.4,me=0.,gl=0.,ang=35): return (*arr(o,ang),rgb,ro,me,gl)
def xf(o,M): o.matrix_world=M@o.matrix_world; bpy.context.view_layer.update(); return o
T_=Matrix.Translation; Ro=lambda a,ax:Matrix.Rotation(a,4,ax)
def fuse(obs,vox,smooth=6,noise_=0.,sc=3.):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m=o.modifiers.new('s','SMOOTH'); m.iterations=smooth; m.factor=.5
    if noise_: t=bpy.data.textures.new('n','VORONOI'); t.noise_scale=sc; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=noise_; d.mid_level=.4
    bpy.context.view_layer.update(); return o
def sph(c,r,s=(1,1,1)): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=r); bmesh.ops.scale(bm,vec=s,verts=bm.verts); bmesh.ops.translate(bm,vec=c,verts=bm.verts); return obj(bm)
def cap(a,b,r1,r2): return [cone(a,b,r1,r2,20),sph(a,r1),sph(b,r2)]
only=sys.argv[1:]
def go(n): return not only or n in only
if go('throne'):
    wipe(); P=[E(box(0,0,.30,1.3,1.1,.60,.03),MA,.35),E(box(0,-.48,1.15,1.3,.18,1.9,.04),MA,.35),E(box(-.56,.05,.80,.18,1.0,.42,.03),MA,.35),E(box(.56,.05,.80,.18,1.0,.42,.03),MA,.35),E(box(0,.05,.63,.92,.92,.08,.03),(.42,.10,.09),.8)]
    for x in(-.56,.56): P+=[E(sph((x,-.48,2.2),.11),G,.25,1),E(sph((x,.55,.98),.10),G,.25,1)]
    P.append(E(xf(obj(plate([(-.25,0),(.25,0),(.12,.22),(0,.42),(-.12,.22)],.06)),T_((0,-.38,1.65))),G,.25,1)); save('throne',P)
if go('hand'):     # palm down, fingers to +y, length about 2.6
    wipe(); L=cap((-.45,-.3,0),(-.45,.55,.12),.34,.30)+cap((0,-.3,.03),(0,.6,.15),.36,.30)+cap((.42,-.3,0),(.42,.5,.10),.34,.28)+cap((0,-1.8,-.1),(0,-.4,.0),.42,.52)
    for x,l,z in((-.66,.80,.10),(-.24,1.0,.16),(.20,1.03,.16),(.62,.86,.08)): L+=cap((x,.55,z),(x*1.08,.55+l*.55,z+.16),.215,.20)+cap((x*1.08,.55+l*.55,z+.16),(x*1.1,.55+l*.98,z-.22),.20,.17)+cap((x*1.1,.55+l*.98,z-.22),(x*1.1,.55+l*1.06,z-.58),.17,.12)
    L+=cap((.55,-.35,-.05),(1.10,.10,-.05),.24,.21)+cap((1.10,.10,-.05),(1.18,.55,-.32),.21,.15); P=[E(fuse(L,.05,2,.13,.30),(.27,.245,.225),.95,ang=24)]; save('hand',P)
if go('pad'):
    wipe(); L=[box(0,0,0,1.10,.52,.20,.09)]
    for s in(-1,1): L+=[sph((s*.50,.02,0),.29,(1,1,.55))]+cap((s*.56,-.10,-.02),(s*.72,-.62,-.05),.20,.135)
    P=[E(fuse(L,.022,14),(.90,.90,.92),.35,ang=70)]
    for s in(-1,1): P+=[E(xf(lathe([(0,.0),(.115,.0),(.12,.03),(0,.03)],32),T_((s*.23,-.14,.125))),(.05,.05,.06),.4),E(xf(lathe([(0,0),(.04,0),(.04,.07),(.085,.09),(.09,.12),(.06,.125),(0,.105)],32),T_((s*.23,-.14,.14))),(.06,.06,.07),.6)]
    for i,c in enumerate(((.85,.22,.20),(.95,.70,.15),(.20,.62,.35),(.22,.45,.88))): a=math.pi/2*i; P.append(E(xf(lathe([(0,0),(.05,0),(.05,.03),(.04,.04),(0,.04)],24),T_((.50+.10*math.cos(a),.10+.10*math.sin(a),.145))),c,.3))
    P+=[E(box(-.50,.10,.15,.23,.075,.05,.01),(.06,.06,.07),.5),E(box(-.50,.10,.15,.075,.23,.05,.01),(.06,.06,.07),.5),E(box(0,.10,.11,.36,.20,.03,.01),(.08,.09,.12),.3)]+[E(box(s*.48,.30,.02,.26,.08,.10,.03),(.07,.07,.08),.4) for s in(-1,1)]; save('pad',P)
if go('gate'):     # stone gate, 2.4 wide, 3 high; leaves separate
    wipe(); S=(.20,.21,.24); P=[E(box(s*1.15,0,1.4,.45,.6,2.8,.05),S,.7) for s in(-1,1)]+[E(box(0,0,2.98,3.1,.7,.42,.05),S,.7),E(box(0,0,.05,3.2,.9,.14,.03),S,.7)]+[E(xf(obj(plate([(-1.35,0),(1.35,0),(0,.62)],.5)),T_((0,0,3.19))),S,.7)]; save('gate',P); wipe()
    P=[E(box(.45,0,1.4,.90,.14,2.66,.03),(.13,.14,.17),.6)]+[E(box(.45,-.08,z,.78,.05,.07,.01),(.35,.33,.28),.4,1) for z in(.45,1.4,2.35)]+[E(xf(lathe([(.09,0),(.13,.015),(.13,.045),(.09,.06)],28),T_((.76,-.10,1.4))@Ro(math.pi/2,'X')),(.5,.45,.3),.3,1)]; save('leaf',P)
for n in('ARTEMIS','APOLLO','PERSEPHONE','HEPHAESTUS','ANUBIS','BALDUR'):
    if not go('pl'): break
    wipe(); P=[]
    for x in((0,0,.07,3.05,2.1,.14,.03),(0,0,.52,2.84,1.86,.80,.035),(0,0,.97,3.0,2.05,.12,.035)): P.append(E(box(*x),(.66,.62,.56),.35))
    P.append(E(box(0,.925,.52,2.62,.04,.64,.012),(.07,.075,.09),.25)); t=text(n,.52,.02,bev=.004); k=min(1,2.40/max(t.dimensions.x,.01)); t.matrix_world=T_((0,.955,.52))@Ro(math.pi,'Z')@Ro(math.pi/2,'X')@Matrix.Scale(k,4); bpy.context.view_layer.update(); P.append(E(t,(.95,.70,.30),.30,1,.10)); save('pl0_'+n,P)
if go('sword'):
    wipe(); P=[E(xf(obj(plate([(-.10,0),(.10,0),(.13,1.6),(0,2.0),(-.13,1.6)],.035)),T_((0,0,.5))),(.62,.66,.72),.2,1),E(cone((0,0,-.05),(0,0,.46),.05,.05,16),(.22,.12,.07),.6),E(box(0,0,.50,.56,.12,.09,.02),G,.25,1),E(sph((0,0,-.10),.085),G,.25,1)]; save('sword',P)

if go('gplate'):
    wipe(); P=[E(lathe([(0,.0),(.62,.0),(.62,.22),(.55,.30),(0,.30)],48),(.66,.62,.56),.4)]; save('gplate',P)

def ball(c,r,s=(1,1,1),n=1): return sph(c,r,s)
if go('tree0'):
    wipe(); P=[E(cone((0,0,0),(0,0,.45),.05,.035,10),(.36,.24,.14),.8)]; o=fuse([sph((0,0,.72),.30),sph((.17,.05,.60),.21),sph((-.16,.08,.63),.22),sph((.02,-.17,.62),.22),sph((.05,.10,.90),.19)],.05,2,.10,.16); P.append(E(o,(.40,.62,.22),.9,ang=60)); save('tree0',P)
if go('tree1'):
    wipe(); P=[E(cone((0,0,0),(0,0,.2),.04,.03,10),(.36,.24,.14),.8)]; o=fuse([sph((0,0,.78),.19,(1,1,3.3))],.04,2,.07,.12); P.append(E(o,(.26,.50,.20),.9,ang=60)); save('tree1',P)
if go('gdisc'):
    wipe(); P=[E(lathe([(0,.07),(.80,.07),(.86,.05)],64),(.42,.62,.20),.9,ang=80),E(lathe([(.86,.05),(.80,-.05),(.55,-.22),(.2,-.5),(0,-.6)],64),(.50,.45,.40),.9)]; save('gdisc',P)
if go('fhair'):
    wipe(); o=fuse([sph((-.018,0,.915),.098,(1,1,1.02)),sph((-.055,0,.76),.085,(.75,1.15,2.1))],.03,2,.0,.1); P=[E(o,(.33,.15,.07),.7,ang=60)]; save('fhair',P)
if go('snowm'):
    wipe(); P=[E(lathe([(0,0),(.42,-.004),(.55,-.03),(.68,-.10),(.80,-.22),(.95,-.42)],72),(.86,.90,.96),.7,ang=80)]; save('snowm',P)
