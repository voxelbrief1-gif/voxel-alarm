from gag import *
# S3 (90 frames): the pot is not empty. The lid has opinions.
F0,F1=0,89
from sc_pot import steam
def build():
    counter(); a,b=night(rot=.0,kpos=(-.45,-.45,.60),rpos=(.55,.45,.5)); a.data.energy=20; b.data.energy=13; bulbs(z=.44,seed=5)
    S_=.66; pot=obj('pot_enamel_01',S_,['base']); lid=obj('pot_enamel_01',S_,['lid']); PX,PY=.052,.02; pot.location=(PX,PY,0); ph=pot['dim'][2]; lh=lid['dim'][2]; rim=ph-.006
    model('yellow_onion',(-.175,.13,0),.5,1.1); model('lemon',(.135,-.115,.030),1.0,.8); model('jug_01',(-.20,.42,0),2.6,.9); model('wooden_spoon',(-.055,-.135,.012),1.45,.8); model('brass_candleholders',(.235,.40,0),.4,.8)
    P=45; L=66; HX=-.074; h=Hornet(1.42); h.root.scale=(-1,1,1); k=5.4e-5*1.42; top=(150+545-20+800*.92)*k; r=random.Random(5); FS=[]
    V=[(-.40,-.30,1.15),(.16,-.42,1.32),(-.06,-.52,1.05),(.36,-.10,1.12),(-.17,-.16,1.42),(.10,.02,1.36)]
    for i,v in enumerate(V): q=Flea([['big','sing','yawn'][i%3]],r.uniform(1.0,1.15),i+30); q.v=v; q.t0=P+[0,1,2,1,3,4][i]; q.w=r.choice([-1,1])*r.uniform(120,300); FS.append(q)
    hat=Flea(['roll'],.95,50); peek=Flea(['big'],1.05,51); ST=steam(0,12)
    RT=[(5,.5),(12,.6),(20,.8),(24,.8),(28,1.0),(31,1.0),(34,1.2),(37,1.3),(40,1.5),(42.5,1.7)]; HATL=80
    for f in range(F0-1,F1+2):
        t=(f-P)/30; t2=(f-L)/30; t3=(f-HATL)/30; kn=0; sd=1
        for i,(q,am) in enumerate(RT):
            if q<=f<q+4: kn=am*S(E_*(f-q)/4); sd=1 if i%2 else -1
        # lid: rattle, flight, plate on the horns
        bal=(9*S(t2*8.5)*math.exp(-.9*t2)+5*spring(t3,2.6,3)) if t2>=0 else 0; push=(.020*math.exp(-7*t2)*math.cos(t2*20) if t2>=0 else 0)+(.018*math.exp(-7*t3)*math.cos(t3*20) if t3>=0 else 0)
        if f<P: p=(PX+.004*kn*sd,PY,rim+.013*kn); ro=(.05*kn,.16*kn*sd,0)
        elif f<L: u=(f-P)/(L-P); p=(lerp(PX,HX+.006,u),lerp(PY,-.03,u),lerp(rim,top-.010,u)+.62*u*(1-u)); ro=(.3*S(E_*u),-2*E_*u,2*u)
        else: p=(HX+.006-.0006*bal,-.03,top-.010-push); ro=(0,math.radians(bal),2+3.2*t2)
        key(lid,f,p,ro); key(pot,f,(PX,PY,0),(0,.02*kn*sd+(.06*spring(t,5,7) if t>0 else 0),0),(1+.03*kn,1+.03*kn,1-.05*kn+(-.10*math.exp(-8*t)*math.cos(t*24) if t>=0 else 0)))
        # ears look out from under the lid
        pk=max(0,S(E_*(f-17)/14)) if 17<f<31 else 0
        if f<P: peek.pose(f,(PX-.010,PY-.030,ph-.052+.016*pk),q=-.10,ear=.5*S(f*.9)*pk,kind='big'); 
        elif f==P: peek.show(f,False)
        for q in FS:
            tt=(f-q.t0)/30
            if tt<0:
                q.pose(f,(PX,PY,ph-.06),q=-.3); q.show(f,False); q.on=0
            else:
                if not q.on: q.on=1; q.last=None
                pos=lambda q_: (lambda m_: (PX+q.v[0]*m_*.9,PY+q.v[1]*m_*.9,ph-.03+q.v[2]*m_-1.55*q_*q_))((1-math.exp(-1.7*q_))/1.7)
                if not hasattr(q,'tg'): q.tg=next(i/200 for i in range(20,400) if pos(i/200)[2]<=0)
                if tt<q.tg: x_,y_,z=pos(tt); q.pose(f,(x_,y_,z),rot=q.w*(tt/q.tg)**.8*(360/abs(q.w)),q=.42*math.exp(-6*tt)+.10*(tt/q.tg),ear=-1.2*S(tt*16)*math.exp(-tt),earw=-1.4*math.exp(-3*tt)-.8*(tt/q.tg),leg=S(f*1.8))
                else: x_,y_,_=pos(q.tg); t4=tt-q.tg; n_=t4*2.0; hb=abs(S(E_*n_)); q.pose(f,(x_+q.v[0]*.12*t4,y_,.024*hb),rot=0+7*S(E_*n_),q=land_(t4,.42,9,22)*.8+.16*(hb-.5)*sm(t4*3),ear=1.2*spring(t4,3,3)+.6*S(E_*n_),earw=1.0*math.exp(-4*t4),leg=S(f*1.5),kind='big' if False else None)
        # the last one lands on the lid
        if f<HATL-14: hat.pose(f,(HX,-.03,.8)); 
        elif f<HATL: v=(HATL-f)/14; hat.pose(f,(HX+.01+.05*v,-.03,top-.010+lh*.98+.36*v*v),rot=150*v,q=.2,earw=-1.6*v,leg=S(f*1.7))
        else: hat.pose(f,(HX+.008-.0010*bal,-.03,top-.010+lh*.98-push),rot=bal,q=land_(t3,.40,7,20),ear=1.2*spring(t3,3,3),earw=1.2*spring(t3,3.4,4))
        for q,sx,ph_,sz,rr in ST:
            if f<P: life=((f)/34+ph_)%1; act=(.25+.5*kn)*S(E_*life)
            else: u=max(0,t-ph_*.12); life=min(1,u*1.3); act=1.5*(1-life)**1.3 if u>0 else 0
            s_=(.016+.050*life)*sz*(1.8 if f>=P else 1); q.location=(PX+sx*(.045+(.12*life if f>=P else .03)),PY-.03+.02*ph_,rim+.015+.15*life*(1.5 if f>=P else 1)); q.rotation_euler=(E_/2,rr+life*1.2,0); q.scale=(s_,)*3; q.color=(1,1,1,act)
            for dp in('location','rotation_euler','scale','color'): q.keyframe_insert(dp,frame=f)
        # hornet
        ln=sm((f-14)/10); near=sm((f-30)/8)
        if f<3: hornet_idle(h,f,sway=-2,horn=-.9,bob=.30); z=(3-f)*.055
        elif f<P: q=(f-3)/30; z=0; hornet_idle(h,f,sway=1.1*spring(q,3,5)+.2*kn,horn=.8*spring(q,4,6)+.35*kn*sd,head=-(6*ln+9*near)-3*kn*sd,lean=-(5*ln+7*near),bob=land_(q,.34)+.02*kn,flare=.7*math.exp(-8*q))
        elif f<L: z=.030*S(E_*min(1,t*4.2)); hornet_idle(h,f,sway=2.0*math.exp(-3*t),horn=1.5*math.exp(-3*t)+.4*S(t*26)*math.exp(-3*t),head=22*math.exp(-1.6*t)+8*sm((f-P-6)/8),lean=16*math.exp(-2.4*t),flare=.8*math.exp(-3*t),bob=.30*math.exp(-6*t)*math.cos(t*16))
        else: z=0; hornet_idle(h,f,sway=.9*spring(t2,3,3)+.5*spring(t3,3,4),horn=.02*bal,head=-.45*bal,lean=-.30*bal,flare=.8*math.exp(-6*t2)+(.6*math.exp(-6*t3) if t3>0 else 0),bob=-push/.13)
        key(h.root,f,(HX,-.03,z),(0,0,0)); nkey(h,f,215,470+(60 if f<3 else 0)-push*4000,-72-(14 if f<3 else 0)-10*math.exp(-4*max(0,t))*S(t*18)*(t>0))
    cam(F0,F1,(.006,-.62,.185),(-.030,-.55,.190),(.000,0,.082),(-.022,0,.094),(-.02,-.03,.08),fst=5.6,sh=((3,.002),(P,.006),(L,.004),(HATL,.002)))
