"""Fortnite Short, shots a..k (local frames)"""
from eg import *
def world_(y=1.0): setx(); back2(y)
PH=HF+.006      # storey pitch
UP=dict(R_=(-2.75,0,-.55),L_=(-2.75,0,.55))
def panic(f,p,yaw=0,**k): d=dict(R_=(-2.6+.5*S(f*2.3),0,-.6),L_=(-2.6+.5*S(f*2.3+2),0,.6),wide=.75,brow=1,mouth=(1.25,1.25),legs=(.5*S(f*2.2),-.5*S(f*2.2)),roll=.05*S(f*2.6)); d.update(k); return p,yaw,d
def pop_(o,f0,f,at,rot,drop=.05,z0=0):
    """building piece slams in: small and high -> full size with overshoot"""
    t=(f-f0)/3.5; on=t>0; hide(o,f,not on); u=back(min(1,max(0,t)),2.4); key(o,f,(at[0],at[1],at[2]+drop*(1-min(1,max(0,t)))**2),rot,(max(.05,u),)*3)
def dust(n,f0,pos,seed,fb,r=(.0008,.0024),sp=(.1,.5),up=(.1,.6)): burst(n,f0,pos,CM(),sp,up,r,seed,flat=False,fb=fb)
# a: a pea to the back of the head
def a(k=0):
    N=30; world_(1.05); day(); A_=Egg(); B_=Egg(True); s=straw(B_.t); s.location=(0,-.020,.0205); s.rotation_euler=(E_/2,0,0); B_.e['x']=0; pea=ball(.0050,(0,0,0),mat('pea',(.18,.55,.04),.35,0,.4),None); IM=5; P0=Vector((.052,.075,.034)); HB=Vector((-.012,-.142,.050)); A_.vis(A_.ck,-1,False)
    for f in range(-1,N+2):
        t=(f-IM)/30
        if f<IM: A_.walk(f,(-.012,-.165,0),.10,ph=f*.9+2,amp=.8,mouth=(.55,.7),brow=.25,look=(-.5,.2),lid=.72,tw=.05*S(f*.6))
        else:
            kn=math.exp(-7*t); wd=sm((f-IM-1)/3); pn=sm((f-20)/3); st=dict(pitch=.42*kn-.10*pn,q=.16*math.exp(-6*t)*math.cos(t*26)+.05*pn*S(f*2.6),wide=.35+.45*wd+.15*pn,brow=.6+.4*wd,mouth=(lerp(.55,1.35,pn),lerp(.35,1.35,pn)),look=(lerp(0,1,sm((f-12)/3))*(1-pn),0),R_=(lerp(.3,-2.6,pn)+.4*pn*S(f*2.4),0,-.5),L_=(lerp(.3,-2.6,pn)+.4*pn*S(f*2.4+2),0,.5),legs=(.45*pn*S(f*2.2),-.45*pn*S(f*2.2))); A_.place(f,(-.012,-.165-.012*(1-kn),0),.10-.12*sm(t*6),**st)
        A_.vis(A_.ck,f,f>=IM); u=(f-IM)
        if f<=IM: p=P0.lerp(HB,(f+7)/(IM+7)); p.z+=.012*S(E_*(f+7)/(IM+7))
        else: p=HB+Vector((.55*t,.10*t,.95*t-1.6*t*t))
        key(pea,f,p,(f,f*.7,0)); re=math.exp(-6*max(0,(f+7)/30)); lg=sm((f-9)/5); B_.place(f,(.058,.150,0),-.22,pitch=-.10*re,q=.06*S(E_*f/5)*lg,brow=-1,lid=.62,mouth=(.5,.3),R_=(-1.5,0,-.15),L_=(-1.45,0,.15))
    sparks(9,IM,tuple(HB),(.2,.6),(.1,.7),seed=2,life=7,m=mat('shc',(.95,.90,.82),.5,0,0,.6,(1,1,1)),fb=N+1)
    shoot(lambda f:(lambda u:((.012,-.415+.020*u+kshake(f,[(IM,.004)]),.092-.006*u),(.014-.010*u,0,.060),(-.01,-.18,.04)))(sm(f/28)),-1,N,40,7)
