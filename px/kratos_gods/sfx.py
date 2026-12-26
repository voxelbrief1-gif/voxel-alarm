# Chase sound kit, everything made here with numpy. fx(name[,length]) -> mono array
import numpy as np, snd
from snd import SR,bp,nz,tm,sweep
from scipy.signal import sosfilt,butter
R=np.random.default_rng(8); S=lambda f:np.cumsum(f)/SR; saw=lambda p:2*(p%1)-1
def flt(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lo(x,b,o=3): return sosfilt(butter(o,b,'low',fs=SR,output='sos'),x)
def env(n,a,r): t=np.arange(n)/SR; d=n/SR; return np.minimum(1,t/a)*np.minimum(1,(d-t)/r).clip(0)
def siren(d=2,sp=.55,ph=0):
    t=tm(d); f=1000+380*np.sin(2*np.pi*sp*t*2-1.2+ph); p=S(f); x=saw(p)*.5+.5*np.sign(np.sin(2*np.pi*p)); return flt(x,500,3400)*.32*env(len(t),.05,.12)
def yelp(d=.9): t=tm(d); f=700+800*((t*5.5)%1); return flt(np.sign(np.sin(2*np.pi*S(f))),500,3800)*.3*env(len(t),.01,.08)
def chop(d=2): t=tm(d); q=(t*12.5)%1; return (lo(R.normal(size=len(t)),700)*3.0*np.exp(-q*7)+np.sin(2*np.pi*62*t)*np.exp(-q*5)*.5+flt(R.normal(size=len(t)),900,2600)*.10*np.exp(-q*9))*env(len(t),.15,.2)*.7
def engine(d=2,f0=78,f1=120): t=tm(d); f=np.linspace(f0,f1,len(t))*(1+.02*np.sin(2*np.pi*9*t)); x=saw(S(f))+.7*saw(S(f*1.505))+.5*saw(S(f*.5)); return lo(x,900)*.22*env(len(t),.06,.12)
def bark(f=430,big=1.0):
    t=tm(.21); q=f*(.75+.55*np.exp(-t*16))*(1+.25*np.minimum(1,t/.02)); x=saw(S(q))+.8*R.normal(size=len(t)); y=flt(x,500,1150)*1.3+flt(x,1700,2700)*.8+lo(x,350)*.35; return y*np.minimum(1,t/.006)*np.exp(-t*15)*.9*big
def barks(d=1.6): 
    o=np.zeros(int((d+.4)*SR)); 
    for k,(a,f,g) in enumerate(((.0,430,1),(.24,410,.9),(.42,560,.6),(.70,440,1),(.92,350,.7),(1.12,520,.7),(1.36,430,.9))):
        if a<d: b=bark(f,g); i=int(a*SR); o[i:i+len(b)]+=b
    return o
def rumble(d=2,f=34): t=tm(d); return (np.sin(2*np.pi*f*t+1.5*np.sin(2*np.pi*3.1*t))*.7+lo(R.normal(size=len(t)),130)*4)*env(len(t),.08,.25)*.45
def tracks(d=2): t=tm(d); q=(t*17)%1; return (rumble(d,41)+flt(R.normal(size=len(t)),1200,4200)*np.exp(-q*14)*.45*env(len(t),.05,.1))
def crush():
    t=tm(.9); x=flt(R.normal(size=len(t)),250,5200)*np.exp(-t*7)*(.5+.5*np.sign(np.sin(2*np.pi*(37*t+8*np.sin(9*t))))); m=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in((311,.3,9),(523,.22,12),(1187,.16,14),(2411,.10,17))); g=np.zeros(len(t))
    for _ in range(26): i=int(R.uniform(.05,.55)*SR); k=tm(.12); b=np.sin(2*np.pi*R.uniform(3500,8500)*k)*np.exp(-k*55)*R.uniform(.04,.14); g[i:i+len(b)]+=b
    return x*.9+m*.8+g+np.sin(2*np.pi*(58*t))*np.exp(-t*8)*.6
def boom(d=1.4): t=tm(d); return np.tanh((np.sin(2*np.pi*S(38+70*np.exp(-t*16)))*np.exp(-t*3.6)*1.5+lo(R.normal(size=len(t)),900)*2.2*np.exp(-t*14)))*.85
def horn(d=1.3):
    t=tm(d); x=sum(saw(f*t*(1+.002*np.sin(2*np.pi*4*t))) for f in(87.3,110.5,130.8,174.6)); return lo(x,650)*.26*env(len(t),.07,.30)*(1+.25*np.sin(2*np.pi*23*t))
def bonk(): t=tm(.5); return np.sin(2*np.pi*S(180+210*np.exp(-t*22)))*np.exp(-t*12)*.9+flt(R.normal(size=len(t)),700,5200)*np.exp(-t*55)*.8+sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in((742,.25,11),(1290,.18,15),(2210,.10,20)))
def squeal(): t=tm(.42); f=2350+180*np.sin(2*np.pi*6*t); return np.sin(2*np.pi*S(f))*.16*env(len(t),.05,.12)
def wah(d=.9):
    t=tm(d); q=t*5.4; f=230*(1+.16*np.sin(2*np.pi*q*.5)); x=saw(S(f)); m=.5+.5*np.sin(2*np.pi*q-1.5); y=flt(x,300,900)*(1-m)+flt(x,800,2200)*m; return np.tanh(y*1.8)*(.25+.75*np.abs(np.sin(np.pi*q)))*.40*env(len(t),.02,.08)
def ufo(d=2): t=tm(d); f=520+190*np.sin(2*np.pi*6.5*t)+90*np.sin(2*np.pi*.8*t); return (np.sin(2*np.pi*S(f))+.35*np.sin(2*np.pi*S(f*2.01)))*.20*env(len(t),.12,.2)+np.sin(2*np.pi*55*t)*.10*env(len(t),.1,.2)
def riser(d=1.2): t=tm(d); return (sweep(R.normal(size=len(t)),300,6500,.5)*.55+np.sin(2*np.pi*S(180*(6**(t/d))))*.12)*(t/d)**2*np.minimum(1,(d-t)/.02)
def tick(k=0): t=tm(.09); f=880*2**(k/12); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*48)*.40
def ding(k=0): t=tm(.7); f=784*2**(k/12); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,a,q in((1,.34,6),(2.0,.18,8),(3.01,.10,11),(4.2,.06,15)))+bp(nz(t),2500,9000)*np.exp(-t*130)*.18
def rewind(): t=tm(.42); return (np.sin(2*np.pi*S(2600*np.exp(-t*4.5)+60*np.sin(2*np.pi*38*t)))*.22+sweep(R.normal(size=len(t)),5200,500,.4)*.35)*env(len(t),.01,.08)
def jump(d=1.3): t=tm(d); return sweep(R.normal(size=len(t)),350,2200,.45)*np.sin(np.pi*t/d)**1.3*.7+engine(d,150,230)*.6
def screech(d=.55): t=tm(d); f=1500+260*np.sin(2*np.pi*31*t); return flt(saw(S(f)),900,4200)*.20*env(len(t),.02,.15)+flt(R.normal(size=len(t)),1200,3600)*.2*env(len(t),.02,.15)
def fx(k,*a):
    if k in globals() and k not in('fx','flt','lo','env','bp','nz','tm','sweep'): return globals()[k](*a)
    return snd.fx(k)
