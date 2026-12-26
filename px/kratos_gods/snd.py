# Sound: voice cleanup, our own synthesized effects, music bed, mixdown to -14 LUFS
import numpy as np, soundfile as sf, librosa, json, subprocess, math
SR=48000; rng=np.random.default_rng(5)
tm=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi):
    X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); w=1/(1+(lo/np.maximum(q,1e-3))**6)*1/(1+(q/hi)**6); return np.fft.irfft(X*w,len(x))
nz=lambda t:rng.normal(size=len(t))
def sweep(x,f0,f1,bw=.5):
    "moving band noise (STFT gain)"
    S=librosa.stft(x.astype('f4'),n_fft=1024,hop_length=256); f=librosa.fft_frequencies(sr=SR,n_fft=1024)[:,None]; u=np.linspace(0,1,S.shape[1])[None]; c=f0*(f1/f0)**u; return librosa.istft(S*np.exp(-(np.log((f+1)/c)/bw)**2),hop_length=256,length=len(x))
def fx(k):
    if k=='whoosh': t=tm(.42); return sweep(nz(t),400,3800)*np.sin(np.pi*t/.42)**2*.55
    if k=='whooshlow': t=tm(.6); return sweep(nz(t),1800,220)*np.sin(np.pi*t/.6)**2*.7
    if k=='slide': t=tm(.62); return (sweep(nz(t),900,2600,.35)*(.6+.4*np.sin(2*np.pi*31*t))*np.minimum(1,t/.03)*np.exp(-t*3.2))*.55
    if k=='click': t=tm(.16); return (bp(nz(t),1400,7500)*np.exp(-t*170)*1.1+np.sin(2*np.pi*310*t)*np.exp(-t*85)*.5+np.where(t>.035,bp(nz(t),900,5200)*np.exp(-np.maximum(0,t-.035)*150)*.8,0))*.55
    if k=='clack': t=tm(.3); return (bp(nz(t),300,3800)*np.exp(-t*60)*.9+np.sin(2*np.pi*150*t)*np.exp(-t*30)*.6)*.65
    if k=='tink':  t=tm(.7); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in((3180,.20,9),(5230,.15,12),(7410,.09,16),(1890,.10,14)))+bp(nz(t),2500,9000)*np.exp(-t*120)*.22
    if k=='bonk':  t=tm(.35); return np.sin(2*np.pi*np.cumsum(330*np.exp(-t*7)+120)/SR)*np.exp(-t*13)*.62+bp(nz(t),300,2200)*np.exp(-t*70)*.25
    if k=='glow':  t=tm(1.5); return sum(a*np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*5*t))*np.minimum(1,t/.05)*np.exp(-t*q) for f,a,q in((659,.10,2.6),(988,.08,2.9),(1318,.06,3.4),(1976,.035,4)))
    if k=='pop':   t=tm(.11); return np.sin(2*np.pi*np.cumsum(380+1000*t/.11)/SR)*np.exp(-t*32)*.35
    if k=='thud':  t=tm(.45); return (np.sin(2*np.pi*(62*t+6*(1-np.exp(-t*20))))*np.exp(-t*11)*.8+bp(nz(t),80,900)*np.exp(-t*34)*.45)*.8
    if k=='boom':  t=tm(1.4); return np.sin(2*np.pi*(44*t+8*(1-np.exp(-t*12))))*np.exp(-t*3.4)*.75
    if k=='slurp': t=tm(.36); return (sweep(nz(t),350,5200,.45)*np.minimum(1,t/.05)*np.where(t<.24,1,np.exp(-(t-.24)*45))*1.0+np.sin(2*np.pi*np.cumsum(180+900*(t/.36)**2)/SR)*np.sin(np.pi*np.minimum(1,t/.3))*.22)*.85
    if k=='plink': t=tm(1.2); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q)*(t>=o) for f,a,q,o in((1568,.14,5,0),(2093,.14,5,.07),(3136,.10,6,.14)))
    raise KeyError(k)
def loopbed(k,d):
    t=tm(d); fi=np.minimum(1,t/.18)*np.minimum(1,(d-t)/.14)
    if k=='fan': x=bp(nz(t),120,1500)*.30+sum(a*np.sin(2*np.pi*f*t+p) for f,a,p in((233,.05,0),(466,.035,1),(699,.02,2)))*(1+.2*np.sin(2*np.pi*6*t)); return x*fi*np.minimum(1,.35+t/.9)
    if k=='vac': x=bp(nz(t),350,6500)*.32+sum(a*np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*1.3*t)) for f,a in((412,.09),(824,.06),(1236,.045),(2060,.02))); return x*fi
    if k=='room': return bp(nz(t),60,500)*.10*fi
    if k=='air':  return sweep(nz(t),500,2400,.6)*fi*.35
def voice(p,gain_db=0,hp=75):
    x,_=librosa.load(p,sr=SR,mono=True); x=bp(x,hp,14500); r=np.sqrt((x[np.abs(x)>.02]**2).mean()); return x*(10**(-19/20)/r)*10**(gain_db/20)
def polish(V):
    "gentle presence + compression with ffmpeg"
    sf.write('/tmp/v0.wav',V,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/v0.wav','-af','equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3600:t=q:w=1:g=2.2,deesser=i=.25,acompressor=threshold=-21dB:ratio=2.6:attack=6:release=90:makeup=2','-ar',str(SR),'-c:a','pcm_f32le','/tmp/v1.wav'],check=True); y,_=sf.read('/tmp/v1.wav'); return y[:len(V)]
def mix(T,vo,fxs,beds,mus,out,duck=9.0,loop_tail=True):
    N=int(round(T*SR)); V=np.zeros(N+SR*2); X=np.zeros(N+SR*4)
    for t,x in vo: i=int(t*SR); V[i:i+len(x)]+=x
    V=polish(V)
    for k,t,g in fxs: x=fx(k); i=max(0,int(t*SR)); X[i:i+len(x)]+=x*g
    for k,t,d,g in beds: x=loopbed(k,d); i=int(t*SR); X[i:i+len(x)]+=x*g
    if loop_tail: X[:SR*2]+=X[N:N+SR*2]*np.linspace(1,0,SR*2)**2   # effect tails wrap round, so the loop has no hole
    e=np.convolve((np.abs(V[:N])>.012).astype('f4'),np.ones(int(.22*SR))/int(.22*SR),'same'); dk=10**(-duck*np.clip(e*1.6,0,1)/20); f=np.convolve((np.abs(V[:N])>.012).astype('f4'),np.ones(int(.10*SR))/int(.10*SR),'same'); dx=10**(-3.0*np.clip(f*1.6,0,1)/20)
    M=mus[:N]*dk[:,None]; Y=V[:N,None]+M+(X[:N]*dx)[:,None]; Y/=max(1,np.abs(Y).max()); sf.write('/tmp/pre.wav',Y,SR,subtype='FLOAT')
    j=json.loads(subprocess.run(['ffmpeg','-i','/tmp/pre.wav','-af','loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr.split('[Parsed_loudnorm')[-1].split(']',1)[1]); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/pre.wav','-af',f"loudnorm=I=-14:TP=-1.6:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000',out],check=True); print('mix LUFS in',j['input_i']); sf.write('/tmp/vo_only.wav',V[:N],SR)
