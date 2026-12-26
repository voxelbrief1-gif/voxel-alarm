import numpy as np
SR=48000
def pluck(f,d,br=.5,seed=0):
    n=int(SR/f); r=np.random.default_rng(seed); b=r.uniform(-1,1,n); b=np.convolve(b,[.25,.5,.25],'same'); N=int(d*SR); o=np.empty(N); 
    k=0
    while k<N: m=min(n,N-k); o[k:k+m]=b[:m]; b=.996*((1-br*.5)*b+br*.5*np.roll(b,1)); k+=n
    return o*np.minimum(1,np.arange(N)/120)
def twang(f,d,g=1,seed=0):
    x=pluck(f,d,.42,seed)+.5*pluck(f*1.004,d,.5,seed+1); t=np.arange(len(x))/SR; return x*(1+.22*np.sin(2*np.pi*5.6*t))*np.exp(-t*1.1)*g
def make(T,bpm=132):
    b=60/bpm; X=np.zeros(int((T+3)*SR)); n=lambda m:440*2**((m-69)/12)
    # galloping bass strums (Am G F E) + lead riff
    ch=[45,45,43,41]; 
    for bar in range(int(T/(b*2))+1):
        r=ch[bar%4]
        for o,g in((0,.9),(.5,.45),(.75,.45),(1,.8),(1.5,.45),(1.75,.45)):
            for q,h in enumerate((0,7,12)): x=twang(n(r+h),.7,g*.33,bar*7+q); i=int((bar*2+o)*b*SR+q*260); X[i:i+len(x)]+=x[:max(0,len(X)-i)]
    lead=[(0,69,.5),(.5,72,.5),(1,76,1.5),(2.5,74,.5),(3,72,.5),(3.5,71,.5),(4,69,1.5),(5.5,67,.5),(6,69,2)]
    for o,m,d in lead+[(o+8,m,d) for o,m,d in lead]:
        x=twang(n(m),max(.9,d*b+.6),1.0,int(m+o*3)); i=int(o*b*SR); 
        if i<len(X): X[i:i+len(x)]+=x[:len(X)-i]
    # hat-like shaker, spring reverb
    r=np.random.default_rng(9); 
    for k in range(int(T/(b/2))): s=np.diff(r.normal(size=2400),prepend=0)*np.exp(-np.arange(2400)/420)*.05*(1 if k%2 else .5); i=int(k*b/2*SR); X[i:i+2400]+=s
    ir=r.normal(size=int(1.4*SR))*np.exp(-np.arange(int(1.4*SR))/(.32*SR)); ir/=np.sqrt((ir**2).sum()); w=np.convolve(X[:int(T*SR)+SR],ir) if 0 else np.fft.irfft(np.fft.rfft(X,2**20)*np.fft.rfft(ir,2**20))[:len(X)]
    y=X+.38*w; return y[:int(T*SR)]/np.abs(y).max()
