"""shared instruments + master for the kitchen Shorts (own synthesis only)"""
from synth import *
import math
A=lambda bus,x,f,g=1,p=0: add(bus,x,f,g,p)
def saw(f,t,n=14): ph=2*np.pi*np.cumsum(np.broadcast_to(f,t.shape))/SR; return sum(np.sin(ph*k)/k for k in range(1,n+1))
def env(t,d,a=.02,r_=.08): return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,d-t)/r_)
def kick(): t=tt(.28); return np.sin(2*np.pi*np.cumsum(46+150*np.exp(-t*34))/SR)*np.exp(-t*13)*np.minimum(1,t*900)
def snare(): t=tt(.2); return .6*filt(noise(.21)[:len(t)],900,8500)*np.exp(-t*20)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*26)
def hat(d=.05): t=tt(d); return filt(noise(d+.01)[:len(t)],7000,15000)*np.exp(-t*(3.6/d))
def taiko(f=62,d=.7): t=tt(d); return np.sin(2*np.pi*np.cumsum(f+f*1.6*np.exp(-t*22))/SR)*np.exp(-t*6.5)*np.minimum(1,t*700)+.35*filt(noise(d+.01)[:len(t)],80,900)*np.exp(-t*22)
def strs(n,d=.16,br=2200,k=9): t=tt(d); f=mid(n); return filt(sum(saw(f*x,t,14) for x in(.996,1,1.005)),120,br)*np.exp(-t*k)*env(t,d,.008,.03)*.22
def pad(ns,d,br=1500,a=.25,r_=.4): t=tt(d); return sum(filt(sum(saw(mid(n)*x*(1+.003*np.sin(2*np.pi*5*t+n)),t,12) for x in(.995,1,1.006)),100,br) for n in ns)*env(t,d,a,r_)*.10
def choir(ns,d,v=1,a=.06,r_=.25):
    """low 'aah' crowd: several detuned voices through vowel bands"""
    t=tt(d); x=np.zeros_like(t)
    for n in ns:
        for q in range(4): f=mid(n)*(1+r.uniform(-.006,.006))*(1+.006*np.sin(2*np.pi*r.uniform(4.6,6)*t+q)); x+=saw(f,t,28)
    x=filt(x,560,860)*1.0+filt(x,1000,1300)*.6+filt(x,2500,3100)*.16; return x/np.abs(x).max()*env(t,d,a,r_)*.5*v
def splat(d=.4,b=1): t=tt(d); return filt(noise(d+.01)[:len(t)],120,2600)*np.exp(-t*13)*b+np.sin(2*np.pi*np.cumsum(70+240*np.exp(-t*26))/SR)*np.exp(-t*11)*.9
def tick(f=2300): t=tt(.05); return np.sin(2*np.pi*f*t)*np.exp(-t*110)+.5*np.sin(2*np.pi*f*1.63*t)*np.exp(-t*140)
def squeak(f0=1500,f1=1900,d=.12): t=tt(d); f=np.linspace(f0,f1,len(t)); return (np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(2*np.pi*np.cumsum(f*2.41)/SR))*np.sin(np.pi*t/d)**.7*(.7+.3*np.sin(2*np.pi*90*t))*.4
def ding(f=1700,d=1.3): t=tt(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,.8,4),(2.0,.25,6),(3.01,.3,8),(5.2,.12,14)))*np.minimum(1,t*3000)*.6
def shing(d=.9): t=tt(d); return sum(np.sin(2*np.pi*f*t*(1+.002*t))*np.exp(-t*k)*a for f,k,a in((3100,4,.3),(4270,5,.25),(5630,6,.2),(7350,8,.15)))*np.minimum(1,t*60)+filt(noise(d+.01)[:len(t)],4500,14000)*np.exp(-t*9)*np.minimum(1,t*60)*.35
def tread(g=1): return (clank(r.uniform(700,980),.09,34)*.5+thud(170,.09)*.7)*g
def riser(d,f0=180,f1=900): t=tt(d); u=t/d; f=f0*(f1/f0)**u; return (filt(noise(d+.01)[:len(t)],300,5000)*.5+saw(f,t,6)*.12)*u**1.8*np.minimum(1,(d-t)*40)
def whistle(f0,f1,d,vib=0): t=tt(d); f=f0*(f1/f0)**(t/d)*(1+vib*np.sin(2*np.pi*7*t)); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,d,.02,.05)*.5+.06*filt(noise(d+.01)[:len(t)],1500,5000)*env(t,d,.02,.05)
def wr(p,x): w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); w.close()
def master(mg=.85,fg=.9,rv=.12,k=8):
    ir=noise(.9)*np.exp(-tt(.9)*k); ir2=noise(.9)*np.exp(-tt(.9)*k); IR=np.zeros((L,2)); IR[:len(ir),0]=ir; IR[:len(ir2),1]=ir2; IR/=np.sqrt((IR**2).sum(0)); rev=lambda x: np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(IR,axis=0),L,axis=0)
    mu,fxb=buf['mu'],buf['fx']; e=np.abs(fxb).max(1); w=int(.03*SR); e=np.convolve(np.r_[e[-w:],e,e[:w]],np.ones(w)/w,'same')[w:-w]; duck=1/(1+.9*np.minimum(1,e/.5)); mix=mu*mg*duck[:,None]+fxb*fg; mix+=rv*rev(mu*.8+fxb*.7)
    mix=np.tanh(mix/np.percentile(np.abs(mix),99.95)*1.5)/np.tanh(1.5)*.8; wr('o/g_raw.wav',mix); wr('o/g2.wav',np.tile(mix,(2,1))); rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    print('half-second rms dB:',[round(rm(mix[int(k*SR/2):int((k+1)*SR/2)]),1) for k in range(24)]); print('mu/fx',round(rm(mu),1),round(rm(fxb),1))
