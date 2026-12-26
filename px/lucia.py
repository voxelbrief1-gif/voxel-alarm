"""lucia.py DIR : in every take r07.. : is the name loo-SEE-uh (s) or loo-SHEE-uh? Higher SEE minus best other = clearer. Also the hiss balance (s = above 5 kHz) at the name."""
import sys, glob, json, re, numpy as np, torch, librosa
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
P = "facebook/wav2vec2-lv-60-espeak-cv-ft"; V = json.load(open(hf_hub_download(P, 'vocab.json'))); IV = {i: k for k, i in V.items()}; pm = Wav2Vec2ForCTC.from_pretrained(P).eval()
pre = 'dʒ eɪ s ə n æ n d l uː'.split(); post = 'w ɔː k'.split(); W = {'SEE': ['s', 'iː', 'ə'], 'SHEE': ['ʃ', 'iː', 'ə'], 'CHEE': ['tʃ', 'iː', 'ə'], 'SHA': ['ʃ', 'ə']}
for f in sorted(glob.glob(sys.argv[1] + '/L__r*_*.wav')):
    if int(re.search(r'_r(\d\d)_', f)[1]) < 7: continue
    y = librosa.load(f, sr=16000)[0]; w = json.load(open(f[:-4] + '.json'))['words']; n = [re.sub('[^a-z]', '', q[0].lower()) for q in w]
    try: a = w[n.index('jason')][1]; b = w[[i for i, q in enumerate(n) if q.startswith('walk')][0]][2]
    except Exception: print(f, 'words?', n[:14]); continue
    x = y[int(max(0, a - .05) * 16000):int((b + .05) * 16000)]; x = (x - x.mean()) / (x.std() + 1e-6)
    with torch.no_grad(): L = pm(torch.tensor(x)[None]).logits[0].log_softmax(-1)
    i = L.argmax(-1).tolist(); s = {k: round(-float(torch.nn.functional.ctc_loss(L[:, None], torch.tensor([[V[p] for p in pre + c + post]]), [len(L)], [len(pre + c + post)], reduction='sum')), 1) for k, c in W.items()}
    print(f.split('/')[-1], 'margin', round(s['SEE'] - max(s['SHEE'], s['CHEE'], s['SHA']), 1), s, ' '.join(IV[q] for z, q in enumerate(i) if (z == 0 or q != i[z - 1]) and not IV[q].startswith('<')), flush=True)
