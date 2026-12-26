import sys,subprocess,numpy as np
f=sys.argv[1]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout,'<f4')
print('audio len',len(a)/48000)
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('last/first 100 ms dB',[round(r(a[-(i+1)*4800:len(a)-i*4800]),1) for i in (4,3,2,1,0)],[round(r(a[i*4800:(i+1)*4800]),1) for i in range(5)])
j=np.concatenate([a[-2400:],a[:2400]]); d=np.abs(np.diff(j)); print('step at join',round(float(d[2399]),4),'median',round(float(np.median(d)),4),'p99',round(float(np.percentile(d,99)),4))
v=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=108:192,format=gray','-f','rawvideo','-'],capture_output=True).stdout
v=np.frombuffer(v,np.uint8).reshape(-1,192,108).astype(float); D=[np.abs(v[i]-v[i-1]).mean() for i in range(len(v))]
print('frames',len(v),'diff around join',[round(D[i],1) for i in (-4,-3,-2,-1,0,1,2,3,4)])
