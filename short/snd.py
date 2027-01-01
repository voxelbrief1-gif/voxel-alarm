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
    if k in('v8','v8down'):   # our own V8-like rev (PC fan turned engine): firing pulses at rpm/15 Hz, cross-plane burble, fan whine on top
        if k=='v8': d=2.3; K=[(0,900),(.12,900),(.5,5200),(.82,2600),(1.15,5900),(1.6,4700),(2.3,4500)]
        else: d=2.1; K=[(0,4500),(.25,3900),(1.2,1300),(1.7,800),(2.1,650)]
        t=tm(d); rpm=np.interp(t,[a for a,b in K],[b for a,b in K]); ph=np.cumsum(rpm/15)/SR; j=1+.04*rng.normal(size=len(t)).cumsum()/np.sqrt(np.arange(1,len(t)+1))
        s=sum((1/h)*np.sin(2*np.pi*h*ph+h*.7) for h in range(1,9))*(1+.38*np.sin(np.pi*ph)); s=s+bp(nz(t),70,2400)*(rpm/5000)*.5; s=np.tanh(2.2*s)*.55
        w=np.sin(2*np.pi*np.cumsum(rpm*.85)/SR)*.05*(rpm/5000); env=np.minimum(1,t/.03)*(np.minimum(1,(d-t)/.5) if k=='v8down' else 1)*(np.clip(1.2-t/d,0,1)**.5 if k=='v8down' else 1)
        return bp(s+w,40,6000)*env*.9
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
    if k=='zap':   t=tm(.40); return (bp(nz(t),1800,11000)*(rng.random(len(t))>.55)*np.exp(-t*9)*.75+np.sign(np.sin(2*np.pi*97*t))*np.exp(-t*14)*.10+bp(nz(t),200,1500)*np.exp(-t*40)*.5)*.8
    if k=='drip':  t=tm(.30); return np.sin(2*np.pi*np.cumsum(520+1500*(t/.3)**2)/SR)*np.exp(-t*20)*.40
    if k=='goo':   t=tm(1.1); return (sweep(nz(t),900,240,.5)*.45+np.sin(2*np.pi*np.cumsum(170-70*t+14*np.sin(2*np.pi*7*t))/SR)*.16)*np.sin(np.pi*t/1.1)**.7
    if k=='down':  t=tm(.75); return np.sin(2*np.pi*np.cumsum(520*np.exp(-t*2.6)+45)/SR)*np.exp(-t*3.2)*np.minimum(1,t/.02)*.42
    if k=='beep':  t=tm(.16); return np.sin(2*np.pi*880*t)*np.minimum(1,t/.008)*np.minimum(1,(.16-t)/.05)*.28
    if k=='ratch': t=tm(.62); r=np.zeros(len(t)); [r.__setitem__(slice(int(o*SR),int(o*SR)+int(.05*SR)),r[int(o*SR):int(o*SR)+int(.05*SR)]+(bp(nz(tm(.05)),1500,8000)*np.exp(-tm(.05)*110))) for o in np.arange(0,.55,.062)]; return r*.85
    if k=='burst': t=tm(.34); return sweep(nz(t),5200,2600,.9)*np.minimum(1,t/.012)*np.exp(-np.maximum(0,t-.16)*22)*.95
    if k=='wipe':  t=tm(.34); return sweep(nz(t),1300,3000,.5)*np.sin(np.pi*t/.34)**1.2*.5
    if k=='crash': t=tm(.9); return (np.sin(2*np.pi*(58*t+7*(1-np.exp(-t*18))))*np.exp(-t*7)*.9+bp(nz(t),250,5200)*np.exp(-t*26)*.8+sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q)*(t>.09) for f,a,q in((930,.10,16),(1710,.07,22),(2640,.05,26))))*.8
    if k=='plug':  t=tm(.22); return (bp(nz(t),600,6000)*np.exp(-t*95)+np.where(t>.06,bp(nz(t),250,2600)*np.exp(-np.maximum(0,t-.06)*70),0)*.9)*.7
    if k=='flat':  t=tm(1.0); return np.sin(2*np.pi*880*t)*np.minimum(1,t/.01)*np.minimum(1,(1.0-t)/.25)*.22
    if k=='frost': # ice racing over plastic: hundreds of tiny cracks getting denser, then a cold shimmer
        t=tm(1.5); x=np.zeros(len(t)); r=np.random.default_rng(9)
        for o in np.sort(r.random(230)**1.3*1.05): i=int(o*SR); q=tm(.03); y=np.sin(2*np.pi*r.uniform(1900,7800)*q)*np.exp(-q*r.uniform(160,420))*r.uniform(.05,.30)*np.sin(np.pi*min(1,o/1.05))**.4; x[i:i+len(q)]+=y
        return x+sweep(nz(t),700,6500,.5)*np.sin(np.pi*np.minimum(1,t/1.0))**2*.32+sum(a*np.sin(2*np.pi*f*t)*np.exp(-np.maximum(0,t-.2)*q)*np.minimum(1,t/.3) for f,a,q in((2637,.03,3),(3951,.025,3.6),(5274,.015,4)))
    if k=='ticks': # clock running faster and faster
        t=tm(.75); x=np.zeros(len(t)); o=0; d=.10
        while o<.70: i=int(o*SR); q=tm(.022); y=bp(nz(q),1500,7000)*np.exp(-q*230)+np.sin(2*np.pi*2100*q)*np.exp(-q*200)*.4; x[i:i+len(q)]+=y[:len(x)-i]; o+=d; d*=.90
        return x*.7
    return kit(k)
