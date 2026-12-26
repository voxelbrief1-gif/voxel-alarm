# the shots of the long: what every spoken line shows. Each returns (world, state, camera, moving mesh, effects, wave)
from scn import *
DAYSKY=dict(bg=(.16,.40,.78),mc=(.45,.62,.85),hall=1.5); D=S(**DAYSKY); FL=S(wl=.17,murk=.30,bg=(.20,.38,.62),mc=(.45,.58,.76),hall=1.35); N=dict(NIGHT,wl=.17,murk=.75); N.setdefault('wilt',0.); N={**S(),**N}; DUSK=blend(FL,N,.55); DEAD=dict(N,wilt=60.); G2={**blend(FL,N,.42),'wl':.17,'ex':1.15,'bg':(.045,.075,.13),'mc':(.10,.15,.22),'hall':1.0}
K3=('ARES','ATHENA','POSEIDON'); K4=K3+('HADES',); K5=K4+('HELIOS',); K6=K5+('HERMES',); K7=K6+('HERA',); K8=K7+('ZEUS',)
def st(b,**k): d=dict(b); d.update(k); return d
def ob(*p): return cat([x for x in p if x is not None]) if any(x is not None for x in p) else None
def V3(*a): return np.array(a,'f8')
rim=lambda deg,r=11.65,z=.22:(r*math.cos(math.radians(deg)),r*math.sin(math.radians(deg)),z)
PX={'ARTEMIS':236,'APOLLO':258,'PERSEPHONE':280,'HEPHAESTUS':302}
SOUTH=tuple(('pl0_'+n,(*rim(a,11.95),1,math.radians(a)+math.pi/2)) for n,a in PX.items())
ATH=ll(23.70,37.95); ISL=[(ll(25.25,37.05)[0]+x,ll(25.25,37.05)[1]+y,a,v) for x,y,a,v in((-.55,-.55,.4,.10),(.25,-.75,2.6,.08),(-.1,.35,.1,.09),(.75,.1,3.6,.07),(-.9,.2,5.2,.08))]
BO=[(-2,-3.2,.5,.10),(2.2,-5.6,2.6,.10),(5.2,-1.6,1.4,.08),(-5.5,-3.8,.2,.10),(1.2,.9,.2,.09),(3.6,3.0,3.4,.08),(-1.4,-6.2,.1,.1)]
SEA=ll(25.2,38.6)
def kill(g,q,t0,frm,dead,s=.17,n=2.4,r=.95,z0=.35,h=1.6,at=None):
    "chains out of the dark hold the statue, then it goes to pieces"
    M_=MG(g) if at is None else at; c=M_[:3,3]; m=[breaking(g,q,t0,at)]
    if q<t0+.25: a=max(0,(q-t0)*3); p=coil(c,r*(1-.12*min(1,q/t0))+a*.4,c[2]+z0,c[2]+h,n,s,0); m+=[p,chain(frm,(c[0]+(frm[0]-c[0])*.08,c[1]+(frm[1]-c[1])*.08,c[2]+h),.35*(1-min(1,q/t0)),s,q,.05)]
    return cat(m)
def rs(g,k,z): a=math.radians(ANG[g]); return V3(11*math.cos(a)-math.sin(a)*k,11*math.sin(a)+math.cos(a)*k,z)
def front(g): a=math.radians(ANG[g]); return V3(-math.cos(a),-math.sin(a),0)
def hopecol(k): return dict(sky=(.12*k+.05,.24*k+.06,.44*k+.10))
def lamp(p,a,t): return sunhead().at(TR(*p,1.,a,.10*math.sin(t*2.3)))
def label(*l): return l
# ------------------------------------------------------------------ chapter 1
def p01a(u,q,d,t): g='POSEIDON'; w=world((off(g),)); fr=V3(-3.5,-1.5,3.2); return w,st(D,t=t),inward(g,6.1-.2*io(u),2.35,-1.7+.6*u,1.38,40),kill(g,q,.85,fr,1),[dust(g,q-.85)],None
def p01b(u,q,d,t): w=world(('POSEIDON',),'athens'); c=ll(24.6,36.75); k=.55+1.25*u; x,y=ATH; F=crowd(w.L2,(x-.02,y-.02),8,.22,0,2); return w,st(D,t=t,foam=.25),cm((x-.75,y+1.05,.60),(x+.25,y-.6,.16),(x-.55,y+.90,.52),(x+.25,y-.6,.20),u,34,.010),folk(w.L2,F,.12,t,(x+.6,y-2)),[],wv(w,t,c,k,.05,.56*min(1,.35+u),.24)
def p02a(u,q,d,t): return world(),st(D,t=t),orb((0,.6,.5),25-4.5*io(u),15,-108,-80,u,30,z1=12),boats(land(),BO,t),[],None
def p02b(u,q,d,t): w=world((),'isles'); x,y=ll(25.25,37.05); return w,st(D,t=t),cm((x-1.5,y-1.7,.62),(x+.1,y+.1,.05),(x+.7,y-1.6,.50),(x+.2,y+.3,.05),u,34,.014),boats(w.L2,ISL,t),[],None
def p02c(u,q,d,t): a=math.radians(152-104*io(u)); return world(),st(D,t=t),((1.2*math.cos(a),1.2*math.sin(a)+1,1.9),(11.95*math.cos(a),11.95*math.sin(a),2.35),36,0,None,.05),None,[],None
def p02d(u,q,d,t):
    P=[]; w=world(); g=['POSEIDON','HADES','ZEUS','HERA','HERMES']; X=[];
    for i,k in enumerate(g):
        a=P0(k,11.4,2.4); b=V3((i-2)*1.7,1.8+.3*i%2,.25); v=np.linspace(0,1,70); m=min(1,max(0,q*1.1-i*.18)); p=a+(b-a)*v[:,None]; p[:,2]+=1.5*np.sin(np.pi*v); X.append(p[v<=m])
    X=np.concatenate(X); return w,st(D,t=t,ex=.66),cm((0,-9.5,5.6),(0,6,.9),(0,-7.6,5.2),(0,6,1.0),u,34),None,[pts(X,.045,np.tile([1.9,1.35,.45,.45],(len(X),1)),True)] if len(X) else [],None
def p02e(u,q,d,t): return world(),st(D,t=t),cm((0,-21,14),(0,1,.3),(0,-20,13.5),(0,1.4,.3),u,32),boats(land(),BO,t),[shadow((0,-26+10*eo(u*1.2),-1),(0,1,-.40),13.)],None
def p02f(u,q,d,t): g='ARES'; return world(),st(D,t=t),inward(g,8.4,2.6,3.4-1.2*u,.9,42),chain(V3(-5.0,-9,5.5+.3*math.sin(t)),V3(-8.6+.4*io(u),-3.2,2.6),.9,.2,t,.05),[shadow(tuple(P0(g,5.5-1.6*io(u),-1.2)+V3(1.5,-3.8,0)),(-.92,.25,-.22),6.,.66)],None
def p03a(u,q,d,t): return world(),st(D,t=t),inward('ARES',6.7-.4*u,2.5,-1.4+1.2*u,1.12,42),None,[],None
def p03b(u,q,d,t):
    a=io((u-.42)/.45); r=np.random.default_rng(3); x0=V3(-8.45,-1.95,.0); n=700; m=[M('man1').at(TR(-8.6,-2.2,.30,.62,.2)),M('man2').at(TR(-8.55,-2.62,.30,.40,.2))] if a<.35 else []; w_=r.random(n); b=r.random(n)<.6
    p=np.stack([np.where(b,-8.6,-8.55)+r.normal(0,.07,n)+a*w_*1.2,np.where(b,-2.2,-2.62)+r.normal(0,.07,n)-a*w_*.5,.30+np.where(b,.62,.40)*r.random(n)+a*w_*1.1],1); al=min(1,a*4)*(1-max(0,a-.55)*2.2)
    s=st(D,t=t,ex=.66,sc=(3.2,2.0,1.2)); return world((),None,False,(('gplate',(-8.55,-2.4,.0,1.)),)),s,cm((-5.6,-3.7,1.35),(-9.3,-2.35,1.0),(-5.9,-3.5,1.25),(-9.3,-2.35,1.0),u,38,.02),ob(*m),([pts(p,.022,np.tile([.30,.27,.25,.9*al],(n,1)),False,False)] if a>0 else [])+[shadow((-4.4+1.0*(1-u),-4.8,-1.6),(-.95,.42,-.10),4.6,.6)],None
