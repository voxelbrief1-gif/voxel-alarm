"""Elden Ring Short, shots a..j (local frames)"""
from kn import *
LIT=glow4
def st_(): neon((1,.50,.10),(1,.72,.30),5,4); stage(tint=(.50,.31,.20))
def base(y=1.0): st_(); backdrop(y)
R90=math.radians
idle=dict(L_=(-.9,0,.45),back=.15,**arm(-75,8))
def kshake(f,L): return sum(shake((f-q)/30,a) for q,a in L)
# ---- a: 45 f. toast rains, he runs, he rolls
def a(k=0):
    N=45; base(1.05); LIT((0,.05,0)); T=Toaster(); T.e.location=(.0,.235,0); K=Knight(); 
    shots=[(-7,5,(-.078,.035)),(4,14,(-.036,-.018)),(14,23,(.022,-.066))]
    for f in range(-1,N+2):
        rec=sum(math.exp(-9*(f-s)/30)*math.cos((f-s)*.9) for s,_,_ in shots+[(20,0,0)] if f>=s); T.place(f,(0,0,0),(-.05*rec,0,0),(1+.05*rec,1,1-.07*rec),lev=1-.9*max(0,rec),glow=1+rec,look=(lerp(-.6,.5,sm(f/30)),-.8),brow=1)
        u=f/26; x=lerp(-.040,.040,min(u,1)); y=lerp(-.055,-.165,min(u,1)); yaw=.62
        if f<26: K.run(f,(x,y,0),yaw,ph=f+1.5,lean=.34,head=(-.25,0,-.55+.1*S(f)))
        else:
            v=min(1,(f-26)/13); p_=TAU*sm(v)*1.0; sq=-.30*S(E_*v); d=.040*sm(v); xx=x+d*S(yaw); yy=y-d*math.cos(yaw); st=(f-39)/30
            pose=dict(pitch=.34*(1-v)+p_,q=sq+(land_(st,.20) if st>0 else 0),legs=(-1.5*S(E_*min(1,v*1.0)),-1.3*S(E_*min(1,v))),L_=(-1.6,0,.3),back=.9*(1-v)+.4,head=(.5*S(E_*v),0,-.3*v),**arm(-80,20)); K.place(f,(xx,yy,.004*S(E_*v)-.012*S(E_*v)),yaw,**pose)
    for i,(s,l,b) in enumerate(shots): o=toast(); tstick(o,s,l,(.0,.235-.026*(1 if i%2 else -1),.17),b,yaw=.5+.35*i,tilt=.75-.2*i,spin=2,fb=N+1); crumbs(16,l,(b[0],b[1],.006),i,fb=N+1)
    # the fourth goes over him, past the lens
    o=toast()
    for f in range(-1,N+2):
        t=(f-20)/30; hide(o,f,t<0); p=Vector((.0,.21,.17))+Vector((.22,-1.02,.62))*max(0,t)+Vector((0,0,-1.10*max(0,t)**2)); key(o,f,p,(7*max(0,t)+.6,3.0*max(0,t),.4))
    shoot(lambda f:(lambda u,w:((.035-.010*u+.022*w+kshake(f,[(5,.003),(14,.004),(23,.005)]),-.445-.045*u-.105*w,.092+.012*u+.006*w),(-.004+.022*u+.006*w,.02,.086),(lerp(-.05,.07,u),lerp(-.055,-.2,u),.04)))(sm(f/40),sm(max(0,f-23)/14)),-1,N,38,8)
