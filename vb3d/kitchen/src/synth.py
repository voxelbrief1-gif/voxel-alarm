"""own synthesis kit: no samples, no other creator's sound"""
import numpy as np, random, wave, sys
SR=48000; N=360; T=N/30; L=int(T*SR); rnd=np.random.default_rng(5); r=random.Random(3)
buf={'fx':np.zeros((L,2)),'mu':np.zeros((L,2)),'vo':np.zeros((L,2))}
def add(bus,x,f,g=1,pan=0):
    i=int(f/30*SR); x=np.asarray(x)*g; idx=(i+np.arange(len(x)))%L; a=(pan+1)*np.pi/4; np.add.at(buf[bus][:,0],idx,x*np.cos(a)*1.2); np.add.at(buf[bus][:,1],idx,x*np.sin(a)*1.2)
tt=lambda d: np.arange(int(d*SR))/SR
mid=lambda n: 440*2**((n-69)/12)
def filt(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4); return np.fft.irfft(X,len(x))
noise=lambda d: rnd.standard_normal(int(d*SR))
def pizz(n,d=.55,b=1): t=tt(d); f=mid(n); return sum(np.sin(2*np.pi*f*k*t*(1+.0004*k*k))*np.exp(-t*(5.5+2.6*k))/k**1.1 for k in range(1,9))*(1-np.exp(-t*900))*.5*b
def bell(n,d=1.6): t=tt(d); f=mid(n); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,.8,3),(2.76,.45,5),(5.4,.25,8),(8.9,.12,14)))*(1-np.exp(-t*2500))
def pop(f0=420,d=.09,up=1.9): t=tt(d); ph=2*np.pi*np.cumsum(f0*(1+(up-1)*(t/d)))/SR; return np.sin(ph)*np.exp(-t*38)*(1-np.exp(-t*2000))
def thud(f=130,d=.16): t=tt(d); return np.sin(2*np.pi*np.cumsum(f*np.exp(-t*9)+45)/SR)*np.exp(-t*26)+.25*filt(noise(d),200,2500)*np.exp(-t*70)
def voice(p,d,vow='a',breath=.03,vib=.02,atk=.03,rel=.06):
    """p = list of (time share, Hz); little creature voice, formants shifted up"""
    t=tt(d); f=np.interp(t/d,[q[0] for q in p],[q[1] for q in p])*(1+vib*np.sin(2*np.pi*7*t)*np.minimum(1,t*5)); ph=2*np.pi*np.cumsum(f)/SR; x=np.zeros_like(t); F={'a':((1150,220,1),(1850,260,.6),(3900,500,.25)),'o':((700,150,1),(1250,200,.45),(3600,500,.12)),'u':((520,120,1),(1100,180,.25),(3300,400,.08)),'e':((760,150,1),(2500,300,.6),(4000,500,.3))}[vow]
    for k in range(1,26):
        fk=f*k; A=sum(a/(1+((fk-c)/w)**2) for c,w,a in F); x+=np.where(fk<15000,A,0)*np.sin(ph*k)/k**.35
    x=x/np.abs(x).max()+breath*filt(noise(d+.01)[:len(t)],1500,8000); return x*np.minimum(1,t/atk)*np.minimum(1,(d-t)/rel)

def whoosh(d,lo=500,hi=4000,up=True): t=tt(d); e=(t/d)**2 if up else (1-t/d)**1.6*np.minimum(1,t*60); return filt(noise(d+.01)[:len(t)],lo,hi)*e
def slide(f0,f1,d,g=1): t=tt(d); return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(t/d))/SR)*np.minimum(1,t*80)*np.minimum(1,(d-t)*25)*g
def boing(f0=160,d=.5): t=tt(d); f=f0*(1+.9*np.exp(-t*5)*np.sin(2*np.pi*9*t))*(1+.6*t); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.exp(-t*6)*np.minimum(1,t*300)*.6
def clank(f=420,d=.5,k=10): t=tt(d); return sum(a*np.sin(2*np.pi*f*m*t+m)*np.exp(-t*k*(1+.25*i)) for i,(m,a) in enumerate(((1,.7),(1.47,.6),(2.09,.5),(2.56,.4),(3.9,.3),(5.3,.2))))*np.minimum(1,t*2000)*.5
def crunch(d=.16): t=tt(d); g=(rnd.random(len(t))>.985)*rnd.standard_normal(len(t))*6; return filt(g+noise(d+.01)[:len(t)]*.35,900,6500)*np.exp(-t*20)
def snap(): t=tt(.09); return filt(noise(.10)[:len(t)],1400,5200)*np.exp(-t*55)
def coin(n=88): return np.concatenate([bell(n,.07),bell(n+5,.5)])*.5
def yip(f0,g=1,v='a'): return voice([(0,f0),(.35,f0*1.55),(1,f0*1.05)],r.uniform(.10,.17),v,.05)*g
