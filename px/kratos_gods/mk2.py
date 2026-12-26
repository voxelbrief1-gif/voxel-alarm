# more own props: Pandora's box, cabin of the north, fly, sky shards, giant leaf crown etc.
import bpy,bmesh; from mk import *; from st2 import cone,plate,join
import sys
W=(.30,.17,.08); DK=(.09,.07,.06); G=(.86,.58,.20)
def E(o,rgb,ro=.4,me=0.,gl=0.,ang=35): return (*arr(o,ang),rgb,ro,me,gl)
def xf(o,M): o.matrix_world=M@o.matrix_world; bpy.context.view_layer.update(); return o
T_=Matrix.Translation; Ro=lambda a,ax:Matrix.Rotation(a,4,ax)
wipe(); P=[]
# box of Pandora: body 1.6 x 1.0 x .8 ; lid separate, hinge at the back edge (y=.5,z=.8)
P.append(E(box(0,0,.40,1.6,1.0,.74,.03),(.13,.085,.07),.30))
for x in(-.8,.8):
    for y in(-.5,.5): P.append(E(box(x,y,.42,.13,.13,.86,.02),G,.25,1))
for z in(.05,.76): P+= [E(box(0,y,z,1.56,.07,.10,.015),G,.25,1) for y in(-.5,.5)]+[E(box(x,0,z,.07,.96,.10,.015),G,.25,1) for x in(-.8,.8)]
for i in range(-2,3):     # sun rays on the front
    a=i*.42; P.append(E(xf(plate_:=obj(plate([(-.03,.10),(.03,.10),(.0,.34)],.03)),T_((0,-.505,.36))@Ro(a,'Y')),G,.25,1))
o=lathe([(0,0),(.10,0),(.10,.03),(.07,.045),(0,.045)],32); P.append(E(xf(o,T_((0,-.50,.36))@Ro(math.pi/2,'X')),G,.25,1))
save('box',P); wipe(); P=[]
n=14; bm=bmesh.new(); pr=[(-.5+1.0*k/n,.26*math.sin(math.pi*k/n)) for k in range(n+1)]; A=[[bm.verts.new((sx*.80,y,z)) for y,z in pr] for sx in(-1,1)]; [bm.faces.new((A[0][k],A[1][k],A[1][k+1],A[0][k+1])) for k in range(n)]; bm.faces.new(A[0][::-1]); bm.faces.new(A[1]); bm.faces.new((A[0][0],A[0][n],A[1][n],A[1][0])); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); P.append(E(xf(obj(bm),T_((0,-.5,0))),(.13,.085,.07),.30))
for x in(-.77,0,.77):
    bm=bmesh.new(); q=[(-.5+1.0*k/n,.26*math.sin(math.pi*k/n)) for k in range(n+1)]; A=[[bm.verts.new((x+sx*.06,y*1.03,z*1.05+.02+o)) for y,z in q] for sx in(-1,1) for o in(0,.03)]
    for a,b in((0,1),(1,3),(3,2)): [bm.faces.new((A[a][k],A[b][k],A[b][k+1],A[a][k+1])) for k in range(n)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); P.append(E(xf(obj(bm),T_((0,-.5,0))),G,.25,1))
P.append(E(box(0,-1.02,-.02,.18,.08,.20,.02),G,.25,1)); save('lid',P); wipe(); P=[]
# cabin of the north, about 1 high; door separate
for z in range(7): P+= [E(xf(obj_:=column(.062,1.5,12,1),T_((-.75,y,.07+z*.115))@Ro(math.pi/2,'Y')),W,.8) for y in(.55,)]+[E(xf(column(.062,1.1,12,1),T_((x,.55,.13+z*.115))@Ro(math.pi/2,'X')),W,.8) for x in(-.70,.70)]+[E(xf(column(.062,.50,12,1),T_((x,-.55,.07+z*.115))@Ro(math.pi/2,'Y')),W,.8) for x in(-.75,.25)]
P.append(E(xf(column(.062,1.5,12,1),T_((-.75,-.55,.07+7*.115))@Ro(math.pi/2,'Y')),W,.8))
for sg in(-1,1): P.append(E(xf(box(0,0,0,1.9,.95,.07,.02),T_((0,sg*.36,1.10))@Ro(-sg*.72,'X')),(.24,.15,.08),.9)); P.append(E(xf(box(0,0,0,1.94,.97,.06,.03),T_((0,sg*.37,1.155))@Ro(-sg*.72,'X')),(.93,.95,.98),.8))
for x in(-.70,.70):
    bm=bmesh.new(); f=[bm.verts.new(p) for p in((x,-.58,.86),(x,.58,.86),(x,0,1.36))]; bm.faces.new(f); P.append(E(obj(bm),W,.8))
P.append(E(box(.45,.30,1.35,.20,.20,.62,.02),(.36,.35,.34),.9)); P.append(E(box(-.45,-.62,.52,.22,.02,.20,.005),(1.,.66,.25),.5,0,2.2)); save('cabin',P); wipe()
P=[E(xf(box(.23,0,.40,.46,.05,.78,.01),T_((0,0,0))),(.38,.22,.11),.7)]+[E(box(.23,-.03,z,.44,.02,.06,.005),(.13,.13,.14),.5,1) for z in(.18,.62)]+[E(xf(lathe([(.03,0),(.05,.01),(.05,.03),(.03,.04)],20),T_((.39,-.03,.40))@Ro(math.pi/2,'X')),(.5,.4,.2),.3,1)]; save('door',P); wipe(); P=[]
# fly, length 1, looks to +x
def ell(c,s,rgb,ro=.35,me=0.,seg=14,gl=0.): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2+2,radius=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts); bmesh.ops.translate(bm,vec=c,verts=bm.verts); return E(obj(bm),rgb,ro,me,gl,80)
P=[ell((-.20,0,-.02),(.27,.20,.19),(.08,.13,.13),.22),ell((.13,0,.04),(.20,.18,.18),(.10,.14,.13),.25),ell((.345,0,.02),(.115,.15,.135),(.08,.09,.09),.3)]+[ell((.375,s*.095,.045),(.085,.07,.10),(.62,.12,.07),.2) for s in(-1,1)]+[E(cone((-.20+.13*k,0,.0),(-.20+.13*k,0,.001),.0,.0,8),(.1,.1,.1)) for k in range(0)]
for s in(-1,1):
    for k in range(3): P.append(E(cone((.20-.13*k,s*.12,-.08),(.26-.24*k,s*.34,-.16),.018,.014,8),(.05,.05,.05))); P.append(E(cone((.26-.24*k,s*.34,-.16),(.31-.30*k,s*.44,-.38),.013,.007,8),(.05,.05,.05)))
save('fly',P); wipe()
for s in(-1,1):
    bm=bmesh.new(); f=[bm.verts.new((-.42-.44*math.cos(a),s*(.22+.20*math.sin(a)+.10*(-.42-.44*math.cos(a))*-1),0)) for a in [2*math.pi*k/28 for k in range(28)]]; bm.faces.new(f if s>0 else f[::-1]); bmesh.ops.triangulate(bm,faces=bm.faces); P=[E(obj(bm),(.70,.76,.82),.35)]
    for g in((-.80,.30),(-.70,.42),(-.55,.16)): P.append(E(cone((0,s*.05,.004),(g[0],s*g[1],.004),.010,.004,6),(.25,.27,.28),.5))
    save('wing'+('L' if s>0 else 'R'),P); wipe()
