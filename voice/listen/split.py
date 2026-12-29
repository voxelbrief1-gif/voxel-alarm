"Voice out of a finished mix (Spleeter 2 stems, MIT, as ONNX): split(mix 44.1 kHz stereo) -> voice, rest (mono)"
import numpy as np, onnxruntime as ort, subprocess, os
R=44100; N,H=4096,1024; W=np.hanning(N+1)[:-1].astype('f4')
def rd2(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-vn","-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True,check=True).stdout,"<f4").reshape(-1,2).T.copy()
def split(p,d):
    o=ort.SessionOptions(); o.log_severity_level=3; x=rd2(p); L=x.shape[1]; x=np.pad(x,((0,0),(N,N+H))); n=1+(x.shape[1]-N)//H; idx=np.arange(n)[:,None]*H+np.arange(N); Z=np.fft.rfft(x[:,idx]*W,axis=-1).astype('c8'); A=np.abs(Z)[...,:1024].astype('f4'); k=-n%512; A=np.pad(A,((0,0),(0,k),(0,0))).reshape(2,-1,512,1024); S=[]
    for q in('vocals','accompaniment'): s=ort.InferenceSession(f'{d}/{q}.onnx',o); S.append(np.concatenate([s.run(None,{'x':A[:,i:i+1]})[0] for i in range(A.shape[1])],1)**2)
    m=(S[0]+5e-11)/(S[0]+S[1]+1e-10); m=m.reshape(2,-1,1024)[:,:n]; m=np.pad(m,((0,0),(0,0),(0,N//2+1-1024))); y=np.fft.irfft(Z*m,axis=-1)*W; O=np.zeros(x.shape); w=np.zeros(x.shape[1])
    for i in range(n): O[:,i*H:i*H+N]+=y[:,i]; w[i*H:i*H+N]+=W**2
    v=(O/np.maximum(w,1e-3))[:,N:N+L].mean(0); return v,x[:,N:N+L].mean(0)-v
if __name__=='__main__':
    import sys,time; t=time.time(); v,b=split(sys.argv[1],sys.argv[2])
    for q,z in(('V',v),('B',b),('M',v+b)): subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ac","1","-ar",str(R),"-i","-",f"{sys.argv[3]}_{q}.flac"],input=z.astype("<f4").tobytes(),check=True)
    print(sys.argv[3],'%.1f s of sound in %.0f s'%(len(v)/R,time.time()-t))
