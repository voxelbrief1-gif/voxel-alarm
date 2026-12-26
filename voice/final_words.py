"""Finished audio -> word list with times (whisper medium.en) + sounds heard around each word (open phoneme model). python final_words.py track.wav out.json . Prints counts only."""
import sys,json,torch,librosa,numpy as np
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
from faster_whisper import WhisperModel
y,_=librosa.load(sys.argv[1],sr=16000); P="facebook/wav2vec2-lv-60-espeak-cv-ft"; V=json.load(open(hf_hub_download(P,"vocab.json"))); IV={i:k for k,i in V.items()}
W=WhisperModel("medium.en",device="cpu",compute_type="int8"); ws=[[a.word.strip(),round(float(a.start),2),round(float(a.end),2),round(float(a.probability),2)] for s in W.transcribe(y,word_timestamps=True,language="en",beam_size=5,condition_on_previous_text=False)[0] for a in s.words]
pm=Wav2Vec2ForCTC.from_pretrained(P).eval(); ph=[]; last=-1; N=16000*20
for o in range(0,len(y),N):
    x=y[o:o+N]
    if len(x)<800: continue
    with torch.no_grad(): L=pm(torch.tensor((x-x.mean())/(x.std()+1e-7))[None]).logits[0]
    st=len(x)/16000/len(L)
    for i,k in enumerate(L.argmax(-1).tolist()):
        if k!=last and k!=V["<pad>"]: ph.append([IV[k],round(o/16000+i*st,2)])
        last=k
out=[[w,a,b,p,"".join(q for q,t in ph if a-.10<=t<=b+.08)] for w,a,b,p in ws]
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False); print("words",len(out),"sounds",len(ph))
