"""Checks by SOUND how names came out in voice takes (open phoneme model, not a spelling transcript). python gk_names.py job.json out <shard>
job: {"dirs":["reads_L",..],"names":["Hera",..]}; result (phones per name and take) goes to the private Drive only: PX_build/<job>/pack/names.json; the log has counts."""
import sys,os,json,glob,re,subprocess,numpy as np,soundfile as sf,librosa,torch
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
C=json.load(open(sys.argv[1])); J=os.environ["JOB"]; src=os.environ.get("OUTROOT","gdsafe:PX_build/")+J+"/"; R={}
P="facebook/wav2vec2-lv-60-espeak-cv-ft"; V=json.load(open(hf_hub_download(P,"vocab.json"))); IV={i:k for k,i in V.items()}; pm=Wav2Vec2ForCTC.from_pretrained(P).eval(); N=[n.lower() for n in C["names"]]
for d in C["dirs"]:
    subprocess.run(["rclone","copy",src+d,"in/"+d,"-q"])
    for f in sorted(glob.glob(f"in/{d}/*.json")):
        b=f[:-5]; a=[x for x in (b+".flac",b+".wav") if os.path.exists(x)]
        if not a: continue
        w=json.load(open(f)).get("words") or []; H=[(re.sub(r"[^a-z]","",x[0].lower()),x[1],x[2]) for x in w]; H=[h for h in H if any(h[0].startswith(n) for n in N)]
        if not H: continue
        x,sr=sf.read(a[0],dtype="float32"); y=librosa.resample(x,orig_sr=sr,target_sr=16000)
        with torch.no_grad(): Lg=pm(torch.tensor((y-y.mean())/(y.std()+1e-7))[None]).logits[0].argmax(-1).tolist()
        st=len(y)/16000/len(Lg); ph=[]; last=-1
        for i,k in enumerate(Lg):
            if k!=last and k!=V["<pad>"]: ph.append([IV[k],i*st])
            last=k
        R[d+"/"+os.path.basename(b)]=[[n,round(s,2),round(e,2)," ".join(p for p,t in ph if s-.10<=t<=e+.08)] for n,s,e in H]
json.dump(R,open("names.json","w"),ensure_ascii=False); subprocess.run(["rclone","copyto","names.json",f"gdsafe:PX_build/{J}/pack/names_{C['dirs'][0]}.json","-q"]); print("NAMES takes",len(R),"names",sum(map(len,R.values())),flush=True)
