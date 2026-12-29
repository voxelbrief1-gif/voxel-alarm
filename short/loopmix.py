# loopmix.py cutdir name out.wav [shift] : same sounds as mk_audio.py, but mixed on a circle, so the end runs into the start (LOOP_RULE.md)
import os,sys,json; d,name,out=sys.argv[1:4]; SHIFT=float(sys.argv[4]) if len(sys.argv)>4 else .12; os.chdir(d); sys.path.insert(0,d)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mk_audio.py')).read().split('OFF=')[0]); import snd; D_=json.load(open('day.json')); MX=dict(dict(music_db=-23,duck_db=6.5,lowpass=0,room=.5,fx=1),**D_.get('mix',{}))
N=int(round(T*SR)); C=lambda:np.zeros(N)
def put(B_,t,x): B_[(int(round(t*SR))+np.arange(len(x)))%N]+=x if len(x)<=N else x[:N]
VO=[[L[k]['s'],v[k]] for k in L]
VO[-1][0]-=0                                             # last sentence a little earlier: one breath before the first word again
V=C(); [put(V,t,np.asarray(x,'f8')) for t,x in VO]
t3=np.tile(V,3); V=t3[N:2*N]
X=C(); [put(X,max(t,-.2),fx(k)*g) for k,t,g in F if not k.startswith('say_')]
G=C(); [put(G,t,fx(k)*g) for k,t,g in F if k.startswith('say_')]   # lines spoken in the game: music goes down under them too, effects never do
for k,t,dd,g in B:
    if k=='room': g=MX['room']; xx=loopbed('room',T+.16); f_=int(.16*SR); u=np.linspace(0,1,f_); raw=bp(nz(np.zeros(N+f_)),60,500)*.10; raw[:f_]*=np.sqrt(u); raw[-f_:]*=np.sqrt(1-u); y=raw[:N].copy(); y[:f_]+=raw[N:]; X+=y*g; continue
    if t+dd>T-.05:                                           # a bed that is on at the end fades away after the join, not before it
        ex=T-t+1.0; x=loopbed(k,ex+.2)[:int(ex*SR)]; q=int(.9*SR); x[-q:]*=np.linspace(1,0,q)**1.5; put(X,t,x*g); continue
    put(X,t,loopbed(k,dd)*g)