def kshake(f,L): return sum(shake((f-q)/30,a) for q,a in L)
# b: four walls and a floor in one second
def b(k=0):
    N=32; world_(1.05); day(); A_=Egg(); Y=-.10; W=[]
    for i,(sx,sy,an) in enumerate(SIDES): w=emp('w'); cracker(w,i in(0,1,3)); W.append((w,(sx*SZ*.5,Y+sy*SZ*.5,.0060),(0,0,an)))
    fl=waffle(); ORD=[(3,3),(1,7),(2,11),(0,15)]; w2=waffle(); L2=[(emp('w'),(sx*SZ*.5,Y+sy*SZ*.5,PH+.0060),(0,0,an)) for sx,sy,an in SIDES]; [cracker(w[0],i in(0,1,3)) for i,w in enumerate(L2)]
    for f in range(-1,N+2):
        pop_(fl,0,f,(0,Y,0),(0,0,0),.0); [pop_(W[i][0],t0,f,W[i][1],W[i][2],.07) for i,t0 in ORD]; pop_(w2,21,f,(0,Y,PH),(0,0,0),.0); [pop_(L2[i][0],t0,f,L2[i][1],L2[i][2],.07) for i,t0 in((3,24),(1,26),(2,28),(0,30))]
        j=(f-17)/6; h=.0065+(PH+.0)*sm(j*1.1)+.045*(4*j*(1-j) if 0<j<1 else 0); side=[(0,0),(-1.2,0),(1.2,0),(3.1,0),(0,0)][sum(f>=t for _,t in ORD)][0] if f<17 else 0; p,y,d=panic(f,(0,Y,h),0); d['tw']=.35*S(side)*(f<17); d['look']=(S(side),.2); d['q']=.05*S(f*2.5)+(.18 if 17<f<20 else 0); A_.place(f,p,y,**d); A_.vis(A_.ck,f,True)
    for i,t0 in ORD: x=W[i][1]; dust(7,t0+2,(x[0],x[1],.01),i,N+1)
    shoot(lambda f:(lambda u:((.09-.02*u,-.455-.055*u+kshake(f,[(t+2,.0045) for t in(3,7,11,15,21,24,26,28,30)]),.150+.050*u),(0,Y+.02,.070+.040*u),(0,Y-.03,.05)))(sm((f-10)/20)),-1,N,40,8)
# c: up
def cT():
    T=[]; t=0.; st=[4.2,3.8,3.2,2.8,2.4,2.0,1.8,1.6,1.4,1.2,1.1,1.0]
    for i in range(30): T.append(t); t+=st[min(i,len(st)-1)]
    return T
def c(k=0):
    N=38; world_(1.05); day(k=.9); T=cT(); A_=Egg(); NF=sum(t<N for t in T)+2; F=[]
    for i in range(NF+2): e,L=floor_(None,i*PH,seed=i); F.append((e,L))
    for i in range(0,NF+2,3): area((.35,-.45,i*PH+.1),(0,0,i*PH),.25,2.6,(1,.92,.80)); area((-.40,-.10,i*PH),(0,0,i*PH),.25,2.2,(.45,.35,1))
    def n(f): return 2+sum(min(1,max(0,(f-t)/2.2)) for t in T)
    for i,(e,L) in enumerate(F):
        t0=T[i-2] if i>=2 else -99
        for f in range(-1,N+2):
            v=(f-t0)/2.6; hide(e,f,v<=0) if i>=2 else None; u=back(min(1,max(0,v)),2.2); tw=0
            key(e,f,(0,0,i*PH),(0,0,(1-min(1,max(0,v)))*.8),(max(.05,u),max(.05,u),max(.05,min(1,max(0,v)))))
    for f in range(-1,N+2):
        z=n(f)*PH+.004; p,y,d=panic(f,(0,0,z+.012*abs(S(f*1.3))),.0); d['look']=(.6*S(f*1.1),-.9); A_.place(f,p,y,**d); A_.vis(A_.ck,f,True)
    shoot(lambda f:(lambda z,u:((.22-.46*u,-.56,z+.105),(0,0,z-.050),(0,-.04,z)))(n(f)*PH,f/N),-1,N,40,8)
