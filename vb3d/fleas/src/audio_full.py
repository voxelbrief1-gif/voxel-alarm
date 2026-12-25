import numpy as np, random, wave, sys
SR=48000; N=495; T=N/30; L=int(T*SR); rnd=np.random.default_rng(5); r=random.Random(3)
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

# ================= full Short. global frames, 495 = 16.5 s, 15 frames per beat
_add=add
OFF=255
def add(bus,x,f,g=1,pan=0): _add(bus,x,f+(OFF if f>=57 else 0),g,pan)   # local < 57 is shot 1
B,TAP=235,60; land=[71.25+n*3.75 for n in range(11)]
# sneeze: CH + OO, boom, flying squeaks
add('vo',filt(noise(.10),2500,9000)*np.linspace(.2,1,int(.10*SR))**2,B-2.6,.55); add('vo',voice([(0,1150),(.12,900),(1,380)],.42,'u',.12,0,.004,.25),B+.3,.95)
add('fx',filt(noise(.5),120,5200)*np.exp(-tt(.5)*9),B,.55); t=tt(.6); add('fx',np.sin(2*np.pi*np.cumsum(38+150*np.exp(-t*16))/SR)*np.exp(-t*6.5),B,1.0)
for i in range(11): f0=r.uniform(620,1050); d=r.uniform(.28,.6); add('vo',voice([(0,f0),(.35,f0*1.5),(1,f0*.62)],d,r.choice('ae'),.05,.05,.02,.12),B+1.5+i*1.1+r.uniform(0,1),r.uniform(.14,.26),r.uniform(-.9,.9))
for i in range(6): add('fx',filt(noise(.35),500,3500)*np.sin(np.pi*tt(.35)/.35)**2,B+3+i*2.4,.10,r.uniform(-1,1))
t=tt(.5); add('fx',np.sin(2*np.pi*(190+40*np.sin(2*np.pi*11*t))*t)*np.exp(-t*7)*.5,B+1,.35)      # tray wobble
# alone: two looks
for f,n in ((22,76),(33,71)): add('fx',pizz(n,.25),f,.35,-.2 if f<30 else .3); 
add('vo',voice([(0,620),(1,520)],.16,'u',.04),25,.20); add('vo',voice([(0,560),(.6,700),(1,640)],.22,'u',.04),37,.22)
# needle: raise + ting
add('fx',filt(noise(.28),1500,9000)*(tt(.28)/.28)**2,TAP-9,.16); add('fx',bell(91,1.8)+.5*bell(98,1.8),TAP,.42); add('fx',thud(300,.10),TAP,.5)
# they rain back: one note each
notes=[60,64,67,69,72,71,67,72,76,79,84]
for n,f in enumerate(land):
    pn=-.7+1.4*n/10; add('mu',pizz(notes[n],.5),f,.62,pn*.6); add('mu',bell(notes[n]+12,.6),f,.10,pn*.6); add('fx',thud(140+r.uniform(-20,40),.13),f,.42,pn); add('fx',pop(r.uniform(380,640),.07),f+.6,.22,pn); add('vo',voice([(0,r.uniform(560,760)),(.4,r.uniform(950,1250)),(1,r.uniform(700,900))],.12,'a',.05),f+.8,.24,pn)
    add('fx',filt(noise(.30),600,2600)*(tt(.30)/.30)**2,f-9,.09,pn)
for f,n in ((75,48),(90,53),(105,55)): add('mu',pizz(n,.5),f,.55)
# choir, frames 112-150 (beats at 15)
mel=[(112.5,72,.22),(120,76,.24),(127.5,74,.22),(135,79,.42)]
for f,n,d in mel:
    for det,pn,g in ((1,-.5,.30),(1.008,.5,.30),(.5,0,.20),(1.26,.15,.16)): add('vo',voice([(0,mid(n)*det*.97),(.2,mid(n)*det),(1,mid(n)*det)],d,'a',.03,.015),f,g,pn)
    add('mu',bell(n+12,1.0),f,.16,.3)
for f,n in ((112.5,48),(120,53),(127.5,55),(135,48),(142.5,43)): add('mu',pizz(n,.6),f,.75)
for f in np.arange(112.5,150,7.5): add('mu',filt(noise(.05),6000,14000)*np.exp(-tt(.05)*90),f,.10,.4)
add('mu',pizz(48,.5),150,.5); add('mu',pizz(60,.5),150,.35)                                   # everything stops
# ah.. ah.. AH
def inhale(f0,f1,p0,p1,g): d=(f1-f0)/30; add('vo',voice([(0,p0),(.75,p1),(1,p1*1.05)],d,'a',.16,.03,.10,.05),f0,g); add('vo',filt(noise(d),900,5000)*np.sin(np.pi*np.minimum(1,tt(d)/d))**1.5,f0,g*.35)
inhale(156,168,470,610,.30); inhale(174,187,540,760,.38); inhale(196,232.5,600,1220,.50)
for f in (189,190.5): add('vo',voice([(0,760),(1,640)],.07,'u',.05),f,.14,.5)
n0=196
for i in range(48): f=n0+38*(i/48)**.82; add('mu',filt(noise(.05),180,3800)*np.exp(-tt(.05)*70),f,.05+.20*(i/48)**1.6)       # small drum roll
t=tt(38/30); add('mu',sum(np.sin(2*np.pi*np.cumsum(mid(m)*(1+.06*(t/t[-1])**2)*(1+.004*np.sin(2*np.pi*13*t)))/SR) for m in (60,61,66,67))*(t/t[-1])**2*(1+.5*np.sin(2*np.pi*13*t)),196,.09)

