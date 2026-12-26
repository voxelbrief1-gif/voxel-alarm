# pictures for thumbnails and covers: python3 thr.py [ids]
import sys,cv2,os; from shots import *
def t1(W,H):   # Poseidon in chains, the sea standing up behind the town
    g='POSEIDON'; w=world((off(g),),'athens'); x,y=ATH; at=TR(x-.62,y+.45,.06,.30,3.35)
    m=[M('g_POSEIDON').at(at),coil((x-.62,y+.45),.40,.15,.33,2.0,.06),chain(V3(x-2.6,y+.9,1.1),V3(x-.95,y+.5,.50),.02,.06,1.,.03)]
    return w,st(D,t=3.,foam=.3,ex=.92),cm((x-.75,y-1.75,.66),(x-.10,y+.2,.42),u=0,lens=30,ap=.004),cat(m),[],wv(w,3.,ll(24.9,38.9),1.25,.05,.80,.30)
def t1c(W,H): 
    w,s,c,m,fx,v=t1(W,H); x,y=ATH; return w,s,cm((x-1.05,y-1.75,.66),(x-.52,y+.2,.36),u=0,lens=30,ap=.004),m,fx,v
def t2(W,H):   # Aphrodite untouched, everything behind her broken
    s=st(DEAD,ex=2.3,t=2.,wl=.17,bg=(.05,.085,.15),lights=[(1.2,1.2,3.3,.3,9.5,5.2,3.4)]); return world(K8),s,cm((.3,-4.6,2.5),(.6,5,2.35),u=0,lens=34,ap=.012,foc=7.6),M('g_APHRODITE').at(TR(2.35,3.2,.95,1.25,math.pi+.25)),[],None
def t2b(W,H):
    s=st(DEAD,ex=2.3,t=2.,wl=.17,bg=(.05,.085,.15),lights=[(-.3,1.2,3.3,.3,9.5,5.2,3.4)]); return world(K8),s,cm((.3,-4.6,2.5),(.6,5,2.35),u=0,lens=34,ap=.012,foc=7.6),M('g_APHRODITE').at(TR(.62,3.2,.95,1.25,math.pi+.25)),[],None
def t3(W,H):   # his shadow over Greece, half of it dead
    s=st(D,t=2.,wilt=13.,wc=(9.5,2.),ex=.95); return world(('ARES','ATHENA','HERA')),s,cm((0,-17.5,9.5),(0,1.2,.9),u=0,lens=33),None,[shadow((-1.5,-19,-1),(.10,1,-.38),13.,.80)],None
def t4(W,H):   # people on the last rock
    F=st(N,t=3.,ex=2.2,sky=(.22,.34,.52)); w=world(K6,'crete'); x,y=pk('crete',0)[:2]; return w,F,cm((x-.55,y-.95,.36),(x+.10,y+.1,.25),u=0,lens=38,ap=.005),folk(w.L2,crowd(w.L2,(x,y),9,.16,0,2),.16,3.,None),[rain(3.,2600,1.)],None
def t5(W,H):   # what the people on the rock hear
    w=world(K6,'crete'); x,y=pk('crete',0)[:2]; p=V3(x+.10,y-.62,.56); return w,st(N,t=3.,ex=2.3,sky=(.22,.34,.52),bg=(.05,.085,.15)),cm((x-.05,y-1.25,.45),(x+.0,y+.1,.44),u=0,lens=34,ap=.0015),ob(folk(w.L2,crowd(w.L2,(x,y),9,.16,0,2),.16,3.,None),fly(p,-.35,.21,.07,.0)),[swarm(3.,900,(x,y+.5,.55),(.8,.6,.35),4,.006)],None
def sc(W,H):   # Short cover: Hera over the town, green on one side, dead on the other
    g='HERA'; w=world((off(g),),'athens'); x,y=ATH; c=(x-.30,y+.42); at=TR(c[0],c[1],.10,.36,math.pi+.15)
    m=[M('g_HERA').at(at),coil(c,.36,.22,.40,2.0,.06),chain(V3(c[0]-2.,c[1]+.4,1.0),V3(c[0]-.35,c[1],.40),.02,.06,1.,.03)]
    return w,st(D,t=3.,ex=.92,wilt=2.95,wc=(x+2.6,y-.3)),cm((x-.30,y-1.75,.86),(x-.28,y+.2,.30),u=0,lens=27,ap=.004),cat(m),[],None
def draw(n,W,H): w,s,c,m,fx,wv_=globals()[n](W,H); return w.draw(s,c,W,H,1,m,fx,wv_)
if __name__=='__main__':
    os.makedirs('th',exist_ok=True)
    for n in sys.argv[1:]:
        n,_,z=n.partition(':'); W,H=[int(v) for v in (z or '960x540').split('x')]; cv2.imwrite(f'th/{n}_{W}x{H}.png',draw(n,W,H)[:,:,::-1]); print(n)