# d: his face
def d(k=0):
    N=25; setx(); turned(lambda:back2(.85),E_); turned(lambda:day(),E_); B_=Egg(True); s=straw(None); s.rotation_mode='XYZ'
    for f in range(-1,N+2):
        u=sm((f-1)/16); w=sm((f-8)/8); B_.place(f,(0,0,0),E_+.12,pitch=-.52*u,wide=.75*w,brow=lerp(-1,1,sm((f-4)/7)),mouth=(lerp(.5,1.3,w),lerp(.3,1.9,w)),look=(0,.95*sm(f/8)),lid=lerp(.65,1,sm((f-3)/5)),R_=(-1.45*(1-w)-.1,0,-.2),L_=(-1.4*(1-w)-.1,0,.2),q=.05*w)
        t=max(0,f-11)/30; key(s,f,(.0+.02*t,.021+.10*t,max(.0030,.034+.02*u*0-1.9*t*t)),(-E_/2+.0-.55*u*0-1.0*t*3*(t<.13)-(.0 if t<.13 else .05),0,.12+t))
    sh=box((.30,.004,.30),(0,-.25,.55),mat('shd',(.01,.01,.01),.9),.001)
    for f in range(-1,N+2): key(sh,f,(-.05,-.26,1.05-.62*sm((f-4)/14)))
    shoot(lambda f:(lambda u:((-.055+.03*u,.265-.028*u,.040),(0,0,.052),(0,.01,.045)))(f/25),-1,N,36,5.6)
def tower(NF,at=(0,0),sign=9,top=True):
    F=[floor3(None,i*PH,i,top) for i in range(NF)]; [setattr(e,'location',(at[0],at[1],i*PH)) for i,(e,_) in enumerate(F)]; r=emp('tw',None,(at[0],at[1],0)); sg=hotel(r,sign*PH+.03) if sign else None; sg and setattr(sg,'scale',(1.45,)*3); te=terrace(r,NF*PH) if top else (None,None); return F,sg,te
def tlights(NF,at=(0,0)):
    for i in range(0,NF,4): area((at[0]+.45,at[1]-.55,i*PH+.15),(at[0],at[1],i*PH),.30,5,(1,.92,.80)); area((at[0]-.50,at[1]-.10,i*PH),(at[0],at[1],i*PH),.30,4,(.45,.35,1))
# e: five stars
NT=20
def e_(k=0):
    N=33; world_(1.15); day((0,0,0),.9); F,sg,(te,lo)=tower(NT,(0,.10),7); tlights(NT,(0,.10)); B_=Egg(True)
    for f in range(-1,N+2): B_.place(f,(.105,-.135,0),E_-.42,pitch=-.55,q=.02*S(f*.5),wide=.7,brow=1,mouth=(1.2,1.6),look=(0,1),R_=(-.1,0,-.2),L_=(-.1,0,.2))
    for i in range(3): pass
    shoot(lambda f:(lambda u:((.10-.16*u,-.62-.03*u,.060),(.010*(1-u),.10,lerp(.30,.50,u)),(0,.05,.4)))(sm((f-3)/26)),-1,N,19,11)
def cup(p=None):
    e=emp('cup',p); lathe([(.0002,0),(.0058,0),(.0078,.0150),(.0084,.0152),(.0084,.0140)],mat('cupm',(1,.80,.10),.25,0,.8),e,28,cap=False); lathe([(.0002,.0134),(.0076,.0134)],mat('juice',(1,.35,.05),.15,0,.6),e,28,cap=False); s=straw(e,.030,.0010); s.location=(.002,.001,.004); s.rotation_euler=(.30,.12,0); return e
