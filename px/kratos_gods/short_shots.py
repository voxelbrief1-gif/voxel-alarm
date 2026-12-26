# the Short, 9:16. Same rooms as the long, own shots
from shots import *
B0=dict(wilt=60.); HD=('HERA',); H2=HD+('HELIOS',); H3=H2+('HERMES',); H4=H3+('POSEIDON',)
WN=st(N,wilt=60.,wl=0.,murk=.25); WD=st(D,wilt=60.)
UN=tuple(('pl0_'+n,(*rim(a,11.95),1,math.radians(a)+math.pi/2)) for n,a in (('ARTEMIS',261.5),('APOLLO',278.5)))
def s1a(u,q,d,t): g='HERA'; return world((off(g),)),st(D,t=t,ex=.95),inward(g,6.3-.7*io(u),2.6,-1.1+.3*u,1.62,30),kill(g,q,.50,V3(-3,-3,4.4),1,.17,2.0,.98,.2,.95),[dust(g,q-.50,col=(.42,.46,.38))],None
def s1b(u,q,d,t): f=near(.5,.3,.05,2.6); return slope('thes',(-3.36,4.02),HD,D,.62,-1.30,1.05,.40,30,.006,f)(u,q,d,t)
def s2a(u,q,d,t): p=P0('HERA',9.,0); return world(HD),st(D,t=t,wilt=lp(2.,21.,u**.8),wc=(p[0],p[1])),((0.01,-13.5+1.5*u,15.5),(0,.6,0),31,0,None,.03),None,[],None
def s3a(u,q,d,t): g='HELIOS'; b=blend(WD,WN,io((q-.5)/.6)); p=P0(g,11.8,4.4); k=1-io((q-.45)/.3); return world(HD+(off(g),)),st(b,t=t,lights=[(p[0]-.6,p[1],p[2],.4,5*k,3.6*k,1.6*k)]),inward(g,8.0,2.6,-2.0+.4*u,3.0,30),kill(g,q,.5,rs(g,-6,5.2),1,.17,2.4,.78,.6,2.3),[dust(g,q-.5,col=(.26,.21,.14)),spark(p,q-.5,200)]+([glow(p,.75,(1,.72,.3),.7*k)] if k>.01 else []),None
def s3b(u,q,d,t): b=blend(WD,WN,io(u*1.7)); return world(H2),st(b,t=t),cm((-1.5,-17.5,7.6),(0,.9,1.2),(-1.2,-16.5,7.0),(0,1,1.2),u,31),None,[],None
def s4a(u,q,d,t): g='HERMES'; k=max(0,q-.5); return world(H2+(off(g),)),st(WN,t=t,ex=2.05),inward(g,7.4,2.5,-1.8+.4*u,1.62,31),kill(g,q,.5,rs(g,6,4.3),1,.16,2.0,.74,.2,.85),[swarm(t,int(9000*min(1,k*1.8)),tuple(P0(g,11.95-1.8*k,2.4+.4*k)),(.5+1.0*k,.5+1.3*k,.8+.6*k),6,.012)] if k>0 else [],None
def s4b(u,q,d,t): p=V3(-.75+.25*(1-eo(u*2.2))+.04*math.sin(t*7),-9.3,2.95+.06*math.sin(t*5)); return world(H3),st(WN,t=t,ex=2.2),cm((-.7,-12.6,3.0),(-.75,-9.3,3.28),(-.7,-12.0,3.0),(-.70,-9.3,3.22),u,33),ob(fly(p,-.25,1.10,t,.06),fly(p+V3(1.0,2.2,1.5),-.5,1.0,t+.3),fly(p+V3(-1.0,2.8,-1.2),.1,1.,t+.7)),[swarm(t,420,(0,-5.5,3.),(3,2.4,3.0),4,.03)],None
def s5a(u,q,d,t): g='POSEIDON'; return world(H3+(off(g),)),st(WN,t=t,ex=2.2),inward(g,7.6-.6*u,2.5,-1.6+.4*u,1.75,30),kill(g,q,.5,V3(-3.5,-1.5,3.2),1),[dust(g,q-.5)],None
def s5b(u,q,d,t): w=world(H4,'athens'); c=ll(24.6,36.9); k=.95+1.75*u; f=flash(q,(.25,)); return w,st(WN,t=t,foam=.3,ex=2.1,flash=.35*f),cm((ATH[0]-1.25,ATH[1]+.45,.95),(ATH[0]+.30,ATH[1]-.50,.20),(ATH[0]-1.35,ATH[1]+.6,1.05),(ATH[0]+.30,ATH[1]-.45,.25),u,30,.010),None,[],wv(w,t,c,k,.06,.52,.22)
def s5c(u,q,d,t): return world(H4),st(WN,t=t,wl=lp(.02,.20,io(u)),foam=.35,ex=1.6),cm((0,-16.5,9.6),(0,1.0,.4),(0,-15.6,9.0),(0,1.0,.4),u,31),None,[rain(t,2600,.9)],None
def s6a(u,q,d,t): return world(H4,None,False,UN),st(N,t=t,wilt=60.,ex=2.1,lights=[(-1.8,-8.6,3.0,.3,1.2,1.5,2.),(1.8,-8.6,3.0,.3,1.2,1.5,2.)]),cm((-2.3,-5.2,2.9),(-2.0,-11.6,1.9),(2.3,-5.2,2.9),(2.0,-11.6,1.9),u,31,.03),None,[],None
def s7a(u,q,d,t): g='APHRODITE'; p=P0(g,10.6,3.4); return world(H4),st(N,t=t,wilt=60.,ex=1.75,lights=[(p[0],p[1]-1.3,p[2],.3,5.5,3.4,2.6)]),inward(g,7.2-.9*u,2.7,-2.0+.6*u,1.5,31),None,[shadow((6.5,-9.5+9*u,-2.0),(1,.05,-.02),7.0,.7,ch=True)],None
def s7b(u,q,d,t):
    "the loop shot: the wreck runs backwards into the first picture; its next frame would be s1a frame 0 (same camera, chain, light, clock)"
    g='HERA'; z=q-d; t=40+z; k=io(q/(d*.72)); qk=z+(2.0+d)*max(0,1-q/(d-.7))**1.4; e=(1-u)**3
    return world((off(g),)),st(blend(st(D,ex=.95),st(WN,ex=2.05),1-k),t=t),inward(g,6.3+2.2*e,2.6,-1.1+.15*z-1.3*e,1.62,30),kill(g,qk,.50,V3(-3,-3,4.4),1,.17,2.0,.98,.2,.95),[dust(g,qk-.50,col=(.42,.46,.38))],None
if __name__=='__main__':
    import sys,cv2,time,multiprocessing as mp
    from ssheet import go,ORD
    J=[(i,float(u)) for i in ORD for u in sys.argv[2].split(',') if len(sys.argv)<4 or i in sys.argv[3].split(',')]
    with mp.get_context('spawn').Pool(3) as pl: R=pl.map(go,J,chunksize=2)
    c=9; R+=[R[0]*0]*(-len(R)%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)])[:,:,::-1])