# ---- b: 35 f. three hits on the face
HITS=(7,14.5,22)
def b(k=0):
    N=35; st_(); turned(lambda:(backdrop(.95),LIT((0,0,0),1.05)),-R90(52)); T=Toaster(); K=Knight()
    for f in range(-1,N+2):
        w=0; n=0
        for i,h in enumerate(HITS): w+=(f>=h)*math.exp(-8*(f-h)/30)*math.cos((f-h)*.95)
        T.place(f,(0,.010*max(0,w),0),(-.085*w,0,.05*w*(1 if f<14 else -1)),(1+.03*w,1,1-.05*w),glow=1+.6*w,eye=max(.15,1-1.1*max(0,w)),look=(.45,-.7),brow=-1.6*max(0,w)+.6)
        raise_=dict(pitch=-.22,q=.10,L_=(-1.2,0,.5),back=.35,legs=(-.5,.45),torso=(0,0,-.35),head=(-.35,0,.2),**arm(-165,-35)); hit=dict(pitch=.40,q=-.12,L_=(.5,0,.6),back=1.2,legs=(-.75,.65),torso=(0,0,.45),head=(-.30,0,-.2),**arm(-72,88))
        ks=[(-2,raise_,'s')]
        for i,h in enumerate(HITS): ks+=[(h-2.6,raise_,'s'),(h,hit,'f'),(h+2,hit,'l')]
        ks+=[(33,dict(raise_,q=-.10,pitch=.0),'s')]; p=poses(f,ks); z=0
        for i,h in enumerate(HITS):
            q=(f-(h-6))/6; z=max(z,(.030+.008*i)*4*q*(1-q) if 0<q<1 else 0)
        t=max(0,f-26)/30; K.place(f,(-.040+.012*S(f*.4)*0,-.128-.30*t*(1-t*.8),z+(.10*t*(.35-t)*4 if t<.35 else 0)),E_-.12,**p)
    for i,h in enumerate(HITS): sparks(22,h,(-.036,-.074,.062+.012*i),(.25,1.0),(-.1,1.0),(E_*1.02,TAU*.99),i,10,fb=N+1); crumbs(10,h,(.0,-.02,.165),i+9,fb=N+1,up=(.5,1.3),sp=(.1,.45))
    shoot(lambda f:(lambda u:((-.355+.02*u,-.520-.030*u+kshake(f,[(h,.006) for h in HITS]),.105+.01*u+kshake(f,[(h,.005) for h in HITS])),(-.014,-.050,.102),(-.03,-.10,.05)))(sm(f/34)),-1,N,40,7)
# ---- c: 25 f. low hero shot, he crouches and jumps
def c(k=0):
    N=25; st_(); turned(lambda:(backdrop(.85),LIT((0,0,0),1.05)),E_); K=Knight()
    A=dict(L_=(-.7,0,.55),back=.30,legs=(-.22,.22),head=(-.32,0,0),**arm(-172,-4)); Cr=dict(L_=(-.2,0,.9),pitch=.30,q=-.30,back=.1,legs=(-.6,.4),head=(-.62,0,0),**arm(-120,-20)); J=dict(L_=(-.4,0,1.0),pitch=-.10,q=.30,back=1.4,legs=(.5,.9),head=(-.5,0,0),**arm(-178,-6))
    for f in range(-1,N+2):
        p=poses(f,[(-1,dict(A,**arm(-95,25)),'s'),(5,A,'o'),(11,A,'l'),(16,Cr,'s'),(18,Cr,'l'),(20,J,'f'),(30,J,'l')]); t=max(0,f-18.5)/30; K.place(f,(0,-.0-.35*t,1.55*t),E_-.10 if 0 else E_,**p)
    g=mat('glint',(1,1,1),.3,0,0,40,(1,.95,.85)); q=emp('gl'); [loft([((0,0,-L),.0001,.0001),((0,0,0),.0011,.0011),((0,0,L),.0001,.0001)],g,q,8).__setattr__('rotation_euler',(0,ro,0)) for ro,L in((0,.022),(E_/2,.022),(E_/4,.010),(-E_/4,.010))]
    for f in range(-1,N+2): u=(f-6)/6; key(q,f,(-.020,.030,.150),(0,.6*u,E_),(max(.001,S(E_*u) if 0<u<1 else .001),)*3)
    crumbs(10,18.5,(0,0,.003),4,fb=N+1,sp=(.15,.5),up=(.1,.4)); shoot(lambda f:(lambda u:((.045-.02*u,.255-.012*u,.030),(.0,0,.083+.030*sm((f-17)/7)),(0,0,.06)))(f/25),-1,N,34,6)