Zr=.40
def lying(A_,f,at,sip,look=(0,0),lid=1,**k):
    d=dict(pitch=-.72,R_=(-1.72+.22*(1-sip),0,.62*sip-.1),L_=(-2.95,0,.75),legs=(-1.25,-1.45+.16*S(f*.42)),look=look,lid=lid,brow=.2,mouth=(.55,.35+.35*S(f*1.4)*sip),q=.012*S(f*.4)); d.update(k); A_.place(f,at,0,**d)
# f: meanwhile on the roof
def f_(k=0):
    N=37; world_(.95); day((0,0,Zr),1.0); r=emp('r',None,(0,0,0)); te,lo=terrace(r,Zr,.80); A_=Egg(); cu=cup(A_.hd[0]); cu.location=(0,-.004,-.004)
    [setattr(floor3(None,Zr-PH*(i+1),i)[0],'scale',(.8,.8,1)) for i in range(4)]
    for f in range(-1,N+2):
        sp=sm((f-10)/5)*(1-sm((f-27)/5)); lying(A_,f,(.030,-.024,Zr+.0085),sp); A_.vis(A_.sg,f,True); A_.vis(A_.pl,f,True); A_.vis(A_.ck,f,True); key(cu,f,None,(1.72-.22*(1-sp)+.72-.25*sp,0,0))
    shoot(lambda f:(lambda u:((-.045+.035*u,-.445+.020*u,Zr+.125-.010*u),(.004,.0,Zr+.056),(.03,-.02,Zr+.04)))(f/37),-1,N,40,7)
# g: he pulls ONE cracker out of the bottom
def g(k=0):
    N=43; world_(1.05); day(); F,_,_2=tower(6,(0,.06),0,False); B_=Egg(True); w=F[0][1][4]; w.hide_render=True; [setattr(q,'hide_render',True) for q in w.children_recursive]; cr=emp('cr'); c1=cracker(cr); GX,GY=.078,-.050; cr0=Vector((0,.06-SZ*.5,.0060)); bm=[]
    for i in range(3): bm.append(None)
    for f in range(-1,N+2):
        u=min(1,max(0,(f+1)/13)); x=lerp(.175,GX,u); y=lerp(-.105,GY,u); lk=sm((f-14)/3)*(1-sm((f-21)/3)); gr=sm((f-20)/3); pl=sm((f-24)/4); bt=[30,34.5,39]; ch=sum(math.exp(-((f-b)/1.1)**2) for b in bt); yaw=lerp(-1.15,-.15,max(lk,pl))
        if u<1: B_.walk(f,(x,y,0),-1.15,ph=f,brow=-.8,lid=.8,look=(.0,.5),mouth=(.6,.25))
        else: B_.place(f,(x,y,0),yaw,brow=(.9*lk-.6*(1-lk)*(1-pl)+.5*pl),lid=lerp(.8,.62,lk) if f<30 else .75,look=(0,.1*lk),mouth=(lerp(.7,1.0,pl),max(.25,.25+1.4*ch) if f>27 else .25),q=.05*spring((f-13)/30,4,7)+(.04*S(f*1.5) if f>31 else 0),R_=(lerp(-.2,-1.45,gr),0,lerp(-.3,-.15,gr)),L_=(lerp(-.2,-1.45,gr),0,lerp(.3,.15,gr)),pitch=.10*gr*(1-pl)-.06*pl)
        hd=Vector((GX-.004,GY-.029,.012)); p=cr0.lerp(hd,pl)+Vector((0,-.030*S(E_*pl),.006*S(E_*pl))); nb=sum(f>=b for b in bt); key(cr,f,p+Vector((0,0,.004*ch)),(.12*pl,0,-.15*pl),(lerp(1,.62,pl),1,lerp(1,.62,pl)*(1-.24*nb)))
        wb=.0016*S(f*2.1)*sm((f-26)/8); [key(e,f,(wb*i*i*.35,.06,i*PH-(0)),(0,wb*i*2.2,0)) for i,(e,_) in enumerate(F)]
    for b in (30,34.5,39): burst(9,b,(GX-.002,GY-.034,.036),CM(),(.08,.35),(.05,.5),(.0007,.0020),int(b),flat=False,fb=N+1)
    shoot(lambda f:(lambda u:((.070-.02*u,-.500+.060*u,.100-.012*u),(.012+.018*u,0,.086-.014*u),(.05,-.06,.04)))(sm((f-10)/20)),-1,N,40,7)
