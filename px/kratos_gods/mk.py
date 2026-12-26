# builds every mesh once with Blender and saves plain arrays: verts, tris, smooth normals, colour + material per triangle
import bpy,bmesh,math,numpy as np,os,sys
from mathutils import Matrix,Vector,noise
OUT='mesh'; os.makedirs(OUT,exist_ok=True)
def wipe(): bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(bm,name='o'): me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def arr(o,ang=35):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.loop_triangles); vi=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('vertices',vi); co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); M=np.array(o.matrix_world,'f4'); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; P=co[vi].reshape(n,3,3); e.to_mesh_clear()
    fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(fn,axis=1,keepdims=True); fu=fn/np.maximum(ar,1e-12); key=vi; N=np.zeros((len(co),3)); 
    for k in range(3): np.add.at(N,key.reshape(n,3)[:,k],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); vn=N[key].reshape(n,3,3); c=(vn*fu[:,None]).sum(-1)<math.cos(math.radians(ang)); vn=np.where(c[...,None],fu[:,None],vn); return P.astype('f4'),vn.astype('f4')
def save(name,parts):
    "parts: (tris, normals, rgb, rough, metal, glow)"
    P=np.concatenate([p[0] for p in parts]); N=np.concatenate([p[1] for p in parts]); C=np.concatenate([np.tile(np.array([*p[2],p[3],p[4],p[5]],'f4'),(len(p[0]),1)) for p in parts]); np.savez(f'{OUT}/{name}.npz',P=P,N=N,C=C); print(name,len(P))
def lathe(prof,seg=128,r0=0,r1=2*math.pi):
    bm=bmesh.new(); full=abs(r1-r0-2*math.pi)<1e-6; rings=[]
    for k in range(seg if full else seg+1): a=r0+(r1-r0)*k/seg; rings.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in prof])
    m=len(rings)
    for k in range(m if full else m-1):
        A,B=rings[k],rings[(k+1)%m]
        for i in range(len(prof)-1):
            try: bm.faces.new((A[i],B[i],B[i+1],A[i+1]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return obj(bm)
def box(x,y,z,sx,sy,sz,bev=0,rot=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES',profile=.5)
    bmesh.ops.rotate(bm,matrix=Matrix.Rotation(rot,3,'Z'),verts=bm.verts); bmesh.ops.translate(bm,vec=(x,y,z),verts=bm.verts); return obj(bm)
def text(s,size,ex=.03,font='fonts/CinzelBlack.ttf',bev=.006):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=bpy.data.fonts.load(os.path.abspath(font),check_existing=True); c.size=size; c.extrude=ex; c.bevel_depth=bev; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); return o
MAR=(.74,.70,.63); DAR=(.10,.095,.10); GOL=(.83,.55,.19)
def column(r,h,fl=20,seg=6):
    bm=bmesh.new(); n=fl*seg; R=[]
    for z,s in ((0,1),(h*.33,.985),(h*.66,.94),(h,.86)): R.append([bm.verts.new(((r*s*(1-.055*abs(math.sin(math.pi*k/seg))**.8))*math.cos(2*math.pi*k/n),(r*s*(1-.055*abs(math.sin(math.pi*k/seg))**.8))*math.sin(2*math.pi*k/n),z)) for k in range(n)])
    for a,b in zip(R,R[1:]): [bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k])) for k in range(n)]
    return obj(bm)
