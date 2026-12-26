# sounds and music of the gods videos, all made here with numpy
from sndg import *; from western import pluck
def lg(d): t=tm(d); return (flt(nz(len(t)),350,9000)*np.exp(-t*7)*.8+lo(nz(len(t)),420)*np.exp(-t*5)*1.7)
def shatter(d=2.2):
    o=np.zeros(int((d+.6)*SR)); x=lg(.7); o[:len(x)]+=x*1.1; b=np.sin(2*np.pi*np.cumsum(38+60*np.exp(-tm(1.)*12))/SR)*np.exp(-tm(1.)*4)*.9; o[:len(b)]+=b
    for k in range(34):
        t0=.05+(R.random()**1.6)*d*.75; l=R.uniform(.03,.10); t=tm(l+.08); f=R.uniform(700,3600); y=(flt(nz(len(t)),f*.6,min(15000,f*2.4))*np.exp(-t*(1/l)*1.7)+np.sin(2*np.pi*f*.6*t)*np.exp(-t*55)*.18)*R.uniform(.15,.55)*(1-t0/d*.7); i=int(t0*SR); o[i:i+len(y)]+=y
    return o*.8
def links(d=1.,n=9):
    o=np.zeros(int((d+.4)*SR))
    for k in range(n):
        t0=d*(k+R.random()*.7)/n; t=tm(.18); y=sum(a*np.sin(2*np.pi*f*(1+R.random()*.04)*t)*np.exp(-t*w) for f,a,w in((1850,.16,38),(2740,.12,48),(4100,.08,60)))+flt(nz(len(t)),2000,9000)*np.exp(-t*120)*.18; i=int(t0*SR); o[i:i+len(y)]+=y*R.uniform(.5,1)
    return o
def rainy(d): t=tm(d); return (flt(nz(len(t)),900,9000)*.13+lo(nz(len(t)),500)*.35)*env(len(t),.25,.35)
def wind(d): t=tm(d); a=.5+.5*np.sin(2*np.pi*.23*t+R.random()*6); return (flt(nz(len(t)),240,900)*.5*(.3+.7*a)+flt(nz(len(t)),900,1700)*.10*a**3)*env(len(t),.3,.4)
def thunder(d=2.8): t=tm(d); return (lo(nz(len(t)),160)*3.2*np.exp(-t*1.5)*(.6+.4*np.sin(2*np.pi*5*t+2*np.sin(9*t)))+flt(nz(len(t)),300,5000)*np.exp(-t*9)*.7)
def roar(d=2.6): t=tm(d); e=np.sin(np.pi*np.minimum(1,(t/d))**.8)**1.3; return (lo(nz(len(t)),420)*1.9+flt(nz(len(t)),500,5200)*.34)*e
def flies(d,g=1.):
    t=tm(d); o=np.zeros(len(t))
    for k in range(9): f=R.uniform(165,235); p=np.cumsum(f*(1+.05*np.sin(2*np.pi*R.uniform(.7,2.3)*t+R.random()*6)+.012*np.sin(2*np.pi*23*t)))/SR; o+=(2*(p%1)-1)*(.35+.65*np.sin(2*np.pi*R.uniform(.3,1.1)*t+R.random()*6)**2)
    return flt(o,300,3600)*.055*g*env(len(t),.12,.2)
def soul(d=2.): 
    t=tm(d); o=0
    for k in range(5): f=R.uniform(420,980); f_=f*(1+.10*np.sin(2*np.pi*R.uniform(.2,.6)*t+R.random()*6)); q=np.cumsum(f_)/SR; o=o+(np.sin(2*np.pi*q)*.05+flt(nz(len(t)),f*.92,f*1.08)*.16)*np.sin(np.pi*np.clip((t/d*1.25-R.random()*.25),0,1))**1.5
    return o