# h: gravity
def h(k=0):
    N=34; world_(1.15); day((0,0,0),.9); AT=(0,.10); F,sg,(te,lo)=tower(NT,AT,7); tlights(NT,AT); B_=Egg(True); r=random.Random(9); lo.hide_render=True; [setattr(q,'hide_render',True) for q in lo.children_recursive]; w0=F[0][1][4]; w0.hide_render=True; [setattr(q,'hide_render',True) for q in w0.children_recursive]  # the cracker he ate in g stays gone
    for i,(e,L) in enumerate(F):
        t0=5+i*.42; lay=r.uniform(-1,1)
        for q_,o in enumerate(L):
            home=o.location.copy(); hr=o.rotation_euler.copy(); a=r.uniform(0,TAU); v=Vector((math.cos(a)*r.uniform(.12,.55),S(a)*r.uniform(.12,.45)-.10,r.uniform(-.1,.35))); w=(r.uniform(-9,9),r.uniform(-9,9),r.uniform(-6,6)); H=i*PH+home.z
            for f in range(-1,N+2):
                t=(f-t0)/30
                if t<0: wb=.0035*S(f*1.9)*sm((f+2)/6)*i/6; key(o,f,home+Vector((wb,0,0)),hr); continue
                p=home+v*t+Vector((0,0,-2.6*t*t)); g_=p.z+i*PH
                if g_<.006: T=math.sqrt(max(0,(H-.006+max(0,v.z)*.2)/2.6)); T=min(T,t); p=home+v*T*1.05; p.z=.006+.004*(q_%3)-i*PH; key(o,f,p,(hr[0]+E_/2*(1 if q_>2 else 0),0,hr[2]+w[2]*T*.4)); continue
                key(o,f,p,(hr[0]+w[0]*t,hr[1]+w[1]*t,hr[2]+w[2]*t))
    for ob,sp in((sg,.9),(te,1.6)):
        z0=ob.location.z
        for f in range(-1,N+2): t=max(0,f-6)/30; key(ob,f,(ob.location.x if f<0 else .18*t*(1 if ob is te else -1),(-SZ*.62 if ob is sg else 0)-.12*t,max(.03,z0-2.6*t*t)),(sp*t*1.2,sp*t*(1 if ob is te else -.8),0))
    for f in range(-1,N+2): ch=abs(S(f*.75)); B_.place(f,(.080,-.255,0),-.25,brow=.45,lid=.62,mouth=(.85,.25+.55*ch),q=.035*S(f*1.5),R_=(-1.3,0,-.1),L_=(-1.3,0,.1),look=(.0,0))
    L_=smoke(10,4); [puff(L_,f,(0,.02,.0),sm((f-14)/8),22,.22,2.6,.22,.45) for f in range(-1,N+2)]
    shoot(lambda f:(lambda u:((-.06+.05*u,-.655+.0*u+kshake(f,[(12,.005),(17,.006),(22,.006),(27,.004)]),.075+kshake(f,[(14,.005),(20,.006),(25,.004)])),(.0,.10,lerp(.50,.22,u)),(0,.0,.2)))(sm((f-4)/16)),-1,N,19,11)
