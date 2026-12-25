from stage import *
# S4 (90 frames): the disguise is a donut, and cops love donuts. sniff 16-34, freeze 34-42, sirens 42-52, hero panics 54, floors it 62, icing flies into the lens 72-89
N=90
def build(k=0):
    stage(); backdrop(.95); lights((0,-.05,0),1.0)
    g=Car('red',9); GE,GO,GS=glaze(g,2,190); X0,Y0=0,-.10
    donut((-.21,.22,.013),.036,3); donut((.180,.27,.013),.036,4)
    go=74
    def hy(f): t=max(0,f-go)/30; return Y0-(1.25*t*t+.10*t)
    for f in range(-1,N+2):
        u=(f-66)/30; t=(f-go)/30; gulp=-.10*math.exp(-7*u)*math.cos(u*22) if u>0 else 0; spin=0 if f<68 else (f-68)*.016
        look=.16*S((f-10)/5)*(1-sm((f-44)/5))*sm((f+1)/6); rev=(.012*S(f*2.9)*(66<f<go)); g.place(f,(X0+rev*.3,hy(f),0),look*.6,q=gulp+.02*S(E_*f/7.5)*(f<44),pitch=-.09*sm((f-67)/6)*(1-sm((f-go-10)/14)),roll=rev,dist=-hy(f)+spin); g.em(f,6 if f<54 else 10,2 if f<66 else 8)
        # icing: stays behind for a moment, peels up and flies over the car into the camera
        kf=max(0,f-(go+3))/30
        if kf==0: GE.location=(0,0,.0); GE.rotation_euler=(-.10*sm((f-go)/3),0,0); GE.scale=(1,1,1+.06*sm((f-go)/3))
        else:
            k_=kf; w=k_; slip=(Y0-hy(f)); GE.location=(.010*k_,min(.13,slip*.72)*(1-sm((k_-.30)/.45))-1.02*max(0,k_-.27)**1.35,.30*k_-.12*k_*k_); GE.rotation_euler=(-2.7*w,.5*w,.35*w); GE.scale=(1+.35*sm(k_/.4),1+.18*sm(k_/.4),1+.4*S(k_*17)*math.exp(-3*k_))
        for d_ in('location','rotation_euler','scale'): GE.keyframe_insert(d_,frame=f)
    # three cops, noses towards the donut car
    for i,(x,y,yw) in enumerate(((-.088,.085,.55),(.012,.150,-.05),(.104,.080,-.62))):
        c=Car('cop',i); x*=(1.75 if (k and i!=1) else 1); on=(56,53,59)[i]
        for f in range(-1,N+2):
            creep=(sm((f-6)/8)+sm((f-22)/6))*(.012,.022,.012)[i]*1.0; sn=0
            for b in ((25,29.5),(15,19,33),(28,32.5))[i]: tt_=(f-b)/30; sn+=(.13*math.exp(-9*tt_)*math.cos(tt_*26) if tt_>=0 else 0)
            hop_=0; r_=(f-on)/30; 
            if r_>0: hop_=max(0,.030*4*(r_/.27)*(1-r_/.27)) if r_<.27 else 0
            sq=(.16*S(min(1,r_/.27)*E_) if 0<r_<.27 else (-.16*math.exp(-9*(r_-.27))*math.cos((r_-.27)*24) if r_>=.27 else 0)); ch=max(0,f-(go+4+i*2))/30; cy=min(1.4*ch*ch*1.0,.30)+0
            dx,dy=S(yw),-math.cos(yw); c.place(f,(x+dx*creep-x*sm(ch/.4)*.35,y+dy*creep-cy,0),yw*(1-sm(ch/.3)*.8),pitch=sn*.8-.05*sm(ch/.2)*(1-sm((ch-.4)/.3)),q=sq,dist=-y+cy+creep,lift=hop_*.2); a=f>=on; c.em(f,2.2 if not a else 11,1.5,1.15 if a else 0)
    # a single sprinkle drops off, everyone hears it
    bpy.ops.mesh.primitive_cylinder_add(radius=.0012,depth=.0075,vertices=12); s_=C.object; s_.data.materials.append(mat('spr1',(.05,.62,.95),.3,0,.4)); fly(s_,41,(.034,-.135,.026),(.10,-.12,.22),(18,12,0),r=.0012,fb=N+1,g=2.4)
    burst(26,go+4,(0,Y0,.030),mat('icing',(.93,.20,.40),.22,0,.6,0,None,.25),(.2,.8),(.5,1.3),(.002,.006),4,(3.4,6.0),6,jit=(.03,.04),fb=N+1)
    fl=area((0,-.50,.16),(0,-.2,.05),.12,0,(1,.75,.8)); fl.data.energy=0; fl.data.keyframe_insert('energy',frame=80); fl.data.energy=5; fl.data.keyframe_insert('energy',frame=86)
    sh=lambda f: sum(shake((f-b)/30,.0022) for b in(61,64,67))
    def wide(f): u=sm(f/40); w=sm((f-go)/20); return (-.055+.055*w,-.455-.02*w+.035*u,.128-.012*u+sh(f)),(.0015,.02-.08*w,.070+.006*w),(0,lerp(-.02,hy(f)-.03,w),.04)
    def nose(f): u=(f-32)/30; return (.016-.010*u,-.225+.03*u,.090+sh(f)),(.010,.12,.050),(.012,.095,.035)      # over the icing at the middle cop
    shoot(nose if k else wide,-1,N,50 if k else 37.3,5 if k else 6.5)