GODS=[('ARES',196),('ATHENA',170),('POSEIDON',143),('HADES',116.5),('ZEUS',90),('HERA',63.5),('HERMES',37),('HELIOS',10),('APHRODITE',-16)]
if __name__=='__main__':
    wipe(); P=[]
    # basin
    pr=[(9.98,-.62),(9.98,.12),(10.03,.19),(10.10,.22),(10.42,.22),(10.45,.19),(10.62,.19),(10.65,.22),(13.15,.22),(13.28,.17),(13.34,.06),(13.34,-.10),(13.24,-.22),(13.05,-.30),(12.7,-.55),(12.55,-.9),(12.5,-1.0),(12.5,-5.6),(12.6,-5.7),(12.9,-5.95),(13.0,-6.1),(13.0,-6.98)]
    o=lathe(pr,256); P.append((*arr(o,28),MAR,.32,0,0))
    o=lathe([(10.455,.197),(10.615,.197)],256); P.append((*arr(o),GOL,.25,1,0))
    for s in range(24):
        a=2*math.pi*s/24; o=column(.42,4.5,16,4); o.matrix_world=Matrix.Translation((12.62*math.cos(a),12.62*math.sin(a),-5.6)); bpy.context.view_layer.update(); P.append((*arr(o),(.70,.66,.59),.4,0,0))
    save('basin',P); wipe(); P=[]
    # hall
    o=box(0,0,-7.1,140,140,.2); P.append((*arr(o),DAR,.18,0,0))
    for s in range(26):
        a=2*math.pi*(s+.5)/26; R=31; c=column(1.55,20,20,5); c.matrix_world=Matrix.Translation((R*math.cos(a),R*math.sin(a),-6)); bpy.context.view_layer.update(); P.append((*arr(c),(.50,.46,.41),.5,0,0)); b=box(R*math.cos(a),R*math.sin(a),-6.5,4.2,4.2,1,.1,a); P.append((*arr(b),(.46,.42,.38),.5,0,0)); b=box(R*math.cos(a),R*math.sin(a),14.4,4.4,4.4,.8,.1,a); P.append((*arr(b),(.46,.42,.38),.5,0,0))
    save('hall',P); wipe()
    # plinths with names, one file each, at their place on the rim; name faces the table
    for n,d in GODS:
        a=math.radians(d); T=Matrix.Translation((11.95*math.cos(a),11.95*math.sin(a),.22))@Matrix.Rotation(a+math.pi/2,4,'Z'); P=[]     # local -y... +y looks to the centre
        for x in ((0,0,.07,3.05,2.1,.14,.03),(0,0,.52,2.84,1.86,.80,.035),(0,0,.97,3.0,2.05,.12,.035)): o=box(*x); o.matrix_world=T; bpy.context.view_layer.update(); P.append((*arr(o),(.66,.62,.56),.35,0,0))
        o=box(0,.925,.52,2.62,.04,.64,.012); o.matrix_world=T; bpy.context.view_layer.update(); P.append((*arr(o),(.07,.075,.09),.25,0,0))
        t=text(n,.52,.02,bev=.004); w=t.dimensions.x; k=min(1,2.40/max(w,.01)); t.matrix_world=T@Matrix.Translation((0,.955,.52))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Scale(k,4); bpy.context.view_layer.update(); P.append((*arr(t),(.95,.70,.30),.30,1,.10)); save('pl_'+n,P); wipe()
    # palace for the top of Olympus (unit: radius 1)
    P=[]; o=lathe([(0,.0),(1.25,.0),(1.25,.08),(1.12,.08),(1.12,.16),(1.0,.16),(1.0,.22),(0,.22)],48); P.append((*arr(o),(.86,.82,.74),.4,0,0))
    for s in range(12): a=2*math.pi*s/12; o=column(.075,.95,10,2); o.matrix_world=Matrix.Translation((.82*math.cos(a),.82*math.sin(a),.22)); bpy.context.view_layer.update(); P.append((*arr(o),(.90,.86,.78),.4,0,0))
    o=lathe([(0,1.17),(.98,1.17),(1.0,1.2),(1.0,1.32),(.92,1.36),(.75,1.52),(.45,1.70),(.14,1.80),(.05,1.95),(0,2.05)],48); P.append((*arr(o),GOL,.25,1,0)); o=lathe([(0,.23),(.45,.23),(.45,1.1),(0,1.1)],32); P.append((*arr(o),(1,.72,.32),.5,0,1.4)); save('palace',P); wipe()
    # boat (length 1)
    bm=bmesh.new(); S=[(-.5,.06,.20),(-.35,.15,.12),(0,.19,.09),(.3,.13,.13),(.5,.02,.26)]; L=[]
    for x,w,z in S: L.append([bm.verts.new(p) for p in((x,-w,z+.06),(x,-w*.6,-.03),(x,0,-.07),(x,w*.6,-.03),(x,w,z+.06))])
    for a,b in zip(L,L[1:]): [bm.faces.new((a[i],b[i],b[i+1],a[i+1])) for i in range(4)]
    bm.faces.new([v for v in L[0]]); o=obj(bm); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.025; m=o.modifiers.new('b','SUBSURF'); m.levels=2; bpy.context.view_layer.update(); P=[(*arr(o),(.36,.20,.10),.6,0,0)]; o=box(0,0,.42,.03,.03,.9); P.append((*arr(o),(.36,.22,.12),.6,0,0)); bm=bmesh.new(); g=[[bm.verts.new((.10*math.sin(math.pi*j/8)*(1-.3*i/6)+.02,-.30+.60*i/6*1.0,.24+.58*j/8)) for i in range(7)] for j in range(9)]
    for j in range(8): [bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i])) for i in range(6)]
    o=obj(bm); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012; bpy.context.view_layer.update(); P.append((*arr(o,60),(.92,.87,.76),.8,0,0)); save('boat',P); wipe()
    # a small figure in a long robe, four colours (height 1)
    for i,c in enumerate(((.62,.24,.16),(.80,.72,.56),(.22,.34,.46),(.56,.46,.22))):
        o=lathe([(0,0),(.20,0),(.215,.04),(.17,.30),(.13,.52),(.155,.66),(.14,.74),(.06,.80),(.05,.83)],24); P=[(*arr(o,50),c,.8,0,0)]; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=.085); bmesh.ops.translate(bm,vec=(0,0,.90),verts=bm.verts); P.append((*arr(obj(bm),60),(.72,.50,.36),.6,0,0)); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=.092); bmesh.ops.scale(bm,vec=(1,1,.9),verts=bm.verts); bmesh.ops.translate(bm,vec=(-.018,0,.925),verts=bm.verts); P.append((*arr(obj(bm),60),((.12,.08,.05),(.30,.18,.09),(.55,.52,.48),(.10,.07,.05))[i],.8,0,0))
        for s in(-1,1):
            bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=.035,radius2=.045,depth=.34); bmesh.ops.rotate(bm,matrix=Matrix.Rotation(s*.35,3,'X')@Matrix.Rotation(-.35,3,'Y'),verts=bm.verts); bmesh.ops.translate(bm,vec=(.05,s*.17,.56),verts=bm.verts); P.append((*arr(obj(bm),60),c,.8,0,0))
        save(f'man{i}',P); wipe()
    # chain link, box of Pandora, sun lantern
    bm=bmesh.new(); n,m=28,10; R=[]
    for i in range(n):
        t=2*math.pi*i/n; cx=.5*math.copysign(abs(math.cos(t))**.8,math.cos(t))*1.0; cy=.27*math.copysign(abs(math.sin(t))**.8,math.sin(t)); d=Vector((-.5*math.sin(t),.27*math.cos(t),0)).normalized(); no=Vector((d.y,-d.x,0)); R.append([bm.verts.new(Vector((cx,cy,0))+(no*math.cos(2*math.pi*j/m)+Vector((0,0,1))*math.sin(2*math.pi*j/m))*.085) for j in range(m)])
    for i in range(n): [bm.faces.new((R[i][j],R[(i+1)%n][j],R[(i+1)%n][(j+1)%m],R[i][(j+1)%m])) for j in range(m)]
    save('link',[(*arr(obj(bm),60),(.16,.15,.15),.35,1,0)]); wipe()