def p03c(u,q,d,t): g='ARES'; return world((off(g),)),st(D,t=t),inward(g,7.4,2.3,1.6-.4*u,.80,42),kill(g,q,.7,V3(-5,-10,4.5),1,.16,2.2,.72,.3,1.5),[dust(g,q-.7),shadow(tuple(P0(g,4.,-1.5)+V3(1,-4,0)),(-.92,.25,-.25),5.,.5)],None
def p03d(u,q,d,t): return world(('ARES',)),st(D,t=t),orb((0,.8,.3),23,11.5,-62,-74,u,32),boats(land(),BO,t+3),[],None
def p03e(u,q,d,t): w=world(('ARES',),'isles'); x,y=ll(25.25,37.05); return w,st(D,t=t+6),cm((x+.55,y-1.5,.62),(x-.10,y-.2,.08),(x+.30,y-1.45,.66),(x-.12,y-.2,.08),u,36,.012),boats(w.L2,[(x+.05,y-.75,2.4,.10),(x-.45,y-.45,.3,.07),(x+.55,y-.35,3.0,.06)],t+2,s=.24),[],None
def p04a(u,q,d,t): return world(('ARES',)),st(D,t=t),inward('ARES',4.15,1.9,-1.9+.9*u,-.08,42),None,[],None
def p04b(u,q,d,t): g='ARES'; w=world((off(g),),None,False,(('throne',(*P0(g),1,math.radians(ANG[g])+math.pi/2)),)); return w,st(D,t=t),inward(g,7.0,2.6,2.4-1.0*u,.70,40),coil(P0(g)+V3(0,0,0),1.06,1.45,2.0,1.6,.17,.6),[shadow(tuple(P0(g,6.2,-1.)+V3(.6,-1.,0)),(-.97,.22,-.12),4.4,.72,ch=True)],None
def p04c(u,q,d,t): g='ARES'; return world(('ARES',)),st(D,t=t,ex=.80-.25*u),inward(g,3.1-.6*io(u),1.05,.15-.1*u,-.60,42,.02),None,[],None
def p04d(u,q,d,t):
    g='ARES'; r=np.random.default_rng(4); n=360; c=P0(g,10.9,.25); a=min(1,q/1.2); w_=r.random(n); p=np.stack([c[0]+1.9*w_*a+r.normal(0,.22,n),c[1]+r.normal(0,.9,n)*(.4+w_),.06+r.random(n)*.32*(1+w_)],1); p[:,0]+=.1*np.sin(t+r.random(n)*6)
    return world(('ARES',)),st(D,t=t,ex=.60),cm((-7.0,-4.6,1.25),(-10.8,-3.2,.45),(-6.8,-4.3,1.15),(-10.6,-3.1,.42),u,42),None,[smoke(p,.22,(.02,.012,.02),.12)],None
def p05a(u,q,d,t): return world(('ARES',)),st(D,t=t),cm((-7.4,-1.8,2.2),P0('ATHENA',11.95,2.9),(-7.2,.2,2.7),P0('ATHENA',11.95,3.2),u,34),None,[],None
def p05b(u,q,d,t):
    x=lp(-6.5,0,eo(min(1,q/(.62*d)))); at=TR(x,8.2,.22,.92,math.pi); k=min(1,q/(.62*d)); z=V3(7.5,3.5,4.2); e=V3(0.3,10.6,3.2); m=[M('g_ATHENA').at(at),chain(z,z+(e-z)*min(k*1.02,.70),.25,.2,t,.10)]
    return world(('ARES',off('ATHENA'))),st(D,t=t),cm((2.4,-1.2,2.9),(-.4,10,2.3),(1.8,-.2,2.9),(-.2,10,2.2),u,34),cat(m),[],None
def p05c(u,q,d,t):
    at=TR(0,8.2,.22,.92,math.pi); return world(('ARES',off('ATHENA'))),st(D,t=t),cm((-2.6,1.6,1.9),(0,8.6,1.8),(-2.2,2.1,1.7),(0,8.6,1.5),u,36),kill('ATHENA',q,.75,V3(3,-3,4),1,.16,2.2,.70,.8,2.3,at),[(lambda f:f)(dust('ZEUS',q-.75))],None
def p05d(u,q,d,t): return world(('ARES','ATHENA')),st(D,t=t),((.01+1.0*u,-1.0,27),(0,.2,0),32,0,None,.03),boats(land(),BO,t),[],None
def p05e(u,q,d,t): return world(('ARES','ATHENA')),st(D,t=t),cm((-17.5,-6.6,5.6),(0,1.6,.9),(-16.4,-7.6,5.2),(0,1.6,.9),u,32),boats(land(),BO,t),[],None
def titan(q,d,far=False):
    a=TR(OX+.36,OY-.30,.62+.42*io(q/d*1.5),.42,-.95+math.pi/2*0+.75,.62); b=TR(OX-.46,OY-.22,.30+.55*io((q/d-.35)*1.7),(-.42,.42,.42),-.62,.66); return cat([M('hand').at(a),M('hand').at(b)])
def p06a(u,q,d,t): w=world(('ARES','ATHENA'),'olymp'); return w,st(D,t=t),cm((OX+.4,OY-3.3,1.6),(OX,OY,1.0),(OX+.3,OY-3.0,1.45),(OX,OY,1.06),u,34,.012),None,[shadow((OX+.1,OY-1.7,.1),(0,1,-.10),1.9,.72,2.)],None
def p06b(u,q,d,t): w=world(('ARES','ATHENA'),'olymp'); r=np.random.default_rng(1); n=60; p=np.stack([OX+r.normal(0,.35,n),OY-.55+r.normal(0,.12,n),1.3-((r.random(n)*1.3+q*.9)%1.3)],1); return w,st(D,t=t),cm((OX-1.7,OY-2.5,.85),(OX,OY,.98),(OX-1.4,OY-2.65,.92),(OX,OY,1.10),u,34,.012),titan(q,d),[pts(p,.014,np.tile([.35,.31,.27,.95],(n,1)),False,False)],None
def p06c(u,q,d,t): w=world(('ARES','ATHENA'),'olymp'); return w,st(D,t=t),cm((OX+.95,OY-1.15,1.95),(OX,OY,1.47),(OX+.68,OY-1.08,1.80),(OX,OY,1.52),u,36,.010),ob(chain(V3(OX+.5,OY-.75,1.05),V3(OX+.04,OY-.10,1.44),.05,.055,t,.01)),[shadow((OX+.35,OY-.7,1.05),(-.45,.9,-.06),.85,.7,1.5)],None
def p07a(u,q,d,t): return world(('ARES','ATHENA')),st(D,t=t),inward('POSEIDON',5.9-.4*u,2.6-.2*u,1.9-.6*u,1.35,40),None,[],None
def p07b(u,q,d,t): w=world(('ARES','ATHENA'),'athens'); return w,st(D,t=t),cm((ATH[0]-.55,ATH[1]-1.45,.62),(ATH[0]-.1,ATH[1]-.35,.03),(ATH[0]-.25,ATH[1]-1.45,.62),(ATH[0]-.05,ATH[1]-.35,.03),u,34,.012),boats(w.L2,[(ATH[0]-.55,ATH[1]-.85,.3,.06),(ATH[0]+.15,ATH[1]-1.05,2.4,.05)],t,s=.2),[],None
def p07c(u,q,d,t): w=world(('ARES','ATHENA'),'athens'); T_=trident(); return w,st(D,t=t),cm((ATH[0]-1.45,ATH[1]-2.0,.62),(ATH[0]-.15,ATH[1]-.55,.36),(ATH[0]-1.15,ATH[1]-2.1,.60),(ATH[0]-.12,ATH[1]-.55,.36),u,34,.012),T_.at(TR(ATH[0]-.42,ATH[1]-.72,.20-.25*(1-eo(u*2.5))+.05,.30,.2)),[],None
def p08a(u,q,d,t): g='POSEIDON'; return world(('ARES','ATHENA',off(g))),st(D,t=t),inward(g,8.1,2.3,1.9-.4*u,.95,42),kill(g,q,.62,V3(3.5,-2.5,3.5),1,.18,2.2,1.02,.35,1.6),[dust(g,q-.62)],None
def p08b(u,q,d,t): w=world(K3,'athens'); return w,st(D,t=t,wl=-.052*io(u*1.2)),cm((ATH[0]-.75,ATH[1]-1.10,.55),(ATH[0]-.05,ATH[1]-.42,.0),(ATH[0]-.60,ATH[1]-1.05,.50),(ATH[0]-.0,ATH[1]-.42,.0),u,34,.012),boats(w.L2,[(ATH[0]-.12,ATH[1]-.62,.3,.0)],t,-.050*io(u*1.2),s=.2),[],None
def wv(w,t,c,k,lv,amp,wid=.30): a=dict(t=t,c=c,rf=k,lv=lv,amp=amp,wid=wid); return [wavefield(w.L,**a),wavefield(w.L2,**a)] if getattr(w,'L2',None) else wavefield(w.L,**a)
def p09a(u,q,d,t): w=world(K3); return w,st(D,t=t,foam=.3),cm((3.4,-11.5,4.6),(-.2,1.2,.3),(3.0,-10.6,4.0),(-.4,1.4,.4),u,32),None,[],wv(w,t,SEA,.5+3.6*io(u*.9),.07,.62*eo(u*1.6),.34)
def p09b(u,q,d,t): w=world(K3,'athens'); c=ll(24.6,36.9); k=.95+1.75*u; return w,st(D,t=t,foam=.3),cm((ATH[0]-1.35,ATH[1]+.55,.62),(ATH[0]+.35,ATH[1]-.45,.14),(ATH[0]-1.45,ATH[1]+.7,.72),(ATH[0]+.35,ATH[1]-.40,.2),u,34,.012),None,[],wv(w,t,c,k,.06,.52,.22)
def p09c(u,q,d,t): w=world(K3); return w,st(D,t=t,wl=lp(.05,.09,u),foam=.35,murk=.1),cm((-9.5,-9.0,4.4),(-1.5,.6,.1),(-8.9,-9.4,4.2),(-1.4,.6,.1),u,34),None,[],None
def p09d(u,q,d,t): w=world(K3,'pelo'); x,y=ll(22.45,36.95); return w,st(D,t=t,wl=lp(.005,.15,io(u)),foam=.25,murk=.15),cm((x+.55,y-1.35,.62),(x-.35,y+.35,.14),(x+.40,y-1.30,.60),(x-.35,y+.35,.16),u,34,.012),None,[],None
def lvl(name,xy,a,b,dx,dy,z=.5):
    def f(u,q,d,t): w=world(K3,name); x,y=ll(*xy); return w,st(D,t=t,wl=lp(a,b,io(min(1,u*1.15))),foam=.3,murk=.2),cm((x+dx,y+dy,z),(x,y+.05,.06),(x+dx*.9,y+dy*.95,z*.95),(x,y+.05,.08),u,36,.012),None,[],None
    return f