# i: still sipping
def i_(k=0):
    N=28; world_(.95); day((0,0,Zr),1.0); r=emp('r',None,(0,0,0)); te,lo=terrace(r,Zr,.80); [setattr(o,'hide_render',True) for o in te.children_recursive if o is not lo and o not in list(lo.children_recursive)]; A_=Egg(); cu=cup(A_.hd[0]); cu.location=(0,-.004,-.004); G=glasses(); G.hide_render=False; lp=lo.location.copy()
    A_.vis(A_.pl,-1,True); A_.vis(A_.ck,-1,True)
    for f in range(-1,N+2):
        dr=max(0,f-20)/30; dz=-(1.2*dr+6.5*dr*dr); sp=1-sm((f-4)/3); dn=sm((f-7)/3)*(1-sm((f-13)/3)); up=sm((f-14)/3); lying(A_,f,(.030,-.024,Zr+.0085+dz),sp,look=(.0,-1*dn+.1*up),wide=.55*up,lid=1,pitch=-.72+.42*max(dn,up),mouth=(.6,.3+.25*up),brow=.2+.8*up,legs=(-1.25-.1*dn,-1.35)); A_.vis(A_.sg,f,f<8); key(cu,f,None,(1.72-.22*(1-sp)+.72-.25*sp,0,0)); key(lo,f,lp+Vector((0,0,dz)),(.02*S(f*.6),.02*S(f*.5),0))
        g2=max(0,f-24)/30; hide(G,f,f<8); u=sm((f-8)/4); key(G,f,(.030,-.040-.012*u,Zr+.055+.022*u-6*g2*g2),(-.3+.2*u,0,0))
    cr=[]; 
    for q in range(9): x=random.Random(q); w=cracker(None,False); [key(w,f,(x.uniform(-.13,.13) if f<-5 else w.location.x,w.location.y,Zr+.30-(f+q*2)*.06),(f*.5+q,f*.3,q)) for f in range(-1,N+2)] if False else setattr(w,'hide_render',True)
    shoot(lambda f:(lambda u:((-.010+.010*u,-.425+.02*u,Zr+.115-.004*u),(.004+.014*u,.0,Zr+.056),(.03,-.02,Zr+.04)))(f/28),-1,N,40,7)
# j: breakfast
def pitch_pan(): pn=pan(); return pn
def j(k=0):
    N=30; world_(1.0); day(); pn=pan(); PX=(-.012,-.03,0); FR,yo=fried(); G=glasses(); A_=Egg(); IM=4; h0=mat('ringm',(1,.25,.03),.5,0,0,3,(1,.14,.01)); torus(.050,.0022,h0,None,(PX[0],PX[1],.0015))
    for f in range(-1,N+2):
        t=(f-IM)/30; b=math.exp(-8*t)*math.cos(t*28) if t>=0 else 0; key(pn,f,(PX[0],PX[1],.006-.004*b*(t>=0)),(.03*b,.02*b,E_/2-.42)); hide(FR,f,t<0); u=back(min(1,max(.05,t*7.5)),2.6); key(FR,f,(PX[0],PX[1],.010),(0,0,.4),(u,u,1+.8*math.exp(-9*max(0,t)))); key(yo,f,None,None,(1+.06*b,1+.06*b,.72*(1-.38*b)))
        hide(A_.e,f,t>=0); 
        if t<0: A_.place(f,(PX[0],PX[1],.02+.10*(-t*30)),.2,wide=.9,brow=1,mouth=(1.3,1.5),**UP)
        t2=(f-13)/30; b2=math.exp(-8*t2)*math.cos(t2*30) if t2>=0 else 0; key(G,f,(PX[0]+.001,PX[1]-.0165,.0325+(.115*max(0,13-f)/3 if t2<0 else .003*abs(b2))),(-.42+.12*b2,.05*b2+(.25*(13-f)/6 if t2<0 else 0),0),(1.12,)*3)
    drp=mat('fwh2',(.95,.94,.90),.28,0,.6); burst(16,IM,(PX[0],PX[1],.02),drp,(.2,.6),(.4,1.1),(.0012,.0032),4,flat=False,fb=N+1)
    L=smoke(9,3); [puff(L,f,(PX[0],PX[1]+.01,.020),sm((f-6)/6),24,.17,1.5,.05,.42) for f in range(-1,N+2)]
    shoot(lambda f:(lambda u:((.06-.05*u,-.400+.03*u+kshake(f,[(IM,.006),(13,.003)]),.300-.03*u+kshake(f,[(IM,.006)])),(.0,PX[1]+.030,.030),(PX[0],PX[1]-.01,.03)))(sm(f/28)),-1,N,40,7)
