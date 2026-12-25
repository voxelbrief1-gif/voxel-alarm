from gag import *
# S2 (75 frames, 0 = beat): she hops over the kiwis. One of them is not a kiwi.
F0,F1=0,74
def build():
    counter(); a,b=night(rot=.0,kpos=(-.45,-.45,.60),rpos=(.55,.45,.5)); a.data.energy=20; b.data.energy=12; bulbs(z=.42,seed=8)
    bd=obj('wooden_cutting_board',.80); bd.location=(0,.02,0); tb=bd['dim'][2]*.98
    model('vintage_electric_kettle',(.21,.40,0),2.4,.8); model('wine_bottles_01',(-.14,.46,0),0,1,['bordeaux']); model('food_lime_01',(-.145,-.115,0),.5,.95); model('yellow_onion',(.165,-.075,0),1.2,.8)
    KX=[.092,.036,-.088]; KS=[]
    for i,x in enumerate(KX): k=obj('food_kiwi_01',.64+.02*i,None,(0,0,i*1.9)); k.location=(x,0,tb); KS.append(k)
    kh=KS[0]['dim'][2]; FX=-.026; fl=Flea(['roll','yawn','big'],1.30,1); g1=Flea(['big'],1.0,2); g2=Flea(['sing'],1.0,3); h=Hornet(1.45); FH=.050
    J=[(3,.092,kh*.97),(16,.036,kh*1.0),(30,FX,FH)]; P=47
    for f in range(F0-1,F1+2):
        # hornet
        lean=0; sway=0; horn=0; head=0; fla=0; hx=J[0][1]; hz=0; bob=0; nz=0; nd=0
        if f<3: hz=kh+(3-f)*.055; bob=.30; sway=-2.0; horn=-.9
        else:
            for i,(l,x,z) in enumerate(J):
                nx=J[i+1] if i<2 else None; 
                if f>=l and (nx is None or f<nx[0]):
                    t=(f-l)/30; hx,hz=x,z; bob=land_(t,.34 if i<2 else .30); sway=1.2*spring(t,3,5); horn=.9*spring(t,4,6); fla=.7*math.exp(-8*t)
                    if nx:
                        go=nx[0]-9; 
                        if f>=go: u=(f-go)/(nx[0]-go); hx=lerp(x,nx[1],u); hz=lerp(z,nx[2],u)+.048*4*u*(1-u); bob=.24*(1-2*u)*.8; sway=-1.4*(u-.5)*2; lean=-8*(1-u)
                        elif f>=go-3: bob-=.20*sm((f-go+3)/3)
        if f>=30 and f<P:   # freeze.. then looks down
            t=(f-30)/30; look=sm((f-35)/4); head=-13*look; horn+=-.25*look; hz=FH*(1-.36*math.exp(-5*t)*abs(math.cos(t*12)))-.010+.0012*S(f*2.4)*look; lean=-3*look; sway+=.05*S(f*2)
        if f>=P: t=(f-P)/30; hx=FX+.13*t; hz=FH+1.08*t-.30*t*t; bob=.42*math.exp(-3*t); sway=2.4; horn=1.3; head=14; lean=-10-230*max(0,t-.05); fla=.8
        hornet_idle(h,f,sway=sway,horn=horn,head=head,lean=lean,bob=bob,flare=fla); key(h.root,f,(hx,.0,tb+hz),(0,0,0)); nkey(h,f,205,455+(60 if f<3 or f>=P else 0),80+(18 if f<3 else 0)-(7*math.exp(-7*(f-30)/30)*math.cos((f-30)) if 30<=f<P else 0))
        # kiwis give a little
        for i,k in enumerate(KS):
            t=(f-(3,16,999)[i])/30; q=.10*math.exp(-9*t)*math.cos(t*26) if t>=0 else 0; tp=(f-P-(1,2,0)[i]*1.5)/30; w=.20*spring(tp,3.4,4); key(k,f,(KX[i],0,tb+(.020*S(E_*min(1,tp*5)) if 0<tp<.2 else 0)),(0,w,(tp*2.2*math.exp(-2*tp) if tp>0 else 0)),(1+.5*q,1+.5*q,1-q))
        # the fake one: holds its breath, very badly
        if f<30: tr=.012*S(f*2.6)*(.4+.6*(f>16)); fl.pose(f,(FX,-.004,tb),rot=1.5*S(f*2.1)*(f>16),q=.03+tr,earw=1.7,ear=.25*S(f*.8),kind='roll')
        elif f<P:
            t=(f-30)/30; pq=-.44*math.exp(-4*t)-.10; tr=.02*S(f*2.7)*sm((f-36)/6); fl.pose(f,(FX,-.004,tb),q=pq+tr,ear=1.0*spring(t,3,4)+.2*S(f*2.2)*sm((f-37)/5),earw=1.7*(1-sm((f-32)/4))-.5*sm((f-32)/4),leg=S(f*1.4)*.7,kind='roll')
        else: t=(f-P)/30; hh=abs(S(E_*max(0,t-.24)*2.2))*.030 if t>.24 else 0; fl.pose(f,(FX,-.004,tb+hh),q=.62*math.exp(-6*t)*math.cos(t*17)+.10*S(t*14)*(t>.3),rot=8*S(t*9)*sm(t*3),ear=1.6*spring(t,3,3),earw=.8*spring(t,2.4,2),leg=S(f*1.5),kind='yawn' if t<.36 else 'big')
        # two more were behind the fruit all along: up over the kiwis, down in front, one after the other
        for g,x0,x1,t0 in ((g1,.052,.030,P+4),(g2,-.082,-.080,P+9)):
            t=(f-t0)/30; TF=.46
            if t<0: g.pose(f,(x0,.034,tb),q=-.35,earw=1.6)
            elif t<TF: u=t/TF; g.pose(f,(lerp(x0,x1,u),lerp(.034,-.050,u),tb+.112*4*u*(1-u)*(1.0 if u<.5 else 1)),rot=(-12 if x1<x0 else 12)*S(E_*u),q=.36*math.exp(-4*t)+.10*u,ear=-1.1*S(t*15),leg=S(f*1.8))
            else: t2=t-TF; b2=abs(S(E_*t2*2.2)); g.pose(f,(x1,-.050,tb+.022*b2),rot=7*S(E_*t2*2.2+x1*40),q=land_(t2,.42,9,22)*.8+.16*(b2-.5)*sm(t2*3),ear=.9*S(t2*12),leg=S(f*1.8))
    cam(F0,F1,(.045,-.56,.190),(-.012,-.485,.185),(.022,.0,.082),(-.012,0,.078),(0,-.01,.08),fst=5.6,sh=((3,.002),(30,.003),(P,.005)))