p09e=lvl('isles',(25.37,37.10),.0,.075,-.75,-1.05,.42); p09f=lvl('thes',(22.45,39.66),.02,.13,-.65,-1.15,.50); p09g=lvl('crete',(24.95,35.28),.05,.19,.7,-1.2,.62)
def p09h(u,q,d,t): return world(K3),st(FL,t=t),orb((0,.8,.2),21-1.5*u,10.5,-118,-104,u,32),None,[],None
def p10a(u,q,d,t): return world(K3),st(FL,t=t),cm((9.0,-14.5,2.6),(-1,2.0,.9),(7.6,-15.2,2.9),(-1,2.0,.9),u,34),None,[],None
def p10b(u,q,d,t): a=math.radians(262); p=rim(262,11.7); return world(K3),st(FL,t=t),cm((p[0]-2.4,p[1]-4.6,2.9),(p[0]+.2,p[1]+1.2,.45),(p[0]-1.9,p[1]-4.4,2.6),(p[0]+.2,p[1]+1.3,.45),u,36),M('pad').at(TR(p[0],p[1],.42,1.35,.22,.0)),[],None
def pk(name,i=0): x=peaks(name)[i]; return float(x[0]),float(x[1]),float(x[2])
def group(name,i,dead,b,cam,n=9,r=.2,h=.13,lens=36,ap=.012,fx=lambda t,q:[],seed=1,wl=.17,mv=None,off_=(0,0)):
    def f(u,q,d,t): w=world(dead,name); x,y,z=pk(name,i); C=crowd(w.L2,(x+off_[0],y+off_[1]),n,r,wl,seed); p0,t0,p1,t1=cam; o=V3(x,y,z); s=st(b,t=t); return w,s,cm(o+p0,o+t0,o+p1,o+t1,u,lens,ap),ob(folk(w.L2,C,h,t) if C else None,mv(u,q,t,o) if mv else None),[f_ for f_ in fx(t,q)],None
    return f
p11a=group('pelo',0,K3,FL,((1.0,-1.5,.42),(0,0,-.06),(.75,-1.5,.36),(0,0,-.04)),10,.26)
p11b=group('thes',0,K3,FL,((-.55,-.95,.24),(.0,.0,.0),(-.45,-.95,.22),(.03,0,.0)),6,.14,.14)
def p11c(u,q,d,t): a=math.radians(122-118*io(u)); c=math.radians(118-106*io(u)); return world(K3),st(FL,t=t),((2.6*math.cos(a+math.pi),2.6*math.sin(a+math.pi)+2.5,2.7),(11.95*math.cos(c),11.95*math.sin(c),2.6),36,0,None,.05),None,[],None
# ------------------------------------------------------------------ chapter 2
p12a=group('crete',0,K3,FL,((-.9,-1.2,.42),(0,0,.0),(-.2,-1.5,.36),(0,0,.0)),10,.22,.13,seed=11)
def p12b(u,q,d,t): return world(K3),st(FL,t=t,ex=.72),cm((0,-3.5,3.4),(-1.5,11.4,2.5),(1.5,-3.2,3.3),(-1.2,11.4,2.5),u,32),None,[shadow((2.5-5*io(u),3.8,-2.2),(-.1,1,.02),8.,.75)],None
def p13a(u,q,d,t): return world(K3),st(FL,t=t,ex=.85),inward('HADES',6.2-.8*u,1.2+.3*u,-2.0+.8*u,1.75,38),None,[],None
def gate(o,t): p=rim(270,11.6); return cat([M('gate').at(TR(*p,1,0)),M('leaf').at(TR(p[0]-.92,p[1],p[2],1,-o)),M('leaf').at(TR(p[0]+.92,p[1],p[2],(-1,1,1),o))])
def p13b(u,q,d,t): p=rim(270,11.6); return world(K3),st(FL,t=t,ex=.62,lights=[(p[0],p[1]+.9,1.6,.3,.5,2.2,1.7)]),cm((-3.2,-17.2,2.2),(p[0]+.1,p[1],1.75),(-2.5,-17.0,2.0),(p[0]+.1,p[1],1.8),u,38),gate(.02+.015*math.sin(t*9),t),[glow(V3(p[0],p[1]-.05,z),.10,(.25,1.1,.85),.5) for z in np.linspace(.5,2.8,9)],None
def p13c(u,q,d,t): g='HADES'; return world(K3+(off(g),)),st(FL,t=t),inward(g,8.2,2.4,1.8-.4*u,1.75,38),kill(g,q,.7,V3(3.5,-2.5,4),1,.17,2.6,.74,.7,2.6),[dust(g,q-.7,col=(.22,.22,.25))],None
def p13d(u,q,d,t): p=rim(270,11.6); o=1.9*eo(q/1.0); return world(K4),st(blend(FL,N,.35),t=t,wl=.17,lights=[(p[0],p[1]+.5,1.6,.3,.8,3.4,2.6)]),cm((3.6,-4.6,3.0),(p[0],p[1],1.5),(2.8,-3.6,3.4),(p[0],p[1],1.4),u,36),gate(-o,t),[jet(t,q,p)],None
def jet(t,q,p,n=110):
    r=np.random.default_rng(6); ph=r.random(n)*2.6; X,R_,C=[],[],[]
    for j in range(26):
        a=q-ph-j*.022; k=a>0; s=a[k]*2.6; X.append(np.stack([p[0]+(r.normal(0,.35,n)[k] if j<0 else 0)+(.5*np.sin(ph[k]*37))*(1+s*.9)+.15*np.sin(s*3+ph[k]*30),p[1]+.2+s*(.7+.5*np.sin(ph[k]*91)),p[2]+.4+1.9*np.abs(np.sin(ph[k]*53))+s*.16+.12*np.sin(s*4+ph[k]*20)],1)); f=1-j/26; R_.append(np.full(k.sum(),.055*f+.008)); C.append(np.tile([.20*f,.95*f,.72*f,.17],(k.sum(),1)))
    return pts(np.concatenate(X),np.concatenate(R_),np.concatenate(C),True)