# k: flip
def k_(k=0):
    N=30; world_(1.05); day(); pn=pan(); FR,yo=fried(); G=glasses(yo.parent); G.location=(.0,-.0165,.0225); G.rotation_euler=(-.42,0,0); G.scale=(1.12,)*3; B_=Egg(True); PV=Vector((.0,.03,0)); BX=(.0,.190); GO=17
    # he stands behind the pan, handle towards him
    CP=Vector((0,-.44,.245)); [setattr(waffle(),'location',(0,.190,q*.0063)) for q in range(4)]
    for f in range(-1,N+2):
        h_=abs(S(E_*f/7.5)); dn=1-sm((f-9)/3); cr=sm((f-10)/4)*(1-sm((f-GO+2)/3)); up=sm((f-GO+2)/3); tilt=.10*cr-.62*up+.30*sm((f-GO-3)/5)*up; hx=.010*S(E_*f/7.5)*dn
        B_.place(f,(BX[0]+hx,BX[1],.0255+.016*h_*dn),0,roll=.22*S(E_*f/7.5)*dn,q=-.14*cr+.12*up*(1-sm((f-GO-2)/5))+.05*h_*dn,brow=.5-1.1*cr,mouth=(1.2,.9 if f<9 else .5+.7*up),lid=.85,look=(0,-.6),R_=(lerp(lerp(-1.25,-2.6,h_),-1.3,1-dn)-.8*up,0,-.35*dn+.25*(1-dn)),L_=(lerp(lerp(-1.25,-2.6,1-h_),-1.3,1-dn)-.8*up,0,.35*dn-.25*(1-dn)),pitch=.15*cr-.15*up)
        # pan turns about the grip end
        key(pn,f,(PV.x,PV.y-.01*cr,.004+.055*up*(1-.4*sm((f-GO-3)/5))-.0*cr),(tilt,0,E_/2)); t=(f-GO)/11
        if t<=0: key(FR,f,(PV.x,PV.y-.01*cr,.010+.055*up),(tilt,0,.0+.03*S(f)),(1,1,1+.06*S(f*2)*dn))
        else: u=min(1,t); P=Vector((PV.x,PV.y,.065)).lerp(CP+Vector((0,.030,-.002)),u**1.3); P.z+=.075*4*u*(1-u); key(FR,f,P,(lerp(tilt,-(TAU-.35-E_/2)-.0,u) if 0 else lerp(-.3,E_/2-TAU-.25,u),0,.0),(1,1,1))
    shoot(lambda f:(lambda u:((CP.x+.03*(1-u),CP.y-.03*(1-u),CP.z+.01*(1-u)),(0,.10,.058),(0,.05,.03)))(sm(f/16)),-1,N,40,8)
B={'a':a,'b':b,'c':c,'d':d,'e':e_,'f':f_,'g':g,'h':h,'i':i_,'j':j,'k':k_}
SEG=[('a',0,0,30,0),('b',30,0,32,0),('c',62,0,38,0),('d',100,0,25,0),('e',125,0,33,0),('f',158,0,37,0),('g',195,0,43,0),('h',238,0,34,0),('i',272,0,28,0),('j',300,0,30,0),('k',330,0,30,0)]
