import numpy as np, parselmouth, subprocess, os, onnxruntime as ort, kaldi_native_fbank as knf
SR=16000; HERE=os.path.dirname(os.path.abspath(__file__))
def rd(p,sr=SR): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-vn","-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True,check=True).stdout,"<f4").astype("f8")
db=lambda v:20*np.log10(np.maximum(v,1e-9)); rms=lambda x:float(np.sqrt(np.mean(np.square(x)))) if len(x) else 0.
def env(x,w=.03,h=.01): n=int(w*SR); return np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'))[::int(h*SR)]
def phrases(V,gap=.18):
    d=db(env(V)); on=d>np.percentile(d,95)-30; S=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            if S and i-S[-1][1]<gap*100: S[-1][1]=j
            elif j-i>4: S.append([i,j])
            i=j
        else: i+=1
    return [(a/100,b/100) for a,b in S if b-a>15]
class Spk:
    def __init__(s,f):
        o=ort.SessionOptions(); o.intra_op_num_threads=2; o.log_severity_level=3; s.s=ort.InferenceSession(f,o); s.n=s.s.get_inputs()[0].name; s.norm=s.s.get_modelmeta().custom_metadata_map.get('normalize_samples')=='1'
    def __call__(s,x):
        o=knf.FbankOptions(); o.frame_opts.dither=0; o.frame_opts.samp_freq=SR; o.mel_opts.num_bins=80; o.frame_opts.snip_edges=False; f=knf.OnlineFbank(o); x=x/max(1e-6,np.abs(x).max())*.7; f.accept_waveform(SR,(x if s.norm else x*32768).astype('f4').tolist()); f.input_finished(); F=np.stack([f.get_frame(i) for i in range(f.num_frames_ready)]).astype('f4'); F-=F.mean(0); e=s.s.run(None,{s.n:F[None]})[0][0]; return e/np.linalg.norm(e)
def pitch(x):
    p=parselmouth.Sound(x,SR).to_pitch_ac(time_step=.01,pitch_floor=65,pitch_ceiling=420,very_accurate=False,voicing_threshold=.5,octave_jump_cost=.6); return p.selected_array['frequency'],p.xs()