p14a=group('pelo',1,K4,blend(FL,N,.55),((-.95,-1.35,.40),(0,0,.02),(-.60,-1.50,.36),(0,0,.04)),9,.24,.13,fx=lambda t,q:[souls(t+4,60,tuple(pk('pelo',1)[:2]),.95,.28,.7,5,.32,.75,.7,.5,.15)])
def p15a(u,q,d,t): p=P0('HELIOS',11.95,4.4); return world(K4),st(FL,t=t,ex=.80,lights=[(p[0]-.6,p[1],p[2],.4,5,3.6,1.6)]),inward('HELIOS',7.0-.9*u,1.7,2.0-.7*u,1.9,36),None,[glow(p,.75,(1,.72,.3),.7+.1*math.sin(t*5))],None
def p15b(u,q,d,t): g='HELIOS'; b=blend(FL,N,io((q-.6)/1.2)); return world(K4+(off(g),)),st(b,t=t,wl=.17),inward(g,7.3,2.5,-2.2+.5*u,1.80,38),kill(g,q,.6,rs(g,-6,5.2),1,.17,2.4,.78,.6,2.3),[dust(g,q-.6,col=(.26,.21,.14)),spark(P0(g,11.8,4.4),q-.6,200)],None
def p15c(u,q,d,t): b=blend(FL,N,io(u*1.25)); return world(K5),st(b,t=t,wl=.17,cloud=.30+.36*io(u*1.2),cth=2.0,cz=(2.0,3.2),cR=11.6,cc=mixc((.20,.22,.26),(.030,.040,.058),io(u*1.3))),cm((0,-19.5,6.4),(0,1,.7),(0,-18.6,5.8),(0,1,.8),u,32),None,[],None
def flash(q,ts): return max([0]+[math.exp(-(q-a)*9)*(.6+.4*math.sin((q-a)*70)) for a in ts if q>=a])
def p15d(u,q,d,t): f=flash(q,(.35,1.6)); return world(K5),st(N,t=t,flash=.55*f,lights=[(-2,3,3.2,.4,3*f,4*f,6*f)]),cm((-8.6,-12.4,3.2),(-.8,1.4,.8),(-8.0,-12.8,3.0),(-.8,1.4,.8),u,33),None,[rain(t,3200,1.1)],None
p15e=group('athens',0,K5,N,((.9,-1.25,.36),(0,0,-.02),(.7,-1.3,.32),(0,0,.0)),8,.22,.13,fx=lambda t,q:[rain2(t,(pk('athens')[0],pk('athens')[1],.1),1.4,1.6,1100)],seed=3)
def p16a(u,q,d,t): p=V3(1.2,-4.5,3.6+.05*math.sin(t*1.7)); a=.35*math.sin(t*1.3); return world(K5),st(N,t=t,lights=[(p[0],p[1]-.5,p[2],.15,1.8,1.3,.55)]),cm((2.6,-8.6,3.5),tuple(p-V3(0,0,.05)),(1.5,-8.2,3.6),tuple(p),u,42),ob(lamp(p,math.pi+a,t),chain(p+V3(0,0,.62),p+V3(.1,0,3.4),0,.17,t,.03)),[glow(p+V3(.09*math.cos(a),-.30,.02),.10,(1.,.75,.35),1.2),glow(p,.55,(1.,.65,.25),.22),beam(p,(p[0]+4*math.sin(a),-14,1.2),13,k=.035,gain=5.)],None
def p16b(u,q,d,t): x=-6+11*io(u); p=V3(1.6,-8.2,3.9); return world(K5),st(N,t=t),cm((3.6,-16.6,5.4),(-.2,.4,.7),(3.0,-16.2,5.2),(-.2,.4,.7),u,34),ob(lamp(p,0.,t),chain(p+V3(0,0,.62),p+V3(.1,0,4),0,.17,t,.03)),[beam(p,(x,1.8+.9*math.sin(u*5),.2),10,k=.04,gain=4.5),glow(p,.5,(1,.7,.3),.35),rain(t,1800,.8)],None
p16c=group('pelo',2,K5,N,((.8,-1.15,.30),(0,0,.0),(.75,-1.15,.28),(0,0,.0)),8,.2,.14,fx=lambda t,q:[beam((pk('pelo',2)[0]+2.6,pk('pelo',2)[1]+2.4,2.2),(pk('pelo',2)[0]+.0+1.5*io(q/1.6),pk('pelo',2)[1]-.1+.9*io(q/1.6),.3),7,k=.05,gain=8.),rain2(t,(*pk('pelo',2)[:2],.1),1.4,1.6,900)],seed=4)
def p16d(u,q,d,t): p=V3(-1.0,-9.5,2.9); return world(K5),st(N,t=t),cm((-1.7,-15.2,2.7),(-1.0,-6,2.4),(-1.4,-14.6,2.8),(-1.0,-6,2.4),u,38),ob(lamp(p,math.pi-.2+.5*u,t),chain(p+V3(0,0,.62),p+V3(.9,.6,3.6),.1,.17,t,.03)),[glow(p+V3(0,-.3,0),.18,(1,.75,.35),1.0),glow(p,.6,(1,.65,.25),.25),shadow((-.4,-8.0,-1.2),(0.02,1,.03),8.2,.80),beam(p,(-1.7+1.2*u,-15.4,2.6),14,k=.010,gain=1.)],None
p17a=group('thes',2,K5,N,((-.85,-1.2,.42),(.0,.0,-.05),(-.65,-1.25,.38),(.0,0,-.04)),5,.2,.14,fx=lambda t,q:[rain2(t,(*pk('thes',2)[:2],.1),1.4,1.6,900)],seed=5)
def p17b(u,q,d,t): w=world(K5,'thes'); x,y=ll(22.3,39.5); return w,st(N,t=t,ex=1.55),cm((x-.8,y-1.3,.46),(x,y,.08),(x-.5,y-1.35,.42),(x+.05,y,.08),u,34,.012),None,[rain2(t,(x,y,.05),1.5,1.6,1000)],None
p17c=group('north',0,K5,N,((.36,-.62,.17),(0,0,.05),(.30,-.60,.16),(0,0,.05)),3,.08,.16,40,.02,fx=lambda t,q:[swarm(t,26,(pk('north')[0]+.05,pk('north')[1]-.25,pk('north')[2]+.14),(.35,.12,.10),3,.0045)],seed=8)
def fly(p,a,s,t,b=0.): f=.75*math.sin(t*95); m=TR(*p,s,a,0,b); return cat([M('fly').at(m),M('wingL').at(m@TR(.05,.0,.12,1,.35,-.1,0)@TR(rx=f)),M('wingR').at(m@TR(.05,.0,.12,1,-.35,-.1,0)@TR(rx=-f))])
def p18a(u,q,d,t): p=V3(-1.8+1.2*io(u*1.3)+.04*math.sin(t*7),-9.3,2.9+.06*math.sin(t*5)); return world(K5),st(N,t=t,ex=1.7),cm((-.7,-12.3,3.05),(-.75,-9.3,2.9),(-.6,-11.9,3.0),(-.65,-9.3,2.9),u,42),ob(fly(p,-.25,1.35,t,.06),fly(p+V3(2.2,1.9,.6),-.5,1.0,t+.3),fly(p+V3(-1.9,2.6,.2),.1,1.,t+.7)),[swarm(t,260,(0,-6,3.),(4,2,1.4),4,.03)],None
def p18b(u,q,d,t):
    a=math.radians(205-168*eo(min(1,u*1.15))+ (360*0)); r=8.6+3.35*io((u-.6)/.35); p=V3(r*math.cos(a),r*math.sin(a),.35+.9*io((u-.6)/.35)); X=[]
    for j in range(90): v=max(0,u-j*.0035); b=math.radians(205-168*eo(min(1,v*1.15))); s=8.6+3.35*io((v-.6)/.35); X.append((s*math.cos(b),s*math.sin(b),.35+.9*io((v-.6)/.35)+1.0+.5*math.sin(j*2.4)))
    w=world(K5+(off('HERMES'),)); m=[M('g_HERMES').at(TR(*p,1,a+math.pi/2,-.22*(1-io((u-.7)/.3))))]; 
    if u>.62: m.append(chain(rs('HERMES',6,4.3),rs('HERMES',6,4.3)+(p+V3(0,0,1.2)-rs('HERMES',6,4.3))*eo((u-.62)/.2),.2,.17,t,.08))
    return w,st(N,t=t,ex=1.55),((-1.2+1.6*u,-5.0+2.2*u,3.0),tuple(p+V3(0,0,1.15)),36,0,None,.03),cat(m),[pts(np.array(X),np.linspace(.20,.03,90),np.c_[np.tile([1.4,.95,.3],(90,1)),np.linspace(.35,.02,90)],True)] if u<.98 else [],None
