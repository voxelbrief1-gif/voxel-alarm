from synth import *
# 360 frames = 12 s, 120 bpm, 15 frames a beat. everything wraps round, so the end rings into the start
def saw(f,t,n=14): ph=2*np.pi*np.cumsum(np.broadcast_to(f,t.shape))/SR; return sum(np.sin(ph*k)/k for k in range(1,n+1))
def kick(): t=tt(.28); return np.sin(2*np.pi*np.cumsum(46+150*np.exp(-t*34))/SR)*np.exp(-t*13)*np.minimum(1,t*900)
def snare(): t=tt(.2); return .6*filt(noise(.21)[:len(t)],900,8500)*np.exp(-t*20)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*26)
def hat(d=.05): t=tt(d); return filt(noise(d+.01)[:len(t)],7000,15000)*np.exp(-t*(3.6/d))
def sbass(n,d=.17): t=tt(d); f=mid(n); x=saw(f,t,9); return filt(x,40,900)*np.exp(-t*7)*np.minimum(1,t*400)*np.minimum(1,(d-t)*80)*.55
def stab(ns,d=.22,br=2600): t=tt(d); return sum(filt(saw(mid(n)*(1+dt),t,12),250,br) for n in ns for dt in(-.003,.003))*np.exp(-t*9)*np.minimum(1,t*500)*np.minimum(1,(d-t)*60)*.16
def lead(n,d,br=3200): t=tt(d); f=mid(n)*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*6)); return filt(saw(f,t,10),300,br)*np.exp(-t*2.2)*np.minimum(1,t*120)*np.minimum(1,(d-t)*40)*.42
def siren(d,lo=640,hi=1320,rate=1.9,ph=0): t=tt(d); f=lo+(hi-lo)*(.5-.5*np.cos(2*np.pi*rate*t+ph)); x=np.sin(2*np.pi*np.cumsum(f)/SR); return np.tanh(2.2*x)*np.minimum(1,t*30)*np.minimum(1,(d-t)*14)*.5
def squeal(d,f0=1250,f1=900): t=tt(d); f=np.linspace(f0,f1,len(t))*(1+.02*np.sin(2*np.pi*37*t)); x=np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*1.52)/SR); return (x*.5+filt(noise(d+.01)[:len(t)],1800,5200)*.7)*np.minimum(1,t*60)*np.minimum(1,(d-t)*12)
def engine(d,f0,f1,g=1): t=tt(d); f=np.linspace(f0,f1,len(t))*(1+.015*np.sin(2*np.pi*23*t)); return filt(np.tanh(1.6*saw(f,t,16)),60,2400)*np.minimum(1,t*30)*np.minimum(1,(d-t)*20)*.4*g
def splat(d=.4,b=1): t=tt(d); return filt(noise(d+.01)[:len(t)],120,2600)*np.exp(-t*13)*b+np.sin(2*np.pi*np.cumsum(70+240*np.exp(-t*26))/SR)*np.exp(-t*11)*.9+sum(np.roll(np.pad(pop(r.uniform(160,420),.05,2.2),(0,len(t)-int(.05*SR))),int(r.uniform(.03,.25)*SR))*.35 for _ in range(7))
def spray(d=.22): t=tt(d); return filt(noise(d+.01)[:len(t)],2600,11000)*np.sin(np.pi*np.minimum(1,t/d))**.6
def sniff(d=.12): t=tt(d); return filt(noise(d+.01)[:len(t)],900,4200)*(t/d)**1.4*np.minimum(1,(d-t)*120)*(1+.3*np.sin(2*np.pi*60*t))
def tick(f=2300): t=tt(.05); return np.sin(2*np.pi*f*t)*np.exp(-t*110)+.5*np.sin(2*np.pi*f*1.63*t)*np.exp(-t*140)
A=lambda bus,x,f,g=1,p=0: add(bus,x,f,g,p)
# ---------- chase music: driving synth bass in E minor, frames 0-105 and again from 344 (pick-up into the loop)
BL=[28,28,40,28,31,31,43,33]*2; CH=[(52,59,64,67),(55,62,67,71),(50,57,62,66),(48,55,60,64)]
def chase(f0,f1,g=1,full=True):
    e=int(math_ceil(f0/3.75))
    while e*3.75<f1:
        f=e*3.75; s16=e%16; bar=(e//16)%4; root=[0,3,-2,-4][bar]
        if e%2==0: A('mu',sbass(28+12+root+(12 if s16 in(4,12) else 0)),f,.50*g)
        elif s16 in(3,7,11,15): A('mu',sbass(28+12+root,.10),f,.28*g)
        if e%4==0: A('mu',kick(),f,.72*g)
        if s16 in(4,12): A('mu',snare(),f,.62*g)
        A('mu',hat(.045 if e%2 else .03),f,(.16 if e%2 else .09)*g,.35)
        if full and s16 in(0,6,10): A('mu',stab([n+12 for n in CH[bar]]),f,.34*g,-.3)
        e+=1
import math; math_ceil=math.ceil
chase(0,60); chase(60,71); 
for f,n,d in ((0,76,.22),(7.5,79,.22),(15,83,.42),(30,81,.2),(37.5,79,.2),(45,78,.2),(52.5,74,.24)): A('mu',lead(n,d),f,.34,.25)
# ---------- shot 1 + 2 : chase
A('fx',squeal(.34,1400,1050),0,.26,.2); A('fx',squeal(.30,1100,1300),17,.20,-.4); A('fx',squeal(.34,1350,980),33,.24,.3); A('fx',squeal(.24,1000,1240),48,.18,-.3)
A('fx',engine(2.0,118,176),0,.30); A('fx',engine(.28,190,260),60,.34); 
A('fx',siren(2.25,640,1300,1.9,1.2),0,.17,-.45); A('fx',siren(2.25,560,1180,2.35,3.0),0,.12,.5)
A('fx',whoosh(.22,500,6000),25,.35,-.4); A('fx',whoosh(.18,500,6000),57,.30,.3)
for b in (12,33,51):
    for i in range(9): A('fx',tick(r.uniform(1500,3400)),b+r.uniform(0,7),r.uniform(.16,.34),r.uniform(-.8,.8)); 
    A('fx',thud(240,.08),b,.35)
A('fx',thud(150,.14),61,.55,-.5); A('fx',boing(150,.45),68,.40,-.2); A('fx',slide(320,980,.50),68,.13); A('fx',whoosh(.75,300,3200),68,.42,.1)       # ramp, take-off, air
A('fx',np.concatenate([siren(.50,900,1500,2.2,2.0)]),75,.22,-.3); A('fx',slide(1300,300,.42),78,.15,-.1)
A('fx',splat(.55),91,1.0); A('fx',splat(.35,.7),94,.55,.2)                                                                                                             # cream
t=tt(.46); dy=np.sin(2*np.pi*np.cumsum(900*np.exp(-t*2.4)*(1+.18*np.sin(2*np.pi*9*t)))/SR)*(.5+.5*np.sin(2*np.pi*14*t))*np.minimum(1,(.46-t)*9); A('fx',filt(np.tanh(2*dy),200,1500),93,.26,0)     # drowned siren
A('mu',stab([40,47,52],.5,1600),91,.5)
# ---------- shot 3: the donut box
A('fx',engine(.60,230,120),105,.32); A('fx',squeal(.22,1500,1150),117,.26); A('mu',lead(88,.25,2600),105,.0)
for f,n in ((105,40),(108.75,40),(112.5,43),(116.25,45)): A('mu',sbass(n),f,.55); A('mu',hat(),f,.2,.3)
A('mu',kick(),105,.8); A('mu',kick(),112.5,.7)
A('fx',clank(210,.35,13),122.5,.75); A('fx',thud(95,.25),122.5,1.0)                                                                                                    # shutter down, music gone
A('fx',siren(.62,620,1250,1.9,0),118,.15,-.6)
for f,p in ((125,-.5),(129,.5),(134,0)): A('fx',squeal(.26,1250,820),f-6,.30,p); A('fx',thud(120,.13),f+1,.45,p)
A('fx',siren(1.5,600,900,3.2,0)*np.linspace(1,.35,int(1.5*SR)),134,.07,.5)
SH=(147,154.5,162,169.5,177)
for i,b in enumerate(SH):
    A('fx',thud(78+6*i,.22),b,.95); A('fx',clank(330+30*i,.18,22),b,.30,.2); A('fx',spray(.24),b+1,.42,-.35 if i%2 else .35); A('fx',splat(.24,.6),b+1.5,.38,.35 if i%2 else -.35)
    for q in range(5): A('fx',tick(r.uniform(2600,4600)),b+r.uniform(2,7),.12,r.uniform(-.8,.8))
    A('mu',filt(sbass(40+[0,3,5,3,0][i],.22),40,420),b,.60); A('mu',filt(kick(),30,300),b,.5)     # the tune goes on, muffled, inside the box
for f in (158,166,173): A('fx',boing(260,.22),f,.10,-.5)
A('fx',bell(93,1.6)+.6*bell(100,1.6),183,.62)                                                                                                                          # DING
A('fx',clank(260,.25,16),187,.30); A('fx',slide(260,620,.26),187,.10); A('fx',whoosh(.3,400,2600),187,.22)
# ---------- reveal: smooth lounge groove
def snap_(f,g=.42): A('mu',snap(),f,g,.2); A('mu',filt(noise(.12),1200,5000)*np.exp(-tt(.12)*45),f,.10,-.2)
LB=[(195,52),(202.5,59),(210,55),(217.5,52),(225,50),(232.5,57),(240,54),(247.5,50),(255,52),(262.5,47)]
for f,n in LB: A('mu',pizz(n-12,.5,1.1),f,.62,-.1)
for f in (202.5,217.5,232.5,247.5,262.5): snap_(f)
for f,ns in ((195,(64,67,71,74)),(210,(64,67,71,74)),(225,(62,66,69,73)),(240,(62,66,69,73)),(255,(64,67,71,74))): 
    for k,n in enumerate(ns): A('mu',pizz(n,.7)+.25*bell(n+12,.7),f+k*.7,.15,.5-.3*k)
for f,n,d in ((203,83,.42),(217.5,86,.2),(225,85,.42),(240,81,.22),(247.5,78,.2),(255,79,.55)): 
    t=tt(d); A('mu',np.sin(2*np.pi*np.cumsum(mid(n)*(1+.012*np.sin(2*np.pi*5.6*t)*np.minimum(1,t*5)))/SR)*np.minimum(1,t*25)*np.minimum(1,(d-t)*16)+.10*filt(noise(d+.01)[:len(t)],2000,6000)*np.minimum(1,t*25)*np.minimum(1,(d-t)*16),f,.17,.15)      # somebody whistles
A('fx',engine(1.1,62,70,.8),195,.22); A('fx',squeal(.10,900,820),229,.12)
for i in range(6): A('fx',pop(760-70*i,.10,.62),219+6*i,.34,.5-.2*i)          # stars go out
# ---------- suspicion
t=tt(1.75); A('mu',filt(saw(mid(40),t,8)+saw(mid(40)*1.006,t,8),60,520)*np.minimum(1,t*1.2)*np.minimum(1,(1.75-t)*10)*(1+.5*np.sin(2*np.pi*4*t)),272,.12)
for f,p in ((285,0),(289,0),(295,-.6),(298,.6),(299.5,-.6),(302.5,.6),(303,0)): A('fx',sniff(.13),f-2.5,.62,p)
for f in (309,316): A('fx',pop(300,.06,1.3),f,.10)
A('fx',bell(103,.8),318.5,.30,.35)                                                                                                             # one sprinkle falls
for i,f in enumerate((323,326,329)): 
    A('fx',siren(1.0-.1*i,700+60*i,1400+80*i,2.6,-.5),f,.24,(0,-.6,.6)[i]); A('fx',thud(130,.14),f+8,.55,(0,-.6,.6)[i]); A('fx',boing(210+30*i,.22),f,.16,(0,-.6,.6)[i])
for i in range(6): A('fx',coin(84+[0,2,4,7,9,12][i])[:int(.3*SR)],326+2.2*i,.26,-.5+.2*i)                                                                              # donuts light up
A('mu',stab([64,67,70,73],.4,3000),323,.42); 
t=tt(.16); A('fx',np.sin(2*np.pi*np.cumsum(np.interp(t/.16,[0,.4,1],[210,120,330]))/SR)*np.sin(np.pi*t/.16),336,.40)                                                    # gulp
A('fx',engine(.35,90,260),337,.42); A('fx',squeal(.42,1100,1550),338,.32); A('fx',engine(.5,260,330),345,.40)
for i in range(8): A('mu',snare(),329+15*(i/8)+.0,.14+.05*i)
chase(344,360,1.0,True); A('mu',kick(),344,.8)
A('fx',slide(180,760,.30),346,.24); A('fx',splat(.22,.5),347,.45); A('fx',whoosh(.42,300,5000),346,.60)                                                                 # icing peels off and flies at us
A('fx',splat(.42),357.5,.95)
# ---------- room + master
ir=noise(.45)*np.exp(-tt(.45)*12); ir2=noise(.45)*np.exp(-tt(.45)*12); IR=np.zeros((L,2)); IR[:len(ir),0]=ir; IR[:len(ir2),1]=ir2; IR/=np.sqrt((IR**2).sum(0))
rev=lambda x: np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(IR,axis=0),L,axis=0)
mu,fxb=buf['mu'],buf['fx']; env=np.abs(fxb).max(1); w=int(.03*SR); env=np.convolve(np.r_[env[-w:],env,env[:w]],np.ones(w)/w,'same')[w:-w]; duck=1/(1+.9*np.minimum(1,env/.5)); mix=mu*.85*duck[:,None]+fxb*.9; mix+=.09*rev(mu*.7+fxb*.8)
mix=np.tanh(mix/np.percentile(np.abs(mix),99.95)*1.5)/np.tanh(1.5)*.8
def wr(p,x): w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); w.close()
wr('o/g_raw.wav',mix); wr('o/g2.wav',np.tile(mix,(2,1)))
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('sec rms dB:',[round(rm(mix[int(k*SR/2):int((k+1)*SR/2)]),1) for k in range(24)]); print('mu/fx rms',round(rm(mu),1),round(rm(fxb),1))