_K={}
def kit(k):
    "any id of the CC0 sound kit (github.com/wyzowl/sfx-kit), fetched once; starts at its sync point"
    import io,os,zipfile,urllib.request
    if not _K:
        if not os.path.exists('/tmp/sfxkit.zip'): urllib.request.urlretrieve('https://codeload.github.com/wyzowl/sfx-kit/zip/92780e7','/tmp/sfxkit.zip')
        z=zipfile.ZipFile('/tmp/sfxkit.zip'); r=z.namelist()[0]; j=next(n for n in z.namelist() if n.endswith('sounds.json')); q=json.loads(z.read(j))['sounds']; _K.update({x['id']:(z,j.rsplit('/',1)[0]+'/'+x['file'],x) for x in (q if isinstance(q,list) else q.values())})
    if k not in _K: raise SystemExit('STOP: no sound '+k)
    z,f,x=_K[k]; y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-f','f32le','-ac','1','-ar',str(SR),'pipe:1'],input=z.read(f),capture_output=True,check=True).stdout,'<f4').astype('f8'); return y[int(x['sync']['at']*SR):]*10**((x.get('under_voiceover_db') or 0)/20)
def loopbed(k,d):
    t=tm(d); fi=np.minimum(1,t/.18)*np.minimum(1,(d-t)/.14)
    if k=='fan': x=bp(nz(t),120,1500)*.30+sum(a*np.sin(2*np.pi*f*t+p) for f,a,p in((233,.05,0),(466,.035,1),(699,.02,2)))*(1+.2*np.sin(2*np.pi*6*t)); return x*fi*np.minimum(1,.35+t/.9)
    if k=='vac': x=bp(nz(t),350,6500)*.32+sum(a*np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*1.3*t)) for f,a in((412,.09),(824,.06),(1236,.045),(2060,.02))); return x*fi
    if k=='room': return bp(nz(t),60,500)*.10*fi
    if k=='air':  return sweep(nz(t),500,2400,.6)*fi*.35
def voice(p,gain_db=0,hp=75):
    x,_=librosa.load(p,sr=SR,mono=True); x=bp(x,hp,14500); r=np.sqrt((x[np.abs(x)>.02]**2).mean()); return x*(10**(-19/20)/r)*10**(gain_db/20)
def box(x,n):
    c=np.concatenate([[0],np.cumsum(np.concatenate([np.zeros(n//2),x,np.zeros(n)]))]); return (c[n:n+len(x)]-c[:len(x)])/n
def polish(V):
    "gentle presence + compression with ffmpeg"
    sf.write('/tmp/slim_v0.wav',V,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/slim_v0.wav','-af','equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3600:t=q:w=1:g=2.2,deesser=i=.25,acompressor=threshold=-21dB:ratio=2.6:attack=6:release=90:makeup=2','-ar',str(SR),'-c:a','pcm_f32le','/tmp/slim_v1.wav'],check=True); y,_=sf.read('/tmp/slim_v1.wav'); return y[:len(V)]
def mix(T,vo,fxs,beds,mus,out,duck=9.0,loop_tail=True):
    N=int(round(T*SR)); V=np.zeros(N+SR*2); X=np.zeros(N+SR*4)
    for t,x in vo: i=int(t*SR); V[i:i+len(x)]+=x
    V=polish(V)
    for k,t,g in fxs: x=fx(k); i=max(0,int(t*SR)); X[i:i+len(x)]+=x*g
    for k,t,d,g in beds: x=loopbed(k,d); i=int(t*SR); X[i:i+len(x)]+=x*g
    if loop_tail: X[:SR*2]+=X[N:N+SR*2]*np.linspace(1,0,SR*2)**2   # effect tails wrap round, so the loop has no hole
    e=box((np.abs(V[:N])>.012).astype('f8'),int(.22*SR)); dk=10**(-duck*np.clip(e*1.6,0,1)/20); f=box((np.abs(V[:N])>.012).astype('f8'),int(.10*SR)); dx=10**(-3.0*np.clip(f*1.6,0,1)/20)
    M=mus[:N]*dk[:,None]; Y=V[:N,None]+M+(X[:N]*dx)[:,None]; Y/=max(1,np.abs(Y).max()); sf.write('/tmp/slim_pre.wav',Y,SR,subtype='FLOAT')
    j=json.JSONDecoder().raw_decode(subprocess.run(['ffmpeg','-i','/tmp/slim_pre.wav','-af','loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr.split('[Parsed_loudnorm')[-1].split(']',1)[1].lstrip())[0]; subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/slim_pre.wav','-af',f"loudnorm=I=-14:TP=-1.6:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000',out],check=True); print('mix LUFS in',j['input_i']); sf.write('/tmp/slim_vo_only.wav',V[:N],SR)