def p18c(u,q,d,t): g='HERMES'; k=max(0,q-.6); return world(K5+(off(g),)),st(N,t=t,ex=1.55),inward(g,6.6,2.3,-1.9+.4*u,.57,40),kill(g,q,.6,rs(g,6,4.3),1,.16,2.0,.74,.2,.85),[swarm(t,int(9000*min(1,k*1.6)),tuple(P0(g,11.95-1.8*k,2.4+.4*k)),(.5+1.3*k,.5+1.6*k,.8+.4*k),6,.011)] if k>0 else [],None
def p18d(u,q,d,t): return world(K6),st(N,t=t,ex=1.55),cm((-3.5,-15.5,6.6),(0,1.0,.8),(-2.6,-15.8,6.2),(0,1.0,.8),u,32),None,[swarm(t,12000,(5.5-7.5*io(u),3.4-3.5*io(u),1.35),(4.2+1.5*u,3.4+1.2*u,.75),7,.026)],None
p18e=group('crete',0,K6,N,((-.75,-1.1,.28),(0,0,.02),(-.60,-1.15,.26),(0,0,.02)),8,.2,.14,fx=lambda t,q:[swarm(t,1500,(pk('crete')[0],pk('crete')[1]-.25,pk('crete')[2]+.10),(.9,.6,.20),9,.0028)],seed=6)
def p19a(u,q,d,t): return world(K6),st(N,t=t,ex=1.6),cm((11.5,-10.2,2.0),(-1,2.,.4),(11.0,-10.6,2.0),(-1,2.,.4),u,34),None,[],None
def p19b(u,q,d,t): return world(K6),st(N,t=t),cm((-1,-6.4,1.5),(-.4,4,.9),(-1,-6.0,1.5),(-.4,4,.9),u,34),None,[souls(t+3,150,(0,2),6.5,.1,2.2,9,.9,.9)],None
def p19c(u,q,d,t): return world(K6),st(N,t=t,ex=1.0),((3.5,-14,9.5),(0,1.2,.2),32,0,None,.05),None,[rain(t,2600,.9)],None
def p19d(u,q,d,t): p=V3(.3,-10.2,2.6); return world(K6),st(N,t=t,ex=1.6),cm((.9,-13.0,2.7),tuple(p),(.8,-12.8,2.7),tuple(p),u,42),fly(p,math.pi-.5,1.5,t),[swarm(t,2500,(0,-3,2.2),(5,3,1.5),8,.028)],None
def p19e(u,q,d,t): return world(K6),st(N,t=t),orb((0,1,.4),19.5,8.6,-60,-72,u,32),None,[rain(t,2600,.9)],None
def slope(name,xy,dead,b,dx,dy,z,tz=.12,lens=36,ap=.012,wfun=None,fx=lambda t,q:[],ez=lambda u:u):
    def f(u,q,d,t):
        w=world(dead,name); x,y=xy if abs(xy[0])<12 else ll(*xy); s=st(b,t=t)
        if wfun: s['wilt'],s['wc']=wfun(u,q,x,y); s['shrink']=.62
        return w,s,cm((x+dx,y+dy,z),(x,y,tz),(x+dx*.82,y+dy*.90,z*.95),(x,y,tz),u,lens,ap,ez=ez),None,fx(t,q),None
    return f
p20a=slope('pelo',tuple(pk('pelo',0)[:2]),K6,G2,-.9,-1.6,.85,.36)
def p20b(u,q,d,t): return world(K6),st(G2,t=t,lights=[(*(P0('HERA',10.6,1.6)),.4,.5,1.3,.4)]),inward('HERA',5.8-.4*u,2.0,1.8-.8*u,1.2,42),None,[],None
def gard(k):
    z=gz(land('olymp'),OX,OY); r=np.random.default_rng(3); L=[M('gdisc').at(TR(OX,OY,z-.045,.62))]; g=M('gdisc'); c=g.C.copy(); m=c[:,1]>c[:,0]; c[m,:3]=np.array([.42,.62,.20])*(1-k)+np.array([.44,.40,.33])*k; L=[Part(g.P,g.N,c,g.A).at(TR(OX,OY,z-.045,.62))]
    for i in range(17):
        a=i*2.4; q=(.36+.20*r.random())*.62*1.0; n='tree0' if i%3 else 'tree1'; p=M(n); c=p.C.copy(); f=c[:,1]>c[:,0]; kk=min(1,max(0,k*1.7-r.random()*.7)); c[f,:3]=c[f,:3]*(1-kk)+np.array([.46,.36,.24])*kk; h=.17*(.8+.5*r.random()); L.append(Part(p.P,p.N,c,p.A).at(TR(OX+q*math.cos(a)*1.45,OY+q*math.sin(a)*1.45,z-.005,(h*(1-.35*kk),h*(1-.35*kk),h*(1-.12*kk)),a)))
    return cat(L)