# ---- d: 27 f. slow motion over the glowing slots
def d(k=0):
    N=27; base(1.05); LIT((0,.05,.03)); T=Toaster(); K=Knight(); [T.place(f,glow=1.7+.3*S(f*.5),look=(0,1.0),brow=-1.0,eye=1) for f in range(-1,N+2)]
    U=dict(L_=(-1.2,0,1.0),pitch=.10,back=1.3,legs=(.7,-.5),head=(.25,0,0),**arm(-176,-8)); Dn=dict(L_=(-2.2,0,.7),pitch=.35,back=1.8,legs=(.8,.5),head=(.45,0,0),**arm(-105,172)); St=dict(L_=(-1.15,0,.35),pitch=.30,q=-.16,back=.7,legs=(-.25,.3),head=(.40,0,0),**arm(-70,168))
    zt=T.Z+T.H; TP=(0,-.052,zt+.001)
    for f in range(-1,N+2):
        p=poses(f,[(-1,U,'s'),(8,dict(U,pitch=-.15),'s'),(17,Dn,'s'),(22,Dn,'l'),(24,St,'f'),(30,St,'l')]); v=max(0,min(1,(f+4)/28)); w=v+.105*S(TAU*v)          # hangs at the top
        x=lerp(-.070,TP[0],sm(min(1,w*1.05))); y=lerp(-.17,TP[1],min(1,w)); z=lerp(.10,TP[2],w)+.175*4*w*(1-w)*.72; K.place(f,(x,y,z) if v<1 else TP,E_-.15*(1-v)+.0,wv=f*.9,**p)
    sparks(16,24,(0,-.026,zt),(.1,.5),(.3,1.0),seed=3,fb=N+1); shoot(lambda f:(lambda u:((.13-.05*u,-.565+.05*u+0,.350-.02*u+kshake(f,[(24,.004)])),(-.008+.012*u,-.02,.252-.050*u),(0,-.05,.20)))(sm(f/26)),-1,N,40,6)