def wither(d=1.6):
    o=lo(nz(int(d*SR)),700)*.10*env(int(d*SR),.2,.3)
    for k in range(int(70*d)): i=int(R.random()*(d-.06)*SR); y=flt(nz(int(.02*SR)),1500,9000)*np.exp(-tm(.02)*260)*R.uniform(.1,.6); o[i:i+len(y)]+=y
    return o*.9
def creak(d=1.4): t=tm(d); f=95+45*np.sin(2*np.pi*.9*t)+25*t; q=np.cumsum(f)/SR; return flt((q%1<.12).astype('f8')-.12,260,2300)*1.3*env(len(t),.08,.25)*(.5+.5*np.sin(2*np.pi*3.3*t)**2)
def chime(ms=(74,78,81,86)): 
    o=np.zeros(int(3.2*SR))
    for k,m in enumerate(ms): b=bell(m); i=int(k*.11*SR); o[i:i+len(b)]+=b[:len(o)-i]
    return o
def lyre(m,d=2.4,g=1): x=pluck(n2(m),d,.62,int(m)); return x*np.exp(-tm(d)[:len(x)]*1.5)*.42*g
def frame(g=1.): t=tm(.6); return (np.sin(2*np.pi*np.cumsum(62+58*np.exp(-t*28))/SR)*np.exp(-t*8)*.8+lo(nz(len(t)),1100)*np.exp(-t*42)*.55)*g
def choir(ch,d):
    t=tm(d); x=np.zeros((len(t),2))
    for m in ch:
        for c,p in((-.10,-.5),(.0,0),(.10,.5)):
            f=n2(m+c)*(1+.004*np.sin(2*np.pi*(4.6+c*3)*t+R.random()*6)); q=np.cumsum(f)/SR+R.random(); w=(2*(q%1)-1); y=flt(w,430,820)*1.0+flt(w,1000,1450)*.45+lo(w,300)*.5; x[:,0]+=y*(1-max(0,p)); x[:,1]+=y*(1+min(0,p))
    return x*(np.minimum(1,t/1.0)*np.minimum(1,(d-t)/1.2).clip(0))[:,None]*.05
CHD=[(38,50,57,62,65),(34,46,53,58,62),(31,43,50,55,58),(33,45,52,57,61)]           # Dm Bb Gm A
MO=[(0,74),(.75,72),(1.5,69),(2.5,65),(4,70),(5.5,69),(6.5,65),(8,67),(8.75,70),(9.5,74),(11,72),(12,73),(13.5,69),(14.5,64)]
def score(mx,secs,bpm=76,seed=0):
    "secs (t0,t1,level): 1 low choir, 2 + lyre tune, 3 + plucked pulse, 4 + drums"
    B=60/bpm; bar=4*B; k=0; t=0; lv=lambda x:next((l for a,b,l in secs if a<=x<b),0)
    while t<mx.T:
        l=lv(t+.01); c=CHD[k%4]
        if l>=1: p=choir(c[1:4],bar+1.2); i=int(t*SR); n=min(len(p),len(mx.M)-i); mx.M[i:i+n]+=p[:n]; tt=tm(bar*.95); mx.put(t,np.sin(2*np.pi*n2(c[0])*tt)*env(len(tt),.05,.5)*.12,1,0,'M')
        for b,m in MO:
            if b//4==k%4 and lv(t+(b%4)*B)>=2: mx.put(t+(b%4)*B,lyre(m,2.6,.85),1,-.2,'M'); mx.put(t+(b%4)*B+.012,lyre(m-12,2.6,.35),1,.2,'M')
        for q in range(8):
            z=t+q*B/2; l=lv(z)
            if l>=3: mx.put(z,lyre(c[1+(q*2)%4]+(12 if q%4==3 else 0),1.1,.38),1,.35,'M')
            if l>=4 and q in(0,3,6): mx.put(z,frame(.75 if q==0 else .45),.62,0,'M')
            if l>=4 and q%2: mx.put(z,hat(),.22,.3,'M')
        t+=bar; k+=1