def p20c(u,q,d,t): w=world(K6,'olymp'); return w,st(G2,t=t),cm((OX-.95,OY-1.25,2.02),(OX,OY,1.62),(OX-.55,OY-1.35,1.92),(OX,OY,1.64),u,36,.012),gard(io((u-.45)/.5)),[],None
def p20d(u,q,d,t): p=P0('HERA',9.7,.28); a=math.radians(ANG['HERA']); g=M('man0').paint((.35,.65,1.0),.5,0.,.55).at(TR(*p,1.15,a)); return world(K6),st(G2,t=t,ex=1.0,lights=[(p[0],p[1],p[2]+.8,.2,.35,.8,1.6)]),cm((1.9,2.6,2.2),(4.7,9.4,1.65),(2.3,3.1,2.1),(4.7,9.5,1.7),u,36),g,[glow(p+V3(0,0,.6),.6,(.25,.55,1.),.25)],None
def p20e(u,q,d,t): g='HERA'; return world(K6+(off(g),)),st(G2,t=t),inward(g,6.6,2.2,-1.7+.3*u,.68,40),kill(g,q,.75,V3(-3,-3,4),1,.17,2.0,.98,.2,.95),[dust(g,q-.75,col=(.42,.46,.38))],None
p21a=slope('olymp',(OX+.55,OY-.95),K7,G2,.7,-1.0,.80,.30)
near=lambda dx,dy,s,e:(lambda u,q,x,y:(lp(s,e,u),(x+dx,y+dy)))
p22a=slope('thes',(-3.36,4.02),K7,G2,.75,-1.15,1.0,.40,38,.006,near(.9,.2,-.4,2.6))
p22b=slope('north',(-4.75,6.95),K7,G2,-.9,-1.2,.95,.42,34,.012,near(1.2,-.6,-.3,3.3))
p22c=slope('crete',tuple(pk('crete',0)[:2]),K7,G2,-.7,-1.1,.62,.24,36,.012,near(-1.1,-.4,-.3,3.0))
def p22d(u,q,d,t): p=P0('HERA',9.,0); return world(K7),st(blend(G2,N,.25*u),t=t,wl=.17,wilt=lp(1.0,19.,u**.85),wc=(p[0],p[1])),((0.01,-3.6+.6*u,21.5),(0,.5,0),32,0,None,.03),None,[],None
def p22e(u,q,d,t): return world(K7),st(DEAD,t=t),inward('HERA',4.9-.25*u,2.1,-.9+.4*u,.02,42),None,[],None
p23a=group('pelo',3,K7,DEAD,((-1.0,-1.25,.40),(0,0,-.02),(-.8,-1.35,.36),(0,0,-.02)),5,.18,.14,fx=lambda t,q:[rain2(t,(*pk('pelo',3)[:2],.1),1.4,1.6,1000)],seed=7)
def p23b(u,q,d,t): return world(K7),st(DEAD,t=t),cm((-15.5,-10.6,7.2),(0,.6,.3),(-14.6,-11.6,6.8),(0,.6,.3),u,32),None,[rain(t,3000,1.)],None
def p23c(u,q,d,t): w=world(K7,'olymp'); f=flash(q,(.5,1.5)); return w,st(DEAD,t=t,flash=.4*f,lights=[(OX,OY-.35,1.75,.05,.8,.55,.2)]),cm((OX+1.2,OY-3.4,1.15),(OX+.1,OY+1.5,1.75),(OX+.9,OY-3.2,1.05),(OX+.1,OY+1.5,1.85),u,34,.02),gard(1.),[glow((OX,OY,1.62),.16,(1,.7,.3),.7),rain2(t,(OX,OY-.4,.2),2.2,2.6,1100)],None
# ------------------------------------------------------------------ chapter 3
def p24a(u,q,d,t): return world(K7),st(DEAD,t=t),((0.01,-.8,27),(0,.3,0),32,.5*u,None,.03),None,[],None
def p24b(u,q,d,t): a=math.radians(-150+60*io(u)); c=math.radians(230+76*io(u)); return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.,ex=1.6),((2.2*math.cos(a+math.pi),2.2*math.sin(a+math.pi)-2.5,2.4),(11.95*math.cos(c),11.95*math.sin(c),1.1),34,0,None,.05),None,[],None
def p25a(u,q,d,t): g='APHRODITE'; p=P0(g,10.6,3.4); return world(K7),st(DEAD,t=t,lights=[(p[0],p[1]-1.3,p[2],.3,5.5,3.4,2.6)]),inward(g,5.2-.5*u,2.4,1.6-.7*u,1.0,44),None,[],None
def p25b(u,q,d,t): g='APHRODITE'; p=P0(g,13.4,3.3); f=flash(q,(.3,1.4)); return world(K7),st(DEAD,t=t,flash=.5*f,lights=[(p[0]-.4,p[1]+.4,p[2]+.4,.25,3.0,1.9,1.4)]),cm((16.4,-6.6,3.9),(8.6,-1.3,2.3),(16.2,-6.2,3.8),(8.6,-1.2,2.3),u,38),None,[rain(t,2600,1.,R=9.5)],None
def p25c(u,q,d,t): g='APHRODITE'; p=P0(g,10.6,3.4); return world(K7),st(DEAD,t=t,lights=[(p[0],p[1]-1.3,p[2],.3,5.5,3.4,2.6)]),inward(g,6.7,2.7,-2.6,.63,40),None,[shadow((6.5+1.0*0,-9.5+13*u,-2.0),(1,.05,-.02),7.0,.75,ch=True)],None
def p25d(u,q,d,t): x=rim(236,11.95,1.22); m=M('sword').at(TR(x[0],x[1],x[2]+2.45,1,0,math.pi+.10)); return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.,lights=[(x[0]+.6,x[1]+2.0,3.2,.3,1.6,2.2,3.)]),cm((x[0]+4.6,x[1]+5.5,2.7),(x[0],x[1],2.05),(x[0]+4.0,x[1]+5.5,2.7),(x[0],x[1],2.05),u,36),m,[],None
def p25e(u,q,d,t): x=rim(258,11.95,1.22); return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.,ex=1.8-.6*u,lights=[(x[0]+.3,x[1]+1.6,2.6,.3,1.2,1.5,2.)]),cm((x[0]+1.6,x[1]+3.6,1.7),(x[0],x[1],.95),(x[0]+2.6,x[1]+5.2,2.3),(x[0],x[1],1.0),u,38),None,[],None
def p26a(u,q,d,t): k=1-.5*io((u-.5)/.4); return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.,ex=1.9*k),cm((-1.5,-2.4,4.6),(0,-11.6,.8),(1.0,-2.6,4.4),(0,-11.6,.8),u,32),None,[],None
def p26b(u,q,d,t): return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.,ex=1.75,lights=[(-3+7*io(u),-9.6,3.0,.3,1.3,1.6,2.1)]),cm((-7.6,-7.2,2.0),(-1.2,-12,1.15),(-3.6,-6.6,1.9),(3.2,-12,1.15),u,34,.03,ez=lambda x:x),None,[],None
def p26c(u,q,d,t): x=rim(280,11.95,1.22); return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.,lights=[(x[0]-.8,x[1]+2.0,3.,.3,2.2,1.7,1.5)]),cm((x[0]-2.6,x[1]+4.0,2.2),(x[0],x[1],1.1),(x[0]-2.1,x[1]+3.9,2.1),(x[0],x[1],1.1),u,40),coil((x[0],x[1]),1.0,1.36,1.75,1.4,.17),[shadow((x[0]-2.5,x[1]+5.,-1.5),(.45,-1,-.05),6.,.6)],None
def p26d(u,q,d,t): x=rim(302,11.95,1.22); return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.,lights=[(x[0]-.8,x[1]+2.0,2.6,.3,4.0,1.7,.6)]),cm((x[0]-.8,x[1]+4.6,2.3),(x[0],x[1],1.1),(x[0]-1.4,x[1]+4.4,2.2),(x[0],x[1],1.1),u,40),coil((x[0],x[1]),1.0,1.36,1.75,1.4,.17,1.),[spark((x[0],x[1],1.5),(t*.9)%1.5,60,(1,.5,.15),1.4)],None
def p26e(u,q,d,t): return world(K7,None,False,SOUTH),st(N,t=t,wilt=60.),cm((9.6,-19.8,4.4),(0,-3,.6),(8.6,-20.2,4.2),(0,-3,.6),u,34),None,[],None
def p27a(u,q,d,t): f=flash(q,(.4,1.7)); return world(K7),st(DEAD,t=t,flash=.35*f,lights=[(-1.6,9.6,5.2,.2,2.4,2.0,1.2)]),inward('ZEUS',7.4-1.0*u,1.2,-1.4+.8*u,2.0,36),None,[],None
def p27b(u,q,d,t): return world(K7),st(DEAD,t=t,ex=2.5),inward('ZEUS',7.3,2.4,2.4-.4*u,2.15,38),None,[shadow((-.9,3.5,-1.6),(.1,1,-.02),6.6+.5*u,.80)],None
def p27c(u,q,d,t): g='ZEUS'; f=math.exp(-max(0,q-.4)*5)*(q>.4); return world(K7+(off(g),)),st(DEAD,t=t,flash=1.4*f),inward(g,7.2,2.2,-2.0+.3*u,1.7,38),kill(g,q,.4,V3(3,-3,5),1,.18,2.4,1.25,.7,2.3),[dust(g,q-.4),spark(P0(g,11.5,5.2),q-.4,260,(.5,.8,1.4),4.)],None
def p27d(u,q,d,t): return world(K8),st(DEAD,t=t,flash=.5*math.exp(-q*3)),cm((0,-20.5,3.4),(0,1.5,4.6),(0,-21.5,3.6),(0,1.5,3.6),u,28),shards(q*1.05,1.,t0=.15),[],None
def p28a(u,q,d,t): return world(K8),st(DEAD,t=t),cm((-10,-12.4,1.6),(1,1.5,.3),(-9.6,-12.6,1.6),(1,1.5,.3),u,34),None,[],None
def p28b(u,q,d,t): return world(K8),st(DEAD,t=t),inward('HELIOS',4.6,2.3,1.4-.2*u,.06,40),None,[],None
p28c=slope('thes',(-4.8,1.95),K8,st(DEAD,ex=2.6),.7,-1.1,.85,.28)
def p28d(u,q,d,t): return world(K8),st(DEAD,t=t,bg=(.004,.005,.009)),cm((0,-12.5,1.2),(0,4,5.6),(0,-12.2,1.2),(0,4,5.4),u,26),shards(1.7+q*.5,1.),[],None
def p28e(u,q,d,t): return world(K8),st(DEAD,t=t,ex=1.6),cm((0,-22,12.5),(0,1,.3),(0,-23,13.2),(0,1,.3),u,32),None,[shadow((0,-17.5,-1),(0,1,-.40),13.5,.72)],None
def p28f(u,q,d,t): w=world(K8,'olymp'); return w,st(DEAD,t=t,wl=.17+.55*io(u)),cm((OX+1.7,OY-3.0,1.75),(OX,OY,1.02),(OX+1.4,OY-3.1,1.8),(OX,OY,1.08),u,34,.012),None,[],None
def p29a(u,q,d,t): return world(K8),st(DEAD,t=t,lights=[(-9.6,-3.4,2.4,.3,2.6,.9,.6)]),inward('ARES',4.55-.4*u,2.0,-1.5+.5*u,-.08,42),None,[],None
def box_(o,deg=262): p=rim(deg,11.65); m=TR(*p,1.25,.0); return cat([M('box').at(m),M('lid').at(m@TR(0,.5,.8,1,0,-o))]),V3(*p)
def ev(t,q,p,n=520,sp=1.,k=1.):
    r=np.random.default_rng(8); ph=r.random(n)*2.6; a=(q-ph)*sp; m=a>0; a=a[m]; an=r.random(n)[m]*6.283; X=np.stack([p[0]+(.35+a*.75)*np.cos(an+a*.9)*(.6+.5*np.sin(ph[m]*40)),p[1]+(.22+a*.75)*np.sin(an+a*.9),p[2]+1.0+a*1.25+.15*np.sin(a*4+ph[m]*20)],1); return smoke(X,.10+.26*a,(.012,.008,.016),.13*k)
def p29b(u,q,d,t): m,p=box_(1.75*eo((q-.5)/1.0)); k=io((q-.5)/.8); return world(K8),st(DEAD,t=t,ex=1.9,lights=[(p[0],p[1],p[2]+1.6,.2,2.6*k,.9*k,.5*k)]),cm((p[0]-2.6,p[1]-4.4,2.8),(p[0],p[1],1.05),(p[0]-2.2,p[1]-4.2,2.6),(p[0],p[1],1.2),u,38),m,[glow(p+V3(0,.0,1.0),.45,(1.,.35,.2),.35*k)],None
def p29c(u,q,d,t): m,p=box_(1.75); return world(K8),st(DEAD,t=t,ex=1.9,lights=[(p[0],p[1],p[2]+1.4,.2,2.6,.9,.5)]),cm((p[0]+2.9,p[1]-4.6,2.2),(p[0],p[1]+.2,1.9),(p[0]+2.6,p[1]-4.9,2.3),(p[0],p[1]+.2,2.2),u,34),m,[glow(p+V3(0,.0,1.0),.45,(1.,.35,.2),.35),ev(t,q+.8,p)],None
def p29d(u,q,d,t):
    r=np.random.default_rng(9); n=2600; a=r.random(n); g=r.integers(0,9,n); b=np.array([P0(G9[i],11.4,1.9) for i in g]); s=np.array(rim(262,11.65)); v=np.clip(io_v(u*1.5-a*.5),0,1)[:,None]; X=s+(b-s)*v+np.stack([.5*np.sin(a*40+t),.5*np.cos(a*57+t),.35+.5*np.sin(a*33)],1)*np.sin(np.pi*v)*1.6+r.normal(0,.18,(n,3)); return world(),st(D,t=t,ex=.55,sat=.75),cm((0,-22.5,10.5),(0,1.6,.8),(0,-21.8,9.8),(0,1.8,.9),u,31),None,[smoke(X,.30,(.012,.008,.016),.085)],None
