# all sounds and music for the garage videos, made here with numpy. nothing sampled.
import numpy as np, math, json, sys, subprocess, soundfile as sf
import sfx; from sfx import flt,lo,env,bark,crush,rumble,boom,bonk,engine,riser,tick,ding,S as cum
from scipy.signal import sosfilt,butter
SR=48000; R=np.random.default_rng(29); tm=lambda d:np.arange(int(d*SR))/SR; nz=lambda n:R.normal(size=n); n2=lambda m:440*2**((m-69)/12)
def buzz(d=.5): t=tm(d); g=(np.sin(2*np.pi*13*t)>-.2)*(np.sin(2*np.pi*7.3*t+1)>-.5); return (np.sign(np.sin(2*np.pi*120*t))*.10+flt(nz(len(t)),1800,7000)*.18)*g*env(len(t),.005,.05)
def paper(): t=tm(.55); return flt(nz(len(t)),900,9000)*np.repeat(R.random(-(-len(t)//700)),700)[:len(t)]**2*np.exp(-t*4.5)*.75
def pin(): t=tm(.16); return (np.sin(2*np.pi*230*t)*np.exp(-t*60)*.5+flt(nz(len(t)),1500,8000)*np.exp(-t*200)*.7)
def whoosh(d=.42): t=tm(d); x=flt(nz(len(t)),300,3600); return x*np.sin(np.pi*t/d)**2.4*.55
def swell(d=1.0): t=tm(d); return lo(nz(len(t)),900)*(t/d)**2.5*1.5*np.minimum(1,(d-t)/.03)
def pop(): t=tm(.13); return np.sin(2*np.pi*np.cumsum(420+1100*t/.13)/SR)*np.exp(-t*30)*.55
def gone(): t=tm(.35); return np.sin(2*np.pi*np.cumsum(900*np.exp(-t*11)+90)/SR)*np.exp(-t*13)*.45+flt(nz(len(t)),1200,6000)*np.exp(-t*26)*.25
def door(d=.55): t=tm(d); f=170+110*np.sin(2*np.pi*1.7*t)+130*t; x=flt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(R.random(len(t))>.3),450,2600)*np.sin(np.pi*t/d)*.30; k=tm(.2); h=(np.sin(2*np.pi*95*k)*np.exp(-k*26)+lo(nz(len(k)),1800)*np.exp(-k*60)*1.6)*.6; o=np.zeros(len(t)+len(k)); o[:len(t)]+=x; o[len(t)-2000:len(t)-2000+len(k)]+=h; return o
def knock(): t=tm(.7); q=lambda o:(t>=o)*np.exp(-np.maximum(t-o,0)*50)*(np.sin(2*np.pi*165*np.maximum(t-o,0))+.4*np.sin(2*np.pi*395*np.maximum(t-o,0))); return (q(0)+q(.18)+q(.36))*.7
def roller(d=1.4):
    t=tm(d); q=(t*13)%1; return (flt(nz(len(t)),180,2600)*(.35+np.exp(-q*9))*.35+np.sin(2*np.pi*58*t)*.12)*env(len(t),.05,.12)
def clang(): t=tm(.9); return (np.sin(2*np.pi*70*t)*np.exp(-t*9)+lo(nz(len(t)),1500)*np.exp(-t*24)*1.8+sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*w) for f,a,w in((412,.10,9),(655,.07,12),(1130,.04,16))))*.7
def switch(): t=tm(.10); return flt(nz(len(t)),900,8000)*np.exp(-t*190)*.9+np.sin(2*np.pi*310*t)*np.exp(-t*90)*.4
def chain(d=2.4): t=tm(d); f=640+190*np.sin(2*np.pi*.42*t); return flt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),700,3800)*np.maximum(0,np.sin(2*np.pi*.84*t))**4*.16*env(len(t),.1,.3)+flt(nz(len(t)),200,900)*.05*env(len(t),.4,.4)
def sea(d): t=tm(d); return (lo(nz(len(t)),700)*2.2*(.45+.55*np.sin(2*np.pi*.16*t-1)**2)+flt(nz(len(t)),1800,6500)*.16*(.3+.7*np.sin(2*np.pi*.16*t-1.5)**4))*env(len(t),.35,.45)*.55
def air(d): t=tm(d); return (lo(nz(len(t)),260)*1.2+np.sin(2*np.pi*60*t)*.018+np.sin(2*np.pi*120*t)*.010)*env(len(t),.15,.25)*.5
def birds(d):
    o=np.zeros(int(d*SR)); t=.1
    while t<d-.5:
        l=R.uniform(.06,.12); k=tm(l); f=R.uniform(2600,4300); b=np.sin(2*np.pi*np.cumsum(f+900*np.sin(2*np.pi*k/l))/SR)*np.sin(np.pi*k/l)**2*.05
        for q in range(R.integers(1,5)): i=int((t+q*.13)*SR); n=min(len(b),len(o)-i); o[i:i+n]+=b[:n] if n>0 else 0
        t+=R.uniform(.5,1.5)
    return o+lo(nz(len(o)),500)*.16*env(len(o),.2,.3)