# music: pick the stretch whose end sounds like what comes before its start, then blend 1.2 s into that lead-in
m,_=librosa.load('music.mp3',sr=SR,mono=False); m=m.T; mono=m.mean(1)
os_=librosa.onset.onset_strength(y=mono,sr=SR,hop_length=240); os_-=os_.mean(); nf=2*len(os_); FT_=np.fft.rfft(os_,nf); ac=np.fft.irfft(FT_*np.conj(FT_),nf)[:len(os_)]; lg=np.arange(len(ac))/200; wn=np.where(abs(lg/T-1)<.012)[0]; bl=lg[wn[np.argmax(ac[wn])]]; ratio=T/bl
nn=int(len(m)*ratio); pos=np.arange(nn)/ratio; m=np.stack([np.interp(pos,np.arange(len(m)),m[:,c]) for c in(0,1)],1); mono=m.mean(1); print('music speed x%.4f (beat length fits the Short), self-likeness %.2f'%(1/ratio,ac[wn].max()/ac[0]))
hop=2400; H_=librosa.feature.melspectrogram(y=mono,sr=SR,n_fft=4800,hop_length=hop,n_mels=48); M_=librosa.power_to_db(H_); M_=(M_-M_.mean(1,keepdims=True)); rm=librosa.feature.rms(y=mono,frame_length=SR,hop_length=hop)[0]; W_=40; rs=librosa.feature.rms(y=mono,frame_length=4800,hop_length=hop)[0]; md=np.median(rs); P_=T*SR/hop
best=[]
for o in range(W_+4,int(len(mono)/hop-P_-W_-2)):
    a_=M_[:,o-W_:o+W_//2]; p=int(round(o+P_)); b_=M_[:,p-W_:p+W_//2]; c_=(a_*b_).sum()/np.sqrt((a_**2).sum()*(b_**2).sum()+1e-9); lv=abs(20*np.log10(rm[o]/max(rm[p],1e-6))); quiet=20*np.log10(min(rm[o-12:o+12].min(),rm[p-12:p+1].min())/np.median(rm)+1e-9)-4; hol=np.mean(rs[o:p]<md*.18); best.append((c_-.05*lv-(.8 if quiet<-9 else 0)-(1.5 if rs[o-6:o+6].min()<md*.25 else 0),o))
best.sort(reverse=True); import scipy.signal as ss
def fine(o):
    O=o*hop; ref=mono[O-SR:O]; q=480; c=mono[O+N-SR-q:O+N+q]; cc=ss.correlate(c,ref,'valid',method='fft')/np.sqrt((ref**2).sum()*(c**2).sum()+1e-9); return float(cc.max())
cand=[(s_+.8*fine(o),s_,o) for s_,o in best[:400]]
if D_.get('hits'):                                       # day file "hits": moments that should land on a beat of the music
    from anchors import at; HT=[at(q) for q in D_['hits']]; oe=librosa.onset.onset_strength(y=mono,sr=SR,hop_length=480); oe=oe/oe.mean(); bt=lambda o:float(np.mean([oe[max(0,int((o*hop/SR+h)*100)-4):int((o*hop/SR+h)*100)+5].max() for h in HT])); Bt={o:bt(o) for _,_,o in cand}; m0,s0=np.mean(list(Bt.values())),np.std(list(Bt.values()))+1e-6; cand=[(q+.10*(Bt[o]-m0)/s0,w,o) for q,w,o in cand]; print('beats under the hits: best %.2f, usual %.2f'%(Bt[max(cand)[2]],m0))
cand.sort(reverse=True); tot,s_,o=cand[0]; O=o*hop; k_=0
# bar grid: no hole right before the join (quietest 100 ms of the last second against the stretch)
seg=m[O:O+N].copy(); xf=int(1.2*SR); u=np.linspace(0,1,xf)[:,None]; lead=m[O-xf:O]; seg[-xf:]=m[O+N-xf:O+N]*np.cos(u*np.pi/2)+lead*np.sin(u*np.pi/2)
r=np.sqrt((seg**2).mean()); mu=seg*(10**(MX['music_db']/20)/r)
if MX['lowpass']: from scipy.signal import butter,sosfilt; q3=np.tile(mu,(3,1)); mu=sosfilt(butter(4,MX['lowpass'],fs=SR,output='sos'),q3,axis=0)[N:2*N]*(np.sqrt((mu**2).mean())/np.sqrt((sosfilt(butter(4,MX['lowpass'],fs=SR,output='sos'),q3,axis=0)[N:2*N]**2).mean())); X*=1
X=X*MX['fx']; print(name,'music from %.2f s, likeness %.2f, wave match %.2f'%(O/SR,s_,(tot-s_)/.8))
on=lambda w:(lambda z:box(np.tile(z,3),int(w*SR))[N:2*N])((np.abs(V+G)>.012).astype('f8')); dk=10**(-MX['duck_db']*np.clip(on(.22)*1.6,0,1)/20); dx=10**(-7.0*np.clip(on(.10)*1.6,0,1)/20)
Y=(V+G)[:,None]+mu*dk[:,None]+(X*dx)[:,None]; Y/=max(1,np.abs(Y).max()); Z=np.tile(Y,(3,1)); p='/tmp/lm_%s.wav'%name; sf.write(p,Z,SR,subtype='FLOAT')
j=json.JSONDecoder().raw_decode(subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr.split('[Parsed_loudnorm')[-1].split(']',1)[1].lstrip())[0]
g=10**((-14-float(j['input_i']))/20); lim=10**(-float(os.environ.get('LIM','2.2'))/20)
subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af',f'volume={g},aresample=192000,alimiter=limit={lim}:attack=3:release=60:level=disabled,aresample=48000','-c:a','pcm_f32le',p+'.2.wav'],check=True); q,_=sf.read(p+'.2.wav'); q=q[N:2*N]; g2=1
for _ in range(3):
    l=float(subprocess.run(['ffmpeg','-i','pipe:0','-af','ebur128','-f','null','-'],input=(lambda b:(sf.write(b,np.tile(q,(2,1)),SR,format='WAV',subtype='FLOAT'),b.getvalue())[1])(__import__('io').BytesIO()),capture_output=True).stderr.decode().split('I:')[-1].split()[0]); g2*=10**((-14-l)/20)
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af',f'volume={g*g2},aresample=192000,alimiter=limit={lim}:attack=3:release=60:level=disabled,aresample=48000','-c:a','pcm_f32le',p+'.2.wav'],check=True); q,_=sf.read(p+'.2.wav'); q=q[N:2*N]
sf.write(out,q,SR,subtype='PCM_24'); sf.write('/tmp/lm_vo_%s.wav'%name,V,SR)
# join test: loudness of 60 ms steps round the join, and the jump between the last and the first sample against normal steps
D=np.concatenate([q,q]).mean(1); e=[20*np.log10(np.sqrt((D[N+i*2880:N+(i+1)*2880]**2).mean())+1e-9) for i in range(-10,10)]; st=np.abs(np.diff(D)); bg=mu*dk[:,None]+X[:,None]*0; bb=np.concatenate([bg,bg]).mean(1)*g*g2; print(' music alone',[round(20*np.log10(np.sqrt((bb[N+i*2880:N+(i+1)*2880]**2).mean())+1e-9)) for i in range(-10,10)]); print(' dB round the join',[round(x) for x in e]); print(' step at join %.4f, normal 99%% %.4f'%(st[N-1],np.quantile(st,.99)),'gain',round(20*np.log10(g),1))