def io_v(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def p30a(u,q,d,t): w=world(K3); return w,st(D,t=t,foam=.3,ex=.7),cm((-3.6,-9.6,2.6),(1.2,1.0,.4),(-3.2,-9.2,2.6),(1.2,1.0,.4),u,34),None,[],wv(w,t,SEA,2.6+.9*u,.09,.60,.34)
def p30b(u,q,d,t): p=V3(-.4,-10.6,2.3); return world(K6),st(N,t=t,ex=1.6),cm((.5,-13.0,2.6),tuple(p),(.4,-12.8,2.6),tuple(p),u,44),fly(p,math.pi+.7,1.4,t),[swarm(t,1600,(1,-4,2.2),(5,3,1.4),18,.028)],None
p30c=slope('athens',tuple(pk('athens',1)[:2]),K8,DEAD,-.7,-1.0,.62,.24)
def p30d(u,q,d,t): return world(K8),st(DEAD,t=t,ex=1.9,lights=[(-9.2,-2.6,1.6,.3,3.0,1.2,.6)]),inward('ARES',3.0-.5*u,.95,.2-.1*u,-.65,42,.02),None,[],None
def p31a(u,q,d,t): m,p=box_(1.75); k=.6+.4*math.sin(t*2); return world(K8),st(DEAD,t=t,ex=1.7,lights=[(p[0],p[1],p[2]+1.15,.12,.5,1.3,3.0)]),cm((p[0]-1.2,p[1]-3.4,3.6),(p[0],p[1],1.15),(p[0]-.9,p[1]-2.9,3.4),(p[0],p[1],1.2),u,38),m,[glow(p+V3(0,0,1.08),.16,(.35,.75,1.6),1.1),glow(p+V3(0,0,1.1),.6,(.15,.4,1.),.25+.06*k)],None
def p31b(u,q,d,t): c=V3(.0,-1.2,3.05); return world(K8),st(DEAD,t=t,ex=1.9),cm((1.4,-15.4,4.6),(0,1,2.0),(.8,-14.8,4.4),(0,1,2.0),u,32),None,[shadow((0,-6,-2.4),(0,1,.02),9.4,.78),glow(P0('ZEUS',15.,2.6)*V3(1,1,1),.55+.05*math.sin(t*3),(.25,.6,1.4),.9)],None
def ghost(at,k=.5): p=M('g_ATHENA').paint((.35,1.,.62),.5,0.,k); return p.at(at)
def p31c(u,q,d,t): p=V3(-3.4+1.0*io(u),1.5,.35); h=V3(1.7,-.6,2.0); return world(K8),st(DEAD,t=t,ex=1.6,lights=[(*h,.2,.4,1.,2.4),(p[0]+.8,p[1]-1.2,2.4,.4,.5,1.8,1.0)]),cm((.3,-8.6,2.7),(-.7,1.,2.0),(.1,-8.0,2.6),(-.7,1.,2.0),u,34),ghost(TR(*p,.95,math.pi+.75,0),.30),[glow(h,.22,(.35,.75,1.6),1.1),glow(h,.9,(.15,.4,1.),.22)],None
def p31d(u,q,d,t): return world(K8),st(DEAD,t=t,ex=1.6,hope=.2+13*io(u),wc=(0,0),wilt=60.),cm((0,-19.6,9.8),(0,.8,.3),(0,-20.4,10.2),(0,.8,.3),u,32),None,[glow((0,0,1.2+1.*u),1.2*(1-u*.6),(.25,.6,1.4),1.0*(1-u))],None
def p31e(u,q,d,t):
    f=group('pelo',0,K8,st(DEAD,sky=(.10,.22,.42),ex=1.7),((-.85,-1.25,.34),(0,0,.0),(-.65,-1.3,.32),(0,0,.02)),9,.24,.14,seed=2)(u,q,d,t); x,y,z=pk('pelo',0); f[1]['lights']=[(x,y-.2,z+.55,.03,.10,.26,.55)]; r=np.random.default_rng(2); n=70; p=np.stack([x+r.normal(0,.4,n),y+r.normal(0,.3,n),z+.9-((r.random(n)+q*.16)%1)*.9],1); f[4].append(pts(p,.012,np.tile([.5,1.1,2.2,.8],(n,1)),True)); return f
def p31f(u,q,d,t): a=io(u); c=V3(1.5,-13.6,.34); return world(K8),st(DEAD,t=t,ex=1.7-.5*u),cm((3.6,-17.4,2.0),(1.2,-12.4,.6),(3.3,-17.0,1.8),(1.2,-12.4,.5),u,38),ob(*[chain(c+V3(s*.55,.9,.03),c+V3(s*1.5,1.7+.3*s,.03),0,.20) for s in(-1,1)]),[shadow((-1.,-9.5,-3.4+1.6*(1-a)),(.2,1,-.05),7.*(1-.35*a),.7*(1-.7*a))],None
def p32a(u,q,d,t): w=world(K8,'north'); x,y=ll(22.75,40.42); s=st(blend(DEAD,S(),.45),t=t,wl=.17,wilt=60.,sky=(.34,.42,.55),mist=.06,mc=(.34,.40,.48),bg=(.28,.34,.42),ex=1.0,snow=.25*u); return world(K8),dict(s,snow=.0),cm((ll(24.6,39.5)[0]+1.6,ll(24.6,39.5)[1]-2.4,.95),(ll(24.6,39.5)[0]-.2,ll(24.6,39.5)[1]+.6,.35),(ll(24.6,39.5)[0]+1.4,ll(24.6,39.5)[1]-2.3,.95),(ll(24.6,39.5)[0]-.3,ll(24.6,39.5)[1]+.7,.35),u,36,.012),boats(land(),[(ll(24.6,39.5)[0]+.35,ll(24.6,39.5)[1]-.7,2.25,.22)],q,.17,.42),[],None
HX,HY=-4.72,7.12
def north(u,t,sn,**k): return st(S(),t=t,wc=(0,0),snow=sn,**{**dict(sky=(.46,.56,.76),sc=(2.6,2.3,2.0),sat=.95,mist=.02,mc=(.5,.55,.62),ex=.85,bg=(.36,.45,.57),hall=1.4),**k})
def hz(w): return max(gz(w.L2,HX+a,HY+b,True) for a in np.linspace(-.36,.40,14) for b in np.linspace(-.42,.30,14))-.02
def cab(w,s=.32): z=hz(w); return cat([M('snowm').at(TR(HX,HY-.06,z)),M('cabin').at(TR(HX,HY,z-.02,s)),M('door').at(TR(HX+0*s,HY-.62*s,z-.01,s*.9))]),z
def snowf(t,c,R,n=500,k=.8): r=np.random.default_rng(3); a=r.random((n,3)); z=c[2]+R-((a[:,2]*R+t*.16)%R); return pts(np.stack([c[0]+(a[:,0]*2-1)*R+.05*np.sin(t+a[:,1]*30),c[1]+(a[:,1]*2-1)*R,z],1),.0055,np.tile([1.2,1.25,1.35,k],(n,1)),True)
def p32b(u,q,d,t): w=world((),'north'); m,z=cab(w); return w,north(u,t,.42),cm((HX+1.15,HY-1.45,z+.60),(HX,HY,z+.16),(HX+.85,HY-1.55,z+.52),(HX,HY,z+.17),u,36,.010),ob(m,M('man1').at(TR(HX+.24,HY-.36,z-.008,.15,2.2)),M('man3').at(TR(HX+.34,HY-.34,z-.012,.095,2.))),[snowf(t,(HX,HY,z),1.2,160)],None
def p32c(u,q,d,t): w=world((),'north'); m,z=cab(w); b=max([0]+[math.exp(-(q-a)*16) for a in(.75*d,.75*d+.32,.75*d+.64) if q>=a]); s=.32; m=cat([M('snowm').at(TR(HX,HY-.06,z)),M('cabin').at(TR(HX,HY,z-.02,s)),M('door').at(TR(HX,HY-.62*s+.018*b,z-.01,s*.9,.05*b))]); return w,north(u,t,.42,ex=.75),cm((HX+.02,HY-.98,z+.20),(HX+.06,HY,z+.14),(HX+.05,HY-.86,z+.18),(HX+.07,HY,z+.13),u,38,.004),ob(m,M('man3').at(TR(HX+.11,HY-.40,z-.015,.155,math.pi/2))),[snowf(t,(HX,HY-.3,z),.9,160)],None
B0=('pl0_BALDUR',(*rim(250,11.95),1,math.radians(250)+math.pi/2))
def p33a(u,q,d,t): w=world((),'north'); m,z=cab(w); return w,north(u,t,.42+.2*u,ex=.62),cm((HX-1.0,HY-1.35,z+.55),(HX+.02,HY-.15,z+.12),(HX-.8,HY-1.4,z+.50),(HX+.02,HY-.15,z+.12),u,38,.012),ob(m,chain(V3(HX-.55,HY-.75,z+.30),V3(HX+.02,HY-.46,z+.10),.02,.035,t,.012),M('man3').at(TR(HX+.05,HY-.46,z-.01,.15,2.6,1.2*io((u-.4)/.3)))),[shadow((HX-1.3,HY-1.5,z-.12),(.8,1,-.18),1.1,.7,1.5),snowf(t,(HX,HY,z),1.2,200)],None
def p33b(u,q,d,t): w=world((),'north'); return w,north(u,t,.35+.65*io(u*1.3)),cm((HX-1.7,HY-2.2,1.55),(HX+.1,HY-.1,.38),(HX-1.4,HY-2.4,1.5),(HX+.1,HY-.1,.38),u,34,.010),cab(w)[0],[snowf(t,(HX,HY-.6,.3),2.,900)],None
def p33c(u,q,d,t): b=.5+.5*math.cos(q*4.2); s=north(u,t,1.0); s.update(ex=.55+.35*b,sc=(2.6*b+.3,2.3*b+.4,2.0*b+.7),bg=(.33*b+.03,.41*b+.04,.50*b+.08)); return world(),s,cm((-2,-20,9.0),(0,1,.4),(1.5,-20,8.6),(0,1,.4),u,32),None,[snowf(t*3,(0,-4,0),7.,1500,.9),],None
def p33d(u,q,d,t): return world(K8),st(DEAD,t=t,ex=1.9),cm((-8.5,-3.4,3.6),(-7.4,9.6,1.4),(-7.6,-3.0,3.4),(-6.6,9.6,1.4),u,34),None,[],None
def p33e(u,q,d,t): return world(K8),st(DEAD,t=t,ex=1.9),inward('POSEIDON',5.1-.4*u,1.7,-1.6+.5*u,.05,42),None,[],None
# --- the place where the gods go
@functools.lru_cache(1)
def after(k=0):
    r=np.random.default_rng(12); fx=[]; f=M('basin'); q=np.array([[-90,-60,0],[90,-60,0],[90,160,0],[-90,160,0]],'f4'); P=np.stack([q[[0,1,2]],q[[0,2,3]]]); fx.append(Part(P,np.tile(np.array([0,0,1.],'f4'),(2,3,1)),np.tile(np.array([[.30,.33,.40,.16,0,0]],'f4'),(2,1))))
    names=['ATHENA','ARES','HERMES','HADES','HELIOS','HERA','ZEUS'] if k==0 else ['POSEIDON','HADES','HERA','ARES','HELIOS','HERMES','ATHENA','ZEUS']
    for i in range(26):
        s=1 if i%2 else -1; y=3+5.4*(i//2); x=s*(5.2+1.2*(i//2)**.8+r.random()*.8); n=names[(i*3+i//7)%len(names)]; z=1.9+r.random()*.6; p=M('g_'+n); c=p.C.copy(); c[:,:3]=c[:,:3]*.25+np.array([.40,.42,.48])*.75; c[:,5]*=.2; fx.append(Part(p.P,p.N,c,p.A).at(TR(x,y,.0,z,s*(math.pi/2+.25) if True else 0)))
    return W(None,fx)
AF=dict(S(),sun=.55,sc=(2.4,2.1,1.6),sky=(.40,.46,.60),gnd=(.12,.13,.17),bg=(.40,.44,.52),mist=.040,mc=(.40,.44,.52),ex=.85,hall=1.,sat=.92,fog0=60,fog1=60)
def faye(p,a,h=1.75,lie=0.,t=0,walk=0.): m=M('man2'); c=m.C.copy(); k=(c[:,2]>c[:,0]+.05); c[k,:3]=(.10,.24,.24); c[np.abs(c[:,0]-.55)<.02,:3]=(.33,.15,.07); return cat([Part(m.P,m.N,c,m.A),M('fhair')]).at(TR(p[0],p[1],p[2]+.03*abs(math.sin(t*5))*walk+.12*lie,h,a,-1.45*lie,.03*math.sin(t*5)*walk))
def mst(t,n=130,y=(-2,20),k=.035): r=np.random.default_rng(4); return smoke(np.stack([(r.random(n)*2-1)*13+.5*np.sin(t*.3+r.random(n)*6),y[0]+r.random(n)*(y[1]-y[0]),.2+r.random(n)*.6],1),1.5,(.46,.50,.58),k)
def p34a(u,q,d,t): return after(),st(AF,t=t),cm((0,-9.5,2.0),(0,14,3.6),(0,-7.8,2.1),(0,14,3.8),u,32,.03),None,[mst(t)],None
def p34b(u,q,d,t): return after(),st(AF,t=t),cm((-2.6,-3.4,1.5),(.1,.6,.9),(-2.2,-3.4,1.5),(.1,.6,1.0),u,36,.04),faye((0,.6,0),1.2,1.75,0,t),[mst(t,60)],None
def p34c(u,q,d,t): l=1-io((u-.25)/.55); return after(),st(AF,t=t),cm((2.6,-2.6,1.0),(0,.9,.55),(2.3,-2.5,1.2),(0,.9,.8),u,36,.04),faye((0,.9,0),1.5,1.75,l,t),[mst(t,60)],None
def p34d(u,q,d,t): return after(),st(AF,t=t),cm((-1.6,-1.6,1.9),(3.2,14,3.3),(-.6,.2,2.0),(3.0,16,3.6),u,30,.03),faye((.4,3.6,0),math.pi/2,1.75,0,t,1.),[mst(t)],None
GR=dict(AF,sun=.12,sky=(.12,.15,.22),gnd=(.05,.06,.08),bg=(.11,.13,.18),mc=(.11,.13,.18),mist=.055,ex=1.0)
def p35a(u,q,d,t): return after(1),st(GR,t=t,ex=1.35,fog0=90,fog1=90,mist=.022),cm((-3.5,-6.5,2.4),(-1,9,3.),(-2.6,-6.0,2.4),(-1,9,3.),u,32,.03),None,[mst(t,k=.02)],None
def p35b(u,q,d,t): return after(1),st(GR,t=t,ex=1.5,mist=.016),cm((0,-10,9.5),(0,18,1.5),(0,-8,12.0),(0,20,1.5),u,30,.02),None,[],None
@functools.lru_cache(1)
def posw():
    q=np.array([[-90,-60,0],[90,-60,0],[90,160,0],[-90,160,0]],'f4'); P=np.stack([q[[0,1,2]],q[[0,2,3]]]); f=Part(P,np.tile(np.array([0,0,1.],'f4'),(2,3,1)),np.tile(np.array([[.30,.33,.40,.16,0,0]],'f4'),(2,1))); return W(None,[f,M('g_POSEIDON').at(TR(0,8,0,2.6,math.pi))]+[M('g_'+n).at(TR(x,y,0,2.2,a)) for n,x,y,a in(('HERA',-9,17,2.7),('HADES',8.5,18,-2.7),('HERMES',-14,25,2.7),('HELIOS',15,27,-2.8))])
PO=dict(AF,sun=.35,sky=(.22,.30,.42),bg=(.20,.27,.36),mc=(.20,.27,.36),mist=.045,ex=.95)
def p36a(u,q,d,t): return posw(),st(PO,t=t),cm((-4.4,-3.2,1.6),(0,8,3.3),(-3.4,-2.6,1.7),(0,8,3.4),u,30,.03),None,[mst(t,80,(2,20),.03)],None
def p36b(u,q,d,t): r=np.random.default_rng(1); n=26; f=((r.random(n)+q*.7)%1); p=np.stack([(r.random(n)*2-1)*1.6,np.full(n,6.4),2.6-2.4*f*f],1); return posw(),st(PO,t=t),cm((1.6,2.2,2.2),(0,8,3.4),(1.1,2.4,2.3),(0,8,3.5),u,44,.05),None,[pts(p,.03,np.tile([.7,.95,1.2,.7],(n,1)),True)],None
def p36c(u,q,d,t): return posw(),st(PO,t=t),cm((3.8,-5.4,1.9),(0,6,2.6),(3.2,-5.0,1.9),(0,6,2.7),u,34,.03),faye((.6,-1.6+2.4*u,0),math.pi/2,1.75,0,t,1.),[mst(t,80,(2,20),.03)],None
def p36d(u,q,d,t): k=io((q-.8)/1.6); return posw(),st(PO,t=t,ex=.95-.1*u),cm((-1.7,1.6,1.9),(-.1,8,3.0),(-1.4,2.4,2.0),(0,8,3.3),u,38,.05),faye((.9,3.9,0),math.pi/2+.1,1.75,0,t),[shadow((-.2-5*(1-k),1.5,-2.0),(0.05,1,.10),8.6,.72*k)],None
