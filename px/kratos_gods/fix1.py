from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
f=TTFont('fonts/Cinzel.ttf'); print([ (a.axisTag,a.minValue,a.maxValue) for a in f['fvar'].axes]); instantiateVariableFont(f,{'wght':900}).save('fonts/CinzelBlack.ttf')
s=open('mk.py').read()
s=s.replace("fonts/CinzelDecorative-Black.ttf","fonts/CinzelBlack.ttf")
a=s.index("        for x in ((0,0,.07,2.05"); b=s.index("save('pl_'+n,P); wipe()")
s=s[:a]+"""        for x in ((0,0,.07,3.05,2.1,.14,.03),(0,0,.52,2.84,1.86,.80,.035),(0,0,.97,3.0,2.05,.12,.035)): o=box(*x); o.matrix_world=T; bpy.context.view_layer.update(); P.append((*arr(o),(.66,.62,.56),.35,0,0))
        o=box(0,.925,.52,2.62,.04,.64,.012); o.matrix_world=T; bpy.context.view_layer.update(); P.append((*arr(o),(.07,.075,.09),.25,0,0))
        t=text(n,.52,.02,bev=.004); w=t.dimensions.x; k=min(1,2.40/max(w,.01)); t.matrix_world=T@Matrix.Translation((0,.955,.52))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Scale(k,4); bpy.context.view_layer.update(); P.append((*arr(t),(.95,.70,.30),.30,1,.10)); """+s[b:]
open('mk.py','w').write(s)
s=open('wd.py').read()
s=s.replace("H=np.maximum(H,up); py,off=pyramid(H); U[7]=1","H=np.maximum(H,up); py,off=pyramid(H); U[7]=1; Wf=up")
s=s.replace("st.get('cc',(.10,.125,.17))","st.get('cc',(.030,.040,.058))").replace("np.array([.012,.016,.024]),LP,LC,NC","np.array([.006,.008,.013]),LP,LC*.45,NC")
open('wd.py','w').write(s)
s=open('rn.py').read()
s=s.replace("cr=math.hypot(hx,hy); fo=max(fo,ss(.35,1.4,cr+nn*.35)*.95)","cr=math.hypot(hx,hy); n2=tl(nf,x*120+tm*5,y*120-tm*4)*.5+tl(nf,x*61-tm*4,y*61)*.5; fo=max(fo,ss(.55,1.5,cr+n2*.45)*.95)")
s=s.replace("if U[6]>0: fo=max(fo,U[6]*ss(.5,1.6,nn+tl(nc,x*20+tm*4,y*20)*.8)*.6)","if U[6]>0: n3=abs(tl(nf,x*46+tm*3,y*46)*.6+tl(nf,x*100-tm*4,y*100+tm*2)*.4); fo=max(fo,U[6]*ss(.16,.02,n3)*ss(.2,1.4,tl(nc,x*20+tm*4,y*20))*.55)")
open('rn.py','w').write(s)
s=open('st2.py').read()
s=s.replace("def make(g):","""def wings(x,z,s):
    wipe(); L=[]
    for sg in(-1,1):
        for i in range(5):
            a=math.radians(38+i*17); l=s*(1-.13*i); w=s*.15; c,q=math.cos(a),math.sin(a); f=[(0,0),(l*.45*c-w*q,l*.45*q+w*c),(l*c,l*q),(l*.6*c+w*.7*q,l*.6*q-w*.7*c)]; bm=plate([(px*sg,pz) for px,pz in f],.035-.004*i); bmesh.ops.rotate(bm,matrix=mk.Matrix.Rotation(-.55*sg,3,'Z'),verts=bm.verts); bmesh.ops.translate(bm,vec=(sg*x,-.05-.02*i,z),verts=bm.verts); L.append(E(obj(bm),GOL))
    return join(L)
def rays(z,r0,r1,n=16,y=-.06):
    L=[]
    for i in range(n): a=2*math.pi*(i+.5)/n; r=r1 if i%2 else r0+(r1-r0)*.62; L.append(((r0*math.cos(a),y,z+r0*math.sin(a)),(r*math.cos(a),y,z+r*math.sin(a)),.034,.004))
    wipe(); a=join([E(cone(*l),GOL,glow=.25) for l in L]); wipe(); bm=bmesh.new(); m=48; k=8; R=[[bm.verts.new(((r0+.03*math.cos(2*math.pi*j/k))*math.cos(2*math.pi*i/m),y+.03*math.sin(2*math.pi*j/k),z+(r0+.03*math.cos(2*math.pi*j/k))*math.sin(2*math.pi*i/m))) for j in range(k)] for i in range(m)]; [bm.faces.new((R[i][j],R[(i+1)%m][j],R[(i+1)%m][(j+1)%k],R[i][(j+1)%k])) for i in range(m) for j in range(k)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return join([a,E(obj(bm),GOL,glow=.25)])
def bolt(x,y,z,s):
    wipe(); f=[(.10,1.0),(-.26,.05),(-.04,.08),(-.20,-.95),(.24,.18),(.03,.16),(.30,1.0)]; bm=plate([(px*s,pz*s) for px,pz in f],.06); bmesh.ops.rotate(bm,matrix=mk.Matrix.Rotation(.45,3,'Y'),verts=bm.verts); bmesh.ops.translate(bm,vec=(x,y,z),verts=bm.verts); return [E(obj(bm),(1.,.80,.36),.2,1.,.9)]
def top(m): V=m[0].reshape(-1,3); return V[V[:,2].argmax()]
def head(m,h):
    V=m[0].reshape(-1,3); q=V[V[:,2]>V[:,2].max()-h]; return (q.min(0)+q.max(0))/2,np.ptp(q,0)
def make(g):""")
s=s.replace("return [mv(get('seated',90,(.86,.81,.70)),3.3)]","m=mv(get('seated',90,(.86,.82,.74)),3.3); t=top(m); return [m]+bolt(t[0],t[1]+.02,t[2]+.02,.62)")
s=s.replace("return [m,socle(.44,.40,(.80,.68,.46))]","c,e=head(m,.7); return [m,socle(.44,.40,(.80,.72,.56)),mv(wings(e[0]*.46,0,.62),1,c[0],c[1],c[2]-.02)]").replace("(.80,.68,.46)","(.80,.72,.56)")
s=s.replace("return [mv(get('apollo',270,(.88,.72,.42)),3.2)]","m=mv(get('apollo',270,(.86,.76,.56)),3.2); c,e=head(m,.36); q=rays(c[2],.36,.86); return [m,mv(q,1,c[0],c[1]-.02,0)]")
s=s.replace("(.66,.44,.38)","(.66,.52,.47)").replace("(.50,.62,.64)","(.58,.66,.67)").replace("(.84,.66,.62)","(.82,.72,.69)").replace("(.64,.70,.56)","(.70,.73,.64)")
open('st2.py','w').write(s)