def murmur(d=1.6):
    t=tm(d); x=np.zeros(len(t))
    for i in range(14): f=R.uniform(110,230); o=R.uniform(0,d*.7); l=R.uniform(.12,.3); q=t-o; w=(q>=0)&(q<l); x+=np.sign(np.sin(2*np.pi*f*q))*np.sin(np.clip(q/l,0,1)*np.pi)*w
    return (flt(x,350,1000)+.6*flt(x,1100,2300))*.10*env(len(t),.05,.3)
def putter(d=1.6,die=True): t=tm(d); f=np.linspace(26,11 if die else 24,len(t)); ph=np.cumsum(f)/SR; q=ph%1; return (lo(nz(len(t)),1400)*np.exp(-q*8)*1.5+np.sin(2*np.pi*72*t)*np.exp(-q*6)*.6)*env(len(t),.04,.3)*(1 if not die else np.clip(1.25-t/d,0,1))*.8
def pen(d=1.6): t=tm(d); return flt(nz(len(t)),2300,8500)*(.25+.75*np.abs(np.sin(2*np.pi*4.1*t+np.sin(3*t))))*env(len(t),.03,.08)*.20
def sub(): t=tm(1.6); return np.sin(2*np.pi*np.cumsum(34+46*np.exp(-t*9))/SR)*np.exp(-t*2.6)*.95
def bell(m=81): t=tm(2.4); return sum(a*np.sin(2*np.pi*n2(m)*k*t)*np.exp(-t*q) for k,a,q in((1,.20,1.8),(2.0,.07,2.8),(2.99,.05,4),(4.1,.02,6)))
def saucer(d=3): t=tm(d); f=330+60*np.sin(2*np.pi*3.1*t)+40*np.sin(2*np.pi*.5*t); return (np.sin(2*np.pi*np.cumsum(f)/SR)*.10+np.sin(2*np.pi*np.cumsum(f*1.503)/SR)*.05+np.sin(2*np.pi*52*t)*.10)*env(len(t),.4,.6)
class Mix:
    def __init__(s,T): s.T=T; s.N=int(round(T*SR)); s.X=np.zeros((s.N+6*SR,2)); s.M=np.zeros((s.N+6*SR,2))
    def put(s,t,x,g=1.0,pan=0,bus='X'):
        i=int(max(0,t)*SR); B=getattr(s,bus); k=min(len(x),len(B)-i)
        if k>0: B[i:i+k,0]+=x[:k]*g*(1-max(0,pan)); B[i:i+k,1]+=x[:k]*g*(1+min(0,pan))
def piano(m,d=3.2,g=1.0): t=tm(d); f=n2(m); return g*sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t+.3*k)*np.exp(-t*(1.1+.75*k)) for k,a in((1,.34),(2,.15),(3,.07),(4,.035),(5,.018)))*np.minimum(1,t/.004)+g*lo(nz(len(t)),900)*np.exp(-t*60)*.10
def pad(ch,d,fc=700): 
    t=tm(d); x=np.zeros((len(t),2))
    for m in ch:
        for c,p in((-.07,-.6),(.0,0),(.08,.6)): q=(n2(m+c)*t+R.random())%1; w=(2*q-1); x[:,0]+=w*(1-max(0,p)); x[:,1]+=w*(1+min(0,p))
    e_=np.minimum(1,t/1.2)*np.minimum(1,(d-t)/1.4).clip(0); l=.75+.25*np.sin(2*np.pi*.11*t); return np.stack([lo(x[:,i],fc,2) for i in(0,1)],1)*(e_*l)[:,None]*.030