add=_add
def whoosh(d,lo=500,hi=4000,up=True): t=tt(d); e=(t/d)**2 if up else (1-t/d)**1.6*np.minimum(1,t*60); return filt(noise(d+.01)[:len(t)],lo,hi)*e
def slide(f0,f1,d,g=1): t=tt(d); return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(t/d))/SR)*np.minimum(1,t*80)*np.minimum(1,(d-t)*25)*g
def boing(f0=160,d=.5): t=tt(d); f=f0*(1+.9*np.exp(-t*5)*np.sin(2*np.pi*9*t))*(1+.6*t); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.exp(-t*6)*np.minimum(1,t*300)*.6
def clank(f=420,d=.5,k=10): t=tt(d); return sum(a*np.sin(2*np.pi*f*m*t+m)*np.exp(-t*k*(1+.25*i)) for i,(m,a) in enumerate(((1,.7),(1.47,.6),(2.09,.5),(2.56,.4),(3.9,.3),(5.3,.2))))*np.minimum(1,t*2000)*.5
def crunch(d=.16): t=tt(d); g=(rnd.random(len(t))>.985)*rnd.standard_normal(len(t))*6; return filt(g+noise(d+.01)[:len(t)]*.35,900,6500)*np.exp(-t*20)
def snap(): t=tt(.09); return filt(noise(.10)[:len(t)],1400,5200)*np.exp(-t*55)
def coin(n=88): return np.concatenate([bell(n,.07),bell(n+5,.5)])*.5
def yip(f0,g=1,v='a'): return voice([(0,f0),(.35,f0*1.55),(1,f0*1.05)],r.uniform(.10,.17),v,.05)*g
# --- sneaky groove, plucked bass + marimba, starts when she jumps, stops for every joke
bass=[36,None,43,42,41,None,39,38]; top=[None,72,None,75,None,79,78,None]; top2=[72,None,75,None,74,71,None,67]
def groove(f0,f1,bar=0,g=1):
    e=int(round(f0/7.5))
    while e*7.5<f1:
        i=e%8; f=e*7.5; b_=bass[i]; 
        if b_: add('mu',pizz(b_+12,.42,1),f,.62*g,-.1)
        T_=(top if (e//8)%2==0 else top2)[i]
        if T_: add('mu',pizz(T_,.30)+.35*bell(T_+12,.30),f,.24*g,.35)
        if i%4==2: add('mu',snap(),f,.30*g,-.3)
        elif i%2: add('mu',filt(noise(.05),6000,14000)*np.exp(-tt(.05)*90),f,.10*g,.45)
        e+=1
# S1: jump
groove(45,57,g=.7); add('fx',slide(300,240,.12),49,.12); add('fx',whoosh(.34,500,5000,False),59,.50,-.3); add('fx',slide(380,1150,.28),59,.16,-.3); add('fx',thud(210,.10),59,.35)
# S2: kiwis (g0=75)
g0=75; groove(75,105)
add('fx',whoosh(.10,600,5000),g0,.25)
for l,n in ((3,67),(16,71),(30,60)): add('fx',thud(170,.13),g0+l,.55,.5-.02*l); (l<30) and add('mu',pizz(n,.45),g0+l,.55,.4-.02*l)
for l in (8,21): add('fx',slide(330,620,.16),g0+l,.12,.3)
add('fx',boing(120,.45)*np.linspace(1,.2,int(.45*SR)),g0+30,.42); add('vo',voice([(0,900),(.3,520),(1,430)],.26,'u',.10),g0+30.5,.50)      # squeezed flea
for q,fq in ((37,700),(41,720)): add('vo',voice([(0,fq),(1,fq*.92)],.07,'u',.08),g0+q,.18)
add('fx',boing(230,.60),g0+47,.62); add('fx',slide(320,1500,.40),g0+47,.20); add('vo',voice([(0,560),(.25,1250),(1,820)],.45,'a',.06,.05),g0+47,.62)
add('vo',yip(820),g0+51,.40,.6); add('vo',yip(930,1,'e'),g0+55,.36,-.6)
groove(127.5,150)
for q in (58,63.5,69): add('vo',yip(r.uniform(700,950)),g0+q,.22,r.uniform(-.4,.4)); add('fx',pop(420,.07),g0+q,.16)
# S3: pot (g0=150)
g0=150; groove(150,190,g=.8); add('fx',thud(170,.13),g0+3,.5,-.4)
RT=[(5,.5),(12,.6),(20,.8),(24,.8),(28,1.0),(31,1.0),(34,1.2),(37,1.3),(40,1.5),(42.5,1.7)]
for q,a_ in RT: add('fx',clank(r.uniform(540,640),.16,26),g0+q+3.5,.17*a_,.35); add('fx',clank(r.uniform(700,800),.10,34),g0+q+5,.10*a_,.35)
t=tt(1.45); bub=np.zeros(len(t)); 
for i in range(38):
    x_=pop(r.uniform(180,420),.06,1.5); j_=int(r.random()**.6*(len(t)-len(x_))); bub[j_:j_+len(x_)]+=x_*r.uniform(.2,.6)
add('fx',bub,g0+2,.22,.3); add('fx',filt(noise(1.46)[:len(t)],1500,9000)*(t/t[-1])**3,g0+2,.16,.3)
t=tt(.7); add('fx',np.sin(2*np.pi*np.cumsum(45+150*np.exp(-t*14))/SR)*np.exp(-t*7),g0+45,1.0); add('fx',filt(noise(.7),200,7000)*np.exp(-t*6),g0+45,.55); add('fx',clank(330,.6,7),g0+45,.35)
add('fx',slide(500,1500,.32),g0+46,.12); add('fx',slide(1500,420,.34),g0+56,.13,-.2)
for i,q in enumerate((0,1.6,3,4.5,6,8)): add('fx',pop(r.uniform(420,800),.08),g0+45+q,.42,r.uniform(-.6,.6)); add('vo',yip(r.uniform(720,1100),1,r.choice('ae')),g0+46.5+q,.34,r.uniform(-.7,.7))
add('fx',clank(392,1.1,3.6)+.7*clank(196,1.1,4.5),g0+66,.62,-.35); add('fx',thud(120,.2),g0+66,.6,-.3)                      # dong
for q in (72,75.5,78.6,81.2): add('fx',clank(610,.12,30),g0+q,.10,-.35)
add('fx',clank(784,.6,7),g0+80,.30,-.3); add('vo',yip(860),g0+81,.42,-.3)
for q in (63,65,68,70,74): add('fx',thud(260,.06),g0+q,.20,r.uniform(-.7,.7)); add('vo',yip(r.uniform(800,1050)),g0+q+.5,.15,r.uniform(-.7,.7))
# S4: croissant (g0=240)
g0=240; groove(240,262,g=1.0)
for i in range(16): add('fx',thud(520+90*(i%2),.035),g0+i*1.75+.5,.24,-.7+i*.04); 
for q in (4,12,20): add('vo',yip(r.uniform(760,900),1,'e'),g0+q,.20,-.5)
add('fx',whoosh(.16,800,6000),g0+17,.25,.5); add('fx',thud(150,.15),g0+22,.62,.5); add('fx',bell(98,.7),g0+23,.16,.5)
t=tt(.26); add('fx',np.sin(2*np.pi*(900+120*np.sin(2*np.pi*31*t))*t)*(1-t/.26)*.4+filt(noise(.27)[:len(t)],2500,8000)*(1-t/.26)*.3,g0+29,.16,-.2)      # brakes
add('vo',voice([(0,700),(.2,1150),(1,900)],.26,'a',.06,.05),g0+30,.38,-.1); add('fx',whoosh(.2,500,3500),g0+29,.22)
add('fx',crunch(),g0+35,.95,.1); add('fx',thud(190,.12),g0+35,.6,.1); add('fx',bell(86,.6),g0+35.5,.13,.3)
add('fx',slide(420,840,.22),g0+38,.14,.2); add('fx',bell(93,.6),g0+45,.10,.4); groove(285,312,g=1.0)
for q in (46,51,61,66): add('vo',yip(r.uniform(640,860),1,'u'),g0+q,.24,r.uniform(-.5,.1)); add('fx',pop(360,.08),g0+q,.18,-.3)
add('fx',whoosh(.10,600,5000),312,.25)
# counter ticks: one soft coin per flea
CNT=[(10,1)]+[(75+47,4)]+[(150+47,10)]+[(240+37,12)]
for f,n in CNT[1:]: add('fx',coin(84+{4:0,10:3,12:7}[n]),f+2,.15,-.1)
# room: circular reverb, so the end rings into the start
ir=noise(.5)*np.exp(-tt(.5)*11); ir2=noise(.5)*np.exp(-tt(.5)*11); IR=np.zeros((L,2)); IR[:len(ir),0]=ir; IR[:len(ir2),1]=ir2; IR/=np.sqrt((IR**2).sum(0))
rev=lambda x: np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(IR,axis=0),L,axis=0)
mix=buf['mu']*.9+buf['fx']+buf['vo']*.85; mix+=.10*rev(buf['mu']+buf['vo']*.8+buf['fx']*.7)
hum=filt(np.tile(noise(T/4+.01),4)[:L],60,300); mix+=.004*hum[:,None]/np.abs(hum).max()*3
mix=np.tanh(mix/np.abs(mix).max()*2.0)/np.tanh(2.0)*.8
def wr(p,x): w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); w.close()
wr('o/full_raw.wav',mix); wr('o/full2.wav',np.tile(mix,(2,1)))
