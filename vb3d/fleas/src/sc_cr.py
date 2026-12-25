from gag import *
# S4 (72 frames): two thieves, one croissant, one needle.
F0,F1=0,71
def build():
    counter(); a,b=night(rot=.0,kpos=(-.45,-.45,.60),rpos=(.55,.45,.5)); a.data.energy=20; b.data.energy=12; bulbs(z=.42,seed=11); area((-.10,-.55,.10),(-.03,0,.03),.30,5.5,(1,.82,.66))
    model('hamburger_buns',(-.10,.27,0),.3,.9); model('brass_pot_01',(.20,.42,0),.4,.75); model('jug_01',(-.25,.44,0),.6,.8); model('food_apple_01',(.165,-.125,0),.3,.7); egg((-.135,-.135,.0185),(1.5,.2,.9))
    cr=obj('croissant',.66,None,(0,0,.12)); A=Flea(['big','yawn'],1.0,1); B=Flea(['sing','roll'],1.02,2); h=Hornet(1.55); HX=.080; k=5.4e-5*1.55; NZ=455*k; ST=29; HIT=35; CARRY=.0405
    NX_=60; TH=lambda f: 90+(6*math.exp(-6*(f-HIT)/30)*math.cos((f-HIT)*.87) if f>=HIT else 0)+25*sm((f-38)/8)
    for f in range(F0-1,F1+2):
        go=min(f,ST); X=-.128+.0029*go; sk=0 if f<ST else (1-math.exp(-7*(f-ST)/30))*.020; X+=sk; run=1-sm((f-ST)/5); st=f*.95
        for q,dx,ph in ((A,.034,0),(B,-.036,1.7)):
            bb=abs(S(st+ph))*.0055*run; t=(f-ST)/30; t2=(f-HIT-2)/30; hop_=0; qq=.05*S(2*(st+ph))*run
            if t>=0: qq+=-.20*math.exp(-6*t)*math.cos(t*18)
            hp=0
            if f>=46: v=(f-46-(0 if q is A else 5))/15; hp=abs(S(E_*v))*.032 if v>0 else 0; qq+=.16*(hp/.032-.4) if v>0 else 0
            kd=(('yawn' if 30<=f<44 else 'big') if q is A else ('roll' if f>=33 else 'sing'))
            q.pose(f,(X+dx,-.004,bb+hp),rot=(7*run+3*S(st+ph)*run-(16*math.exp(-6*t)*math.cos(t*9) if t>=0 else 0)+(5*S(f*.5+ph) if f>46 else 0)),q=qq,ear=(-1.3*run+(1.8*spring(t,3,4) if t>=0 else 0)),earw=(.9*S(f*.42+ph) if f>=46 else 0),leg=1.4*S(st*2+ph)*run+.5*S(f*1.3)*(f>=46),kind=kd)
        # croissant: rides on their heads, does not brake, meets the needle
        cx0=-.128+.0029*ST; 
        if f<ST: c=(X-.001,-.006,CARRY+.0035*abs(S(st+.8))); ro=(0,.05*S(st),0)
        elif f<HIT: t=(f-ST)/30; c=(cx0+.0029*30*t+.20*t,-.006,CARRY+.40*t-1.4*t*t); ro=(0,.9*t,0)
        else:
            t=(f-HIT)/30; px=HX+.012*math.exp(-6*t)+NX_*k; pz=NZ+.0; al=math.radians(TH(f)-90); D_=lerp(.120,.102,1-math.exp(-10*t))+.006*spring(t,5,6); c=(px-D_*math.cos(al),-.004,pz+D_*math.sin(al)-.019*math.cos(al)); ro=(0,al+.16*math.exp(-4*t)*math.cos(t*20),0)
        key(cr,f,c,ro)
        # hornet: drops in on the beat, needle straight at them
        LD=22; t=(f-LD)/30; th=(f-HIT)/30
        if f<LD: z=(LD-f)*.055; hornet_idle(h,f,sway=-2.2,horn=-.9,head=-8,bob=.30)
        else:
            z=0; nod=sm((f-50)/5)*(1-sm((f-60)/6)); hornet_idle(h,f,sway=1.4*spring(t,3,4)+(1.0*spring(th,4,5) if th>0 else 0),horn=1.0*spring(t,4,5)+(-.7*spring(th,4,5) if th>0 else 0),head=9*math.exp(-6*t)-10*nod+(5*math.exp(-6*th)*math.cos(th*16) if th>0 else 0),lean=(4*math.exp(-5*th)*math.cos(th*14) if th>0 else -4*sm((f-LD-2)/4)*(f<HIT)),bob=land_(t,.36)+(.06*spring(th,5,6) if th>0 else 0),flare=.9*math.exp(-6*t))
        key(h.root,f,(HX+(.012*math.exp(-6*th) if th>0 else 0),.0,z),(0,0,0)); dg=TH(f)+(22 if f<LD else -10*math.exp(-9*t)*math.cos(t*30)); nkey(h,f,150-(90*sm((f-LD)/4) if f>=LD else 0),455+(60 if f<LD else 0),dg)
    cam(F0,F1,(-.022,-.56,.160),(.012,-.49,.158),(-.012,0,.058),(.014,0,.062),(0,-.01,.05),fst=5.6,sh=((22,.0035),(35,.0035)))
