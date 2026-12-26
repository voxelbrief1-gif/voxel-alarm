# our own music: one tempo and key, two worlds. 'w' = western guitar over hip-hop drums (Red Dead), 'v' = neon synthwave (Vice City), 'x' = silence + heartbeat/drone
import numpy as np
from western import twang,pluck
SR=48000; n=lambda m:440*2**((m-69)/12); R=np.random.default_rng(11); tm=lambda d:np.arange(int(d*SR))/SR
def lp(x,fc,o=2):
    X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(q/fc)**(2*o)),len(x))
def hp(x,fc): X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(1-1/(1+(q/fc)**4)),len(x))
def kick(g=1): t=tm(.42); return (np.sin(2*np.pi*np.cumsum(46+130*np.exp(-t*38))/SR)*np.exp(-t*8.5)+hp(R.normal(size=len(t)),2500)*np.exp(-t*320)*.25)*g
def _sn(big):
    t=tm(.42 if big else .28); e=np.where(t<.17,np.exp(-t*4),np.exp(-t*4)*np.exp(-np.maximum(0,t-.17)*60)) if big else np.exp(-t*21); return hp(R.normal(size=len(t)),900)*e*(.36 if big else .5)+np.sin(2*np.pi*(195*t+3*(1-np.exp(-t*40))))*np.exp(-t*24)*.6
def hat(o=0): t=tm(.22 if o else .06); return hp(R.normal(size=len(t)),7000)*np.exp(-t*(16 if o else 75))*.30
def saw(f,d,det=(0,.12,-.12)):
    t=tm(d); x=0
    for c in det: p=(f*2**(c/12)*t+R.random())%1; x=x+2*p-1
    return x/len(det)
def add(X,t,x,g=1,pan=0):
    i=int(round(t*SR)); 
    if i>=len(X): return
    k=min(len(x),len(X)-i); X[i:i+k,0]+=x[:k]*g*(1-max(0,pan)); X[i:i+k,1]+=x[:k]*g*(1+min(0,pan))
def make(T,secs,bars):
    "secs=[(t0,t1,style)]; bars = number of 4/4 bars in T, so the music loops exactly"
    B=T/(bars*4); N=int(round(T*SR)); L={k:np.zeros((N+3*SR,2)) for k in 'wvd'}
    st=lambda t:next((s for a,b,s in secs if a<=t<b),'x'); CH=[45,41,43,40]  # Am F G E
    lead=[(0,69,.75),(.75,72,.75),(1.5,76,1.5),(3,74,.5),(3.5,72,.5),(4,69,1),(5,72,.5),(5.5,77,1.5),(7,76,1)]; lead+=[(8,74,.75),(8.75,71,.75),(9.5,74,1.5),(11,79,1),(12,76,1.5),(13.5,74,.5),(14,71,.5),(14.5,68,1.5)]
    for b in range(bars):
        r=CH[b%4]
        for q in range(16):
            t=(b*4+q/4)*B; s=st(t)
            if s=='x': continue
            if s=='w':
                if q in(0,7,10): add(L['d'],t,kick(.95))
                if q in(4,12): add(L['d'],t,_sn(0),.9)
                if q%2==0: add(L['d'],t,hat(q==14),.7,.25)
                if q in(0,3,6,8,11,14):
                    for z,h in enumerate((0,7,12)): add(L['w'],t+z*.006,twang(n(r+h),.5,1,b*17+q+z),.36*(1 if q in(0,8) else .6),-.3)
                if q in(0,8): t0=tm(B*1.8); add(L['w'],t,np.sin(2*np.pi*n(r-12)*t0)*np.exp(-t0*2.4),.55)
            if s=='v':
                if q%4==0: add(L['d'],t,kick(1.0))
                if q in(4,12): add(L['d'],t,_sn(1),1.1)
                if q%4==2: add(L['d'],t,hat(1),.8,-.2)
                x=saw(n(r-12+(12 if q%4==2 else 0)),B/4*.95); e=np.exp(-tm(B/4*.95)[:len(x)]*9); add(L['v'],t,lp(x*e,900),.95)
                ar=[0,3 if r in(45,) else 4,7,12,7,12,15 if r==45 else 16,12][q%8]; x=saw(n(r+24+ar),B/4*1.6,(0,.09)); e=np.exp(-tm(B/4*1.6)[:len(x)]*7); add(L['v'],t,lp(x*e,3600),.30,(.5 if q%2 else -.5))
                if q==0:
                    for h in((0,3,7) if r==45 else (0,4,7)): x=saw(n(r+12+h),B*4,(0,.1,-.1,.05)); e=np.minimum(1,tm(B*4)/.05)*np.minimum(1,(B*4-tm(B*4))/.1); add(L['v'],t,lp(x*e[:len(x)],1500),.16)
    for o,m,d in [(o+16*k,m,d) for k in range(bars//4+1) for o,m,d in lead]:
        if st(o*B)=='w': add(L['w'],o*B,twang(n(m),max(.8,d*B+.5),1,int(m+o*3)),.75,.15)
    ir=R.normal(size=(int(.9*SR),2))*np.exp(-np.arange(int(.9*SR))/(.20*SR))[:,None]; ir/=np.sqrt((ir**2).sum(0)); M=2**int(np.ceil(np.log2(N+5*SR)))
    rv=lambda x:np.stack([np.fft.irfft(np.fft.rfft(x[:,c],M)*np.fft.rfft(ir[:,c],M),M)[:len(x)] for c in(0,1)],1)
    nr=lambda x:x/(np.sqrt((x[np.abs(x).sum(1)>1e-3]**2).mean())+1e-9) if np.abs(x).max()>0 else x
    W,V,D=L['w'],L['v'],L['d']; Y=(nr(W+.30*rv(W))*.105+nr(V+.18*rv(V))*.10+nr(D)*.066)
    # hard stops: nothing rings over into a silent part, tails wrap round for the loop
    Z=Y[:N].copy(); Z[:SR]+=Y[N:N+SR]*np.linspace(1,0,SR)[:,None]
    g=np.ones(N); 
    for a,b,s in secs:
        if s=='x': i,j=int(a*SR),int(b*SR); f=int(.05*SR); g[i:min(N,i+f)]*=np.linspace(1,0,min(N,i+f)-i); g[min(N,i+f):j]=0
    return np.tanh(Z*g[:,None]*1.6)/1.6
if __name__=='__main__':
    import soundfile as sf; T=25; x=make(T,[(0,4.6,'w'),(4.6,6,'x'),(6,10,'w'),(10,14,'v'),(14,19,'w'),(19,25,'v')],12); print(np.abs(x).max(),np.sqrt((x**2).mean())); sf.write('m.wav',x,SR)