def kick(): t=tm(.35); return np.sin(2*np.pi*np.cumsum(44+95*np.exp(-t*34))/SR)*np.exp(-t*10)*.8
def hat(): t=tm(.05); return flt(nz(len(t)),6500,14000)*np.exp(-t*90)*.20
CHS=[(45,57,60,64),(41,53,57,60),(38,50,53,57),(40,52,56,59)]     # Am F Dm E
MOT=[(0,76),(1.5,72),(3,69),(4,77),(5.5,72),(7,69),(8,74),(9.5,69),(11,65),(12,71),(13.5,68),(15,64)]
def music(mx,secs,bpm=84):
    "secs: (t0,t1,level) level 0 none, 1 pad only, 2 pad+piano, 3 +pulse, 4 +drums"
    B=60/bpm; bar=4*B; k=0; t=0
    lv=lambda x:next((l for a,b,l in secs if a<=x<b),0)
    while t<mx.T:
        l=lv(t+.01); c=CHS[(k//1)%4]
        if l>=1: p=pad(c[1:] if l<4 else c[1:]+(c[1]+12,),bar+1.4,520 if l<3 else 900); i=int(t*SR); n=min(len(p),len(mx.M)-i); mx.M[i:i+n]+=p[:n]; tt=tm(bar*.95); mx.put(t,np.sin(2*np.pi*n2(c[0]-12+12*(c[0]<41))*tt)*env(len(tt),.05,.5)*.13,1,0,'M')
        for b,m in MOT:
            if b//4==k%4 and lv(t+(b%4)*B)>=2: mx.put(t+(b%4)*B,piano(m,2.8,.42),1,-.25 if m>70 else .25,'M')
        for q in range(8):
            z=t+q*B/2; l=lv(z)
            if l>=3: mx.put(z,piano(c[1+(q*2)%3]+12*(q%2),.9,.17),1,.35,'M')
            if l>=4 and q in(0,3,4): mx.put(z,kick(),.42,0,'M')
            if l>=4: mx.put(z,hat(),.35 if q%2 else .18,.3,'M')
        t+=bar; k+=1
def finish(mx,V,out,duck=9.5,mdb=-27,xg=.55,wet=.0,loop=False):
    N=mx.N; V=np.pad(V,(0,max(0,N-len(V))))[:N]; e=__import__('scipy.ndimage',fromlist=['x']).uniform_filter1d((np.abs(V)>.004).astype('f4'),int(.22*SR),mode='wrap' if loop else 'constant'); dm=10**(-duck*np.clip(e*2.2,0,1)/20); dx=10**(-7.5*np.clip(e*2.2,0,1)/20)
    M=mx.M[:N]; r=np.sqrt((M[np.abs(M).sum(1)>1e-3]**2).mean()) if np.abs(M).sum()>0 else 1; M=M*10**(mdb/20)/r; X=np.tanh(mx.X[:N]*.9)*xg
    rr=np.sqrt((V[np.abs(V)>.01]**2).mean()); V=V*10**(-19/20)/rr; Y=V[:,None]+M*dm[:,None]+X*dx[:,None]; Y/=max(1,np.abs(Y).max()/.98); sf.write('/tmp/pre.wav',Y,SR,subtype='FLOAT')
    j=json.loads(subprocess.run(['ffmpeg','-i','/tmp/pre.wav','-af','loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr.split('[Parsed_loudnorm')[-1].split(']',1)[1]); g=-14-float(j['input_i'])
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/pre.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.80:attack=2:release=60:level=false','-ar','48000',out],check=True); print('pre',j['input_i'],'gain',round(g,2)); sf.write(out.replace('.wav','_vo.wav'),V,SR)