# ---- e+f: 51 f. tink. oh. ZAP
def ef(k=0):
    N=51; Z0=18; base(1.05); LIT((0,.0,.12)); T=Toaster(); K=Knight(); X=Knight('x'); SK=Skel(X); zt=T.Z+T.H; TP=(0,-.052,zt+.001)
    St=dict(L_=(-1.15,0,.35),pitch=.30,q=0,back=.35,legs=(-.25,.3),**arm(-70,168)); bl=mat('eyeblink',(.3,.3,.33),.3,1)
    lz=area((.10,-.25,.34),(0,-.04,.2),.12,0,(.35,.60,1)); 
    for f in range(-1,N+2):
        zz=f>=Z0; t=(f-Z0)/30; j=S(f*2.9)*.5+S(f*5.1+1)*.5
        hd=poses(f,[(-1,dict(head=(.40,0,0)),'s'),(4,dict(head=(.42,0,0)),'s'),(7.5,dict(head=(.10,.10,2.55)),'s'),(12,dict(head=(.10,.10,2.55)),'l'),(14.5,dict(head=(.35,0,.1)),'s'),(17,dict(head=(.35,0,.1)),'l')])['head']
        if not zz: st=dict(St); st['q']=land_((f+3)/30,.16); st['head']=hd; K.place(f,TP,E_+.35,**st); T.place(f,glow=1.5,look=(0,1),brow=-1.4)
        else:
            st=dict(L_=(-1.9+.5*S(f*3.3),0,1.1+.3*j),pitch=.10+.10*j,q=.10+.10*S(f*2.4),back=1.0+.6*S(f*2.7),legs=(.35*S(f*3.1),.35*S(f*3.1+2)),head=(-.35+.2*j,.25*S(f*2.6),.2*j),**arm(-70+8*j,168)); T.place(f,(.002*j,0,.002*abs(j)),(0,.02*j,0),(1+.012*j,1,1-.012*j),glow=2.4+j,eye=1.9,look=(.3*j,.2),brow=1.2+.3*j,mouth=2.2)
            for q in(K,X): q.place(f,(TP[0]+.0022*j,TP[1],TP[2]+.004+.003*abs(j)),E_+.35+.25*j if 0 else E_+2.6,**st)
        xr=zz and (int((f-Z0)//4)%2==0); K.show(f,not xr); X.show(f,xr); SK.show(f,xr); lz.data.energy=(6.5+1.5*j) if zz else 0; lz.data.keyframe_insert('energy',frame=f)
    r=random.Random(4)
    for i in range(16):
        for h in range(3):
            a=(r.uniform(-.03,.03),TP[1]+r.uniform(-.01,.02),zt+r.uniform(.02,.09)); q=r.uniform(0,TAU); L=r.uniform(.05,.10); b=(a[0]+L*math.cos(q),a[1]+L*.4*S(q)-.01,a[2]+L*S(q)*.9) if h<2 else (r.uniform(-.09,.09),-.066,r.uniform(.05,.15)); bolt(a,b,Z0+i*2,7,.011,i*7+h,.0010,fb=N+1)
    for i in range(5): sparks(9,Z0+2+i*6,(0,-.026,zt),(.2,.8),(.4,1.4),seed=i,fb=N+1)
    L=smoke(7)
    for f in range(-1,N+2): puff(L,f,(0,-.03,zt+.02),sm((f-Z0-8)/10),26,.13,1,.03,.4)
    shoot(lambda f:(lambda u,z:((.045-.02*u-.0*z,-.535-.03*u-.020*z+.0025*z*S(f*3.7),.262+.0025*z*S(f*4.3)),(.0,-.045,.196+.004*z),(0,-.055,.21)))(sm(f/17),sm((f-Z0)/3)),-1,N,40,6)
# ---- g: 47 f. ding: two slices and one toasted knight
def g(k=0):
    N=47; base(1.0); LIT((0,.0,.0)); T=Toaster(); T.e.location=(0,.16,0); K=Knight('soot',shield=False,weapon=False); zt=T.Z+T.H; o1,o2=toast(),toast(); fo=fork(mat('soot',(.018,.016,.015),.85))
    for f in range(-1,N+2):
        w=(f>=3)*math.exp(-7*(f-3)/30)*math.cos((f-3)*.85); smug=sm((f-26)/6); T.place(f,(0,0,0),(-.0*w,0,.012*S(f*1.1)*smug),(1-.05*w,1,1+.09*w),lev=0 if f<3 else back(min(1,(f-3)/4)),glow=2.0-1.6*sm((f-3)/8),look=(.0,-1.0*smug),brow=.2+.4*smug,eye=1)
        # knight: out of the slot, one lazy turn, flat on his face in front
        t=(f-3)/30; LT=.70; FY=-.105
        fr=dict(L_=(-.35,0,1.05),R_=(-.35,0,-1.05),legs=(.0,.0),spread=.22,back=.30,wv=0)
        if t<0: K.place(f,(0,.13,zt-.07),0,L_=(-2.9,0,.2),R_=(-2.9,0,-.2))
        elif t<LT: u=t/LT; z=lerp(zt-.05,.0,u)+.150*4*u*(1-u); K.place(f,(.012*S(u*E_),lerp(.13,FY,u**1.15),z),.12*u,pitch=TAU*u,q=.10*(1-u),**dict(fr,L_=(-1.0,0,1.3),R_=(-1.0,0,-1.3),back=.9))
        else:
            q=t-LT; h2=(f-36)/30; tp=max(0,f-41)/30; ti=min(1.45,9.5*tp*tp); K.place(f,(0,FY,0),.12,roll=.0,pitch=-.0,q=land_(q,.24)+(-.20*math.exp(-7*h2)*math.cos(h2*24)-.05 if h2>=0 else 0),torso=(0,0,.05*S(q*50)*math.exp(-5*q)),head=(.0,.10*spring(h2,4,6) if h2>0 else 0,0),**fr)
        bk=1-.93*(max(0,1-abs(f-29)/1.6)+max(0,1-abs(f-33)/1.6)); [key(D.objects[K.hm[n]],f,None,None,(1.35,.55,1.0*bk)) for n in('e0','e1')]
        # slices
        for o,sx,v,sp,LX in((o1,-1,1.95,4.2,-.074),(o2,1,2.5,-5.0,0)):
            tt=max(0,t)
            if o is o1: L_t=.86; u=min(1,tt/L_t); key(o,f,(lerp(-.03,LX,u),lerp(.134,.030,u),lerp(zt-.045,.0075,u)+.165*4*u*(1-u)),(lerp(0,E_*2.5,u),.0,.5*u))
            else: L_t=1.10; u=min(1,tt/L_t); on=u>=1; sq=math.exp(-10*max(0,tt-L_t))*math.cos(max(0,tt-L_t)*26)*on; key(o,f,(lerp(.03,.006,u),lerp(.186,FY+.004,u),lerp(zt-.045,.1010,u)+.190*4*u*(1-u)+.006*sq-.0035*on),(lerp(0,E_*2.5,u)+.05*sq+(-.05 if on else 0),.09*on+.05*sq,.3*u))
        key(fo,f,(lerp(.0,.080,min(1,max(0,t)/.95)),lerp(.13,-.075,min(1,max(0,t)/.95)),lerp(zt,.052,min(1,max(0,t)/.95))+.28*4*min(1,max(0,t)/.95)*(1-min(1,max(0,t)/.95))),(E_*(1+4*(1-min(1,max(0,t)/.95)))+(.13*math.exp(-6*(t-.95))*math.cos((t-.95)*55) if t>.95 else 0)+.12,.10,.3))
    L=smoke(7,5); [puff(L,f,(0,-.10,.02),sm((f-22)/6),34,.12,.8,.03,.42) for f in range(-1,N+2)]
    crumbs(14,24,(0,-.10,.01),2,fb=N+1); crumbs(20,36,(0,-.09,.05),3,fb=N+1); crumbs(14,3,(0,.14,zt),5,fb=N+1,up=(.8,1.7),sp=(.1,.5))
    shoot(lambda f:(lambda u:((.05*(1-u),-.530+.06*u+kshake(f,[(24,.003),(36,.006)]),.215-.045*u+kshake(f,[(3,.006),(24,.004),(36,.006)])),(0,.02,.176-.094*u),(0,-.03,.05)))(sm((f-6)/20)),-1,N,40,8)
# ---- i: 70 f. tea light, a new knight, 99 forks
def i_(k=0):
    N=70; st_(); turned(lambda:backdrop(1.0),0,(0,.1,0)); LIT((0,.0,0),.80); cd=Candle((.052,-.005,0)); K=Knight()
    r=random.Random(11); M=P_(); hm=helmet(P_('rust'),None,True,5); hm.location=(0,0,-9); F0=fork(); F0.location=(0,0,-9)
    def inst(src,at,rot,sc=1):
        e=emp('in',None,at,rot); e.scale=(sc,)*3
        for q in src.children_recursive:
            if q.type=='MESH': z=q.copy(); link(z,e); z.matrix_parent_inverse=Matrix(); z.matrix_basis=src.matrix_world.inverted()@q.matrix_world
        return e
    C.view_layer.update(); n=0; pts=[]
    for ring,(rad,cnt) in enumerate(((.115,7),(.185,11),(.265,15),(.350,19),(.44,22))):
        for q in range(cnt):
            a=lerp(-.35,E_+.35,(q+.5)/cnt)+r.uniform(-.08,.08); rr=rad*r.uniform(.92,1.08); x,y=rr*math.cos(a)*.95,rr*S(a)*.9+.015
            if abs(x-.052)<.03 and abs(y)<.03: continue
            rot=(E_+r.uniform(-.22,.22),r.uniform(-.24,.24),r.uniform(0,6.3)); inst(F0,(x,y,.052),rot); n+=1
            if (q+ring)%2==0 and abs(x)<.055+.16*(y+.12): inst(hm,(x,y,.066),(rot[0]-E_+r.uniform(-.3,.3),r.uniform(-.35,.35),r.uniform(-.8,.8)),.95)
    tt=toast()
    tt.location=(-.098,.035,.036); tt.rotation_euler=(.2,.75,.5)
    
    tt.hide_render=(k==0)
    for f in range(-1,N+2):
        fl=1+1.1*math.exp(-((f-6)/3.2)**2); cd.burn(f,1.15*fl,1+3.5*math.exp(-((f-6)/4)**2))
        g=sm((f-4)/6); st=(f-10)/30
        P0=dict(pitch=.25,q=-.25,L_=(-.3,0,.4),back=.2,head=(.6,0,0),**arm(-40,20)); P1=dict(q=0,L_=(-.55,0,.35),back=.18,head=(-.05,0,0),**arm(-70,6)); lk=lambda z,h=-.05:dict(P1,head=(h,0,z)); Sh=dict(q=.05,L_=(-.7,0,1.25),torso=(-.06,0,0),back=.15,head=(-.12,.28,0),R_=(-.7,0,-1.25),wp=(.75,0,0)); Go=dict(pitch=.16,q=-.10,L_=(-1.1,0,.4),legs=(-.55,.45),back=.5,head=(-.2,0,-.1),torso=(0,0,-.15),**arm(-92,55))
        p=poses(f,[(-1,P0,'s'),(5,P0,'l'),(11,dict(P1,q=.12),'o'),(14,P1,'s'),(18,P1,'l'),(22,lk(.85),'s'),(30,lk(.85),'l'),(34,lk(-.90),'s'),(41,lk(-.90),'l'),(45,Sh,'o'),(52,Sh,'l'),(57,Go,'o'),(75,Go,'l')]); K.place(f,(-.008,-.030,-.055*(1-g)+.030*S(E_*min(1,max(0,(f-4)/7)))*0),.0,sc=max(.02,.25+.75*back(min(1,max(0,(f-4)/7)),2.2)),**p)
        hide(K.e,f,f<4)
    sparks(26,5,(-.008,-.03,.03),(.1,.55),(.4,1.3),seed=8,life=16,fb=N+1,g=1.2); 
    cl=lambda f:((.045-.02*sm(f/30),-.330+.01*f/30,.090),(.012,-.01,.056),(0,-.03,.05)); wd=lambda f:(lambda u:((-.10+.11*u,-.520-.075*u,.185+.085*u),(.0,.03,.066-.006*u),(0,-.03,.05)))(sm((f-28)/36))
    shoot(wd if k else cl,-1,N,40,5.6 if k==0 else 9)
# ---- j: 60 f. again! toast into the lens
def j(k=0):
    N=60; base(1.05); LIT((0,.0,0)); T=Toaster(); T.e.location=(0,.20,0); K=Knight(); zt=T.Z+T.H; o1,o2,o3=toast(),toast(),toast(); SH=((13,24,(-.075,-.02),-.026),(24,34,(.080,.035),.026))
    for f in range(-1,N+2):
        w=sum((f>=s)*math.exp(-9*(f-s)/30)*math.cos((f-s)*.9) for s in(13,24,43)); an=sm((f-30)/9)*(f<43); T.place(f,(0,0,0),(-.06*w+.07*an,0,.05*S(f*2.4)*an),(1+.05*w+.03*an,1,1-.07*w-.06*an),lev=(1-sm((f-4)/4)) if f<13 else (.0 if f>43 and f<46 else 1-an if an else 1-.8*max(0,w)),glow=1+1.6*an+.6*w,look=(.0,-.75),brow=1.1,eye=1+.6*an,mouth=1+an)
        x=.030*S((f-4)/7.5) if f<40 else .030*S(36/7.5)*(1-sm((f-40)/6)); y=-.245+.0058*min(f,41); yaw=E_-.55*math.cos((f-4)/7.5)*(f<40)
        if f<41: K.run(f,(x,y,0),yaw,ph=f,lean=.36)
        else: v=min(1,(f-41)/7); K.place(f,(x,y+.028*v,0),E_,pitch=lerp(.36,-1.05,sm(v)),q=-.14*sm(v),legs=(-.9,-.35),L_=(-1.3,0,.6),back=.5,head=(.55*v,0,0),**arm(-100,20))
    for o,(s,l,b,oy) in zip((o1,o2),SH): tstick(o,s,l,(0,.20+oy,.17),b,yaw=.5,tilt=.7 if b[0]<0 else -.7,spin=2,fb=N+1); crumbs(14,l,(b[0],b[1],.006),s,fb=N+1)
    CP=Vector((.0,-.520,.150)); 
    for f in range(-1,N+2):
        t=(f-43)/15; hide(o3,f,t<0); u=max(0,t); a=Vector((0,.17,zt)); e=CP+Vector((0,.050,-.004)); u2=u**1.25; p=a.lerp(e,min(1.0,u2)); p.z+=.085*4*min(1,u2)*(1-min(1,u2)); key(o3,f,p,(lerp(-TAU*1.0,0,min(1,u)),0,lerp(1.6,0,min(1,u))))
    shoot(lambda f:(lambda u:((.03*(1-u)+CP.x,CP.y-.04*(1-u),CP.z+.02*(1-u)+kshake(f,[(24,.003),(34,.004),(43,.004)])),(0,.02,.078),(0,lerp(-.12,.05,u),.05)))(sm(f/40)),-1,N,40,9)
B={'a':a,'b':b,'c':c,'d':d,'e':ef,'g':g,'i':i_,'j':j}
SEG=[('a',0,0,45,0),('b',45,0,35,0),('c',80,0,25,0),('d',105,0,27,0),('e',132,0,51,0),('g',183,0,47,0),('i',230,0,28,0),('i',258,28,42,1),('j',300,0,60,0)]
