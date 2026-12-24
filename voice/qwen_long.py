"""Whole long in one Qwen3-TTS preset voice (Apache-2.0), spoken paragraph by paragraph so the rhythm stays human, then cut back into script lines.
python qwen_long.py job.json out <shard> <nshards> <speaker> [takes]  -> out/<speaker>/<group>_<k>.wav + .json (match, wps, per line [start,end], words)"""
import sys,os,re,json,time,difflib,numpy as np,torch,soundfile as sf,librosa
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
J=json.load(open(sys.argv[1])); OUT=sys.argv[2]; A,B=int(sys.argv[3]),int(sys.argv[4]); SPK=sys.argv[5]; K=int(sys.argv[6]) if len(sys.argv)>6 else 2; ONLY=set(x for x in os.environ.get('ONLY','').split(',') if x); K0=int(os.environ.get('K0') or 0)
torch.set_num_threads(os.cpu_count()); m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice',device_map='cpu',dtype=torch.float32); asr=WhisperModel('small.en',device='cpu',compute_type='int8')
norm=lambda s:re.sub(r"[^a-z0-9 ]"," ",s.lower().replace("'","")).split(); os.makedirs(f'{OUT}/{SPK}',exist_ok=True)
Q=[g for g in J['groups'] if not ONLY or g['id'] in ONLY]
for g in Q[A::B]:
    for k in range(K0,K0+K):
        t0=time.time(); torch.manual_seed(900+53*k+int(g['id'][1:])); tx=' '.join(g['texts'])
        w,sr=m.generate_custom_voice(text=tx,language='English',speaker=SPK,instruct=J['base']+g['instr'],max_new_tokens=900,temperature=.85); x=np.asarray(w[0],'f4'); y=librosa.resample(x,orig_sr=sr,target_sr=16000)
        ws=[[a.word.strip(),float(a.start),float(a.end)] for s in asr.transcribe(y,word_timestamps=True,language='en')[0] for a in s.words]
        want=[];own=[]
        for li,t in enumerate(g['texts']):
            for z in norm(t): want.append(z); own.append(li)
        got=[];gi=[]
        for wi,a in enumerate(ws):
            for z in norm(a[0]): got.append(z); gi.append(wi)
        sm=difflib.SequenceMatcher(None,want,got,autojunk=False); mt=sm.ratio(); mp={}
        for a,b,n in sm.get_matching_blocks():
            for q in range(n): mp[a+q]=gi[b+q]
        e=np.convolve(np.abs(x),np.ones(int(.02*sr))/int(.02*sr),'same'); cut=[0.0]; ok=True; n_l=len(g['texts'])
        for li in range(1,n_l):
            L_=[mp[i] for i in range(len(want)) if own[i]==li-1 and i in mp]; R_=[mp[i] for i in range(len(want)) if own[i]==li and i in mp]
            if not L_ or not R_: ok=False; cut.append(cut[-1]); continue
            a,b=ws[L_[-1]][1],ws[R_[0]][2]; ia,ib=int(max(0,a)*sr),int(min(len(x)/sr,b)*sr)
            # quietest 60 ms between the two words
            seg=e[ia:ib]; h=max(1,int(.06*sr)); s2=np.convolve(seg,np.ones(h)/h,'same') if len(seg)>h else seg; cut.append((ia+int(np.argmin(s2)))/sr)
        cut.append(len(x)/sr); p=f"{OUT}/{SPK}/{g['id']}_{k}"; sf.write(p+'.wav',x,sr); vo=np.flatnonzero(e>.008); d=(vo[-1]-vo[0])/sr if len(vo) else 1; f0=librosa.yin(y,fmin=70,fmax=350,sr=16000)
        json.dump(dict(match=mt,wps=len(want)/d,ok=ok,cut=cut,lines=g['lines'],words=ws,f0=float(np.median(f0)),sd=float(np.std(12*np.log2(f0/np.median(f0))))),open(p+'.json','w')); print(SPK,g['id'],k,'match %.2f wps %.2f ok %s %.0fs f0 %.0f in %.0fs'%(mt,len(want)/d,ok,len(x)/sr,np.median(f0),time.time()-t0),flush=True)
