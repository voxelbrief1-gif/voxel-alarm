from stage import *
# S2 jump over the bowl, 45 frames: red car makes it, first cop does not
N=45; YB=.0; RB=.112
def ramp(y0,y1,h,w,x=0):
    """cheese wedge, high end at y1 (< y0)"""
    V=[(x-w,y0,0),(x+w,y0,0),(x-w,y1,0),(x+w,y1,0),(x-w,y0,.002),(x+w,y0,.002),(x-w,y1,h),(x+w,y1,h)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; me=D.meshes.new('ch'); me.from_pydata(V,[],F); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=D.objects.new('cheese',me); C.collection.objects.link(o); me.materials.append(mat('cheese',(.95,.55,.06),.45,0,.2,0,None,.3)); r=random.Random(5); hs=[]
    for i in range(13):
        t=r.uniform(.25,1); y=lerp(y0,y1,t); z=h*t*r.uniform(.1,.85); sd=r.choice((-1,1)); q=blob(r.uniform(.004,.009),mat('cheese_in',(.80,.40,.03),.5),3); q.scale=(.25,1,1) if i%3 else (1,.25,1); q.location=(x+sd*w,y,z) if i%3 else (x+r.uniform(-w,w)*.8,y1,h*r.uniform(.2,.8)); hs.append(q)
    v=o.modifiers.new('v','BEVEL'); v.width=.0016; v.segments=2; v.limit_method='ANGLE'; return o
from cars import _join
_join_=lambda o:_join(o,'holes')
def build(k=0):
    stage(); turned(lambda:(backdrop(.95),lights((0,0,0),1.05)),-math.pi/2)
    top=.062; ZC=top*.93; pr=[(.0,.0),(.052,.0),(.055,.004),(.075,.014),(.097,.036),(RB,top),(RB-.004,top+.001),(.092,.036),(.070,.018),(0,.012)]   # own mixing bowl, turned profile
    n=96; Vv=[(x*math.cos(2*E_*k/n),x*math.sin(2*E_*k/n),z) for x,z in pr for k in range(n)]; Fc=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pr)-1) for k in range(n)]; me=D.meshes.new('bowl'); me.from_pydata(Vv,[],Fc); bw=D.objects.new('bowl',me); C.collection.objects.link(bw); me.materials.append(mat('bowl',(.05,.42,.47),.22,0,.8)); [setattr(q,'use_smooth',True) for q in me.polygons]; q=bw.modifiers.new('s','SUBSURF'); q.levels=1; q.render_levels=2
    # whipped cream filling
    bpy.ops.mesh.primitive_uv_sphere_add(radius=RB*.90,segments=64,ring_count=32,location=(0,YB,ZC-.010)); cr=C.object; cr.scale=(1,1,.20); cm=mat('cream',(.95,.92,.86),.45,0,.1,0,None,.3); cr.data.materials.append(cm); sb=cr.modifiers.new('s','SUBSURF'); sb.levels=1; sb.render_levels=2; tx=D.textures.new('cl','CLOUDS'); tx.noise_scale=.035; dp=cr.modifiers.new('d','DISPLACE'); dp.texture=tx; dp.strength=.005; [setattr(p,'use_smooth',True) for p in cr.data.polygons]
    Y0,Y1,H=.42,.165,.100; ramp(Y0,Y1,H,.07); sl=math.atan2(H,Y0-Y1)
    donut((.13,-.10,.013),.036,3); donut((.15,.09,.013),.036,4,(0,0,1)); egg((-.075,.150,.0185),(1.5,.2,.6)); egg((-.085,-.150,.0185),(1.5,.4,2),(.80,.66,.52)); donut((-.07,-.205,.013),.036,8)
    def jump(car,t0,v,vg,vz,g,land=None,x0=0,sir=None,tw=0,pk=.8):
        """t0 = frame at the lip, vg = speed on the ground, v = in the air"""
        p_=0
        for f in range(-1,N+2):
            t=(f-t0)/30
            if t<=0:
                y=Y1-vg*t; z=max(0,min(1,(Y0-y)/(Y0-Y1)))*H; u=sm((Y0+.05-y)/.09); car.place(f,(x0,y,z),0,pitch=-sl*u,dist=-y)
            else:
                y=Y1-v*t; z=H+vz*t-.5*g*t*t
                if land is not None and (getattr(car,'stuck',None) or (z<land and vz-g*t<0)):
                    if not getattr(car,'stuck',None): car.stuck=(f,y,z)
                    f1,y1,z1=car.stuck; u=(f-f1)/30; k=1-math.exp(-12*u); car.place(f,(x0,y1-.016*k,z1-.006*k),.10*math.sin(u*24)*math.exp(-4*u),pitch=p_+(.62-p_)*k+.03*S(f*1.7),dist=-y1+f*.04)
                elif land is None and z<0: car.place(f,(x0,y,0),0,q=-.16,dist=-y)
                else: p_=-sl*math.exp(-3.2*t)+pk*t*(1 if land is not None else .55); car.place(f,(x0,y,z),tw*t,roll=tw*t*.6,pitch=p_,dist=-y*2)
            car.em(f,7,2.5,sir)
    h=Car('red'); jump(h,8,.62,.95,.36,1.15)
    c=Car('cop',1); jump(c,17,.37,.80,.34,1.9,ZC+.006,.004,1.0,pk=1.5); fs=c.stuck[0]
    d=Car('cop',2); [ (d.place(f,(.012,.44+max(0,34-f)*.028,0),0,pitch=.13*math.exp(-6*max(0,f-34)/30)*math.cos(max(0,f-34)*.5)*(f>=34),dist=f*.028),d.em(f,7,2 if f<30 else 6,1.0)) for f in range(-1,N+2)]
    burst(30,fs,(0,c.stuck[1]-.03,ZC),cm,(.08,.45),(.45,1.35),(.002,.008),3,spread=2,jit=(.04,.05),fb=N+1); burst(16,fs+1,(0,c.stuck[1]-.05,ZC),cm,(.15,.6),(.4,1.0),(.003,.010),5,(3.4,6.0),1.5,jit=(.04,.02),fb=N+1)
    shoot(lambda f:(lambda u,v:((-.50+.02*v,.29-.29*u,.165+.015*v+shake((f-fs)/30,.006)),(0,.27-.272*u,.112-.014*v),(0,.27-.27*u,.09)))(sm((f-2)/20),sm((f-fs+6)/14)),-1,N)
