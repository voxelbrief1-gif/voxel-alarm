cd ../s/fc; python3 - <<'P'
import json, re, numpy as np, torch, soundfile as sf
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
P="facebook/wav2vec2-lv-60-espeak-cv-ft"; V=json.load(open(hf_hub_download(P,'vocab.json'))); IV={i:k for k,i in V.items()}; pm=Wav2Vec2ForCTC.from_pretrained(P).eval(); y,_=sf.read('v16.wav',dtype='float32')
def go(a,b,ways):
    x=y[int(a*16000):int(b*16000)]; x=(x-x.mean())/(x.std()+1e-6)
    with torch.no_grad(): L=pm(torch.tensor(x)[None]).logits[0].log_softmax(-1)
    i=L.argmax(-1).tolist(); print(a,b,' '.join(IV[q] for z,q in enumerate(i) if (z==0 or q!=i[z-1]) and not IV[q].startswith('<')))
    for n,w in ways.items(): print('   ',n,round(-float(torch.nn.functional.ctc_loss(L[:,None],torch.tensor([[V[p] for p in w]]),torch.tensor([len(L)]),torch.tensor([len(w)]),reduction='sum')),1))
pre='dʒ eɪ s ə n æ n d l uː'.split(); post='w ɔː k'.split()
for a,b in ((189.0,190.9),(189.0,190.7),(189.0,190.5)): go(a,b,{'SEE':pre+['s','iː','ə'],'SHEE':pre+['ʃ','iː','ə'],'SHA':pre+['ʃ','ə']})
for a,b in ((189.6,190.5),(189.7,190.6),(189.65,190.35)): go(a,b,{'SEE':['l','uː','s','iː','ə'],'SHEE':['l','uː','ʃ','iː','ə'],'SHA':['l','uː','ʃ','ə']})
# hiss: s = energy above 5 kHz, sh = 2.5-4 kHz
for t in np.arange(189.4,190.8,.04):
    f=np.abs(np.fft.rfft(y[int(t*16000):int(t*16000)+640]*np.hanning(640)))**2; h=np.fft.rfftfreq(640,1/16000); e=lambda p,q:10*np.log10(f[(h>=p)&(h<q)].mean()+1e-9); print(round(t,2),'lo',round(e(200,1000)),'sh',round(e(2200,4000)),'s',round(e(5000,7800)))
P
