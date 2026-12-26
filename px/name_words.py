"""name_words.py DIR OUT.json 'alexia,ashford' : phones of every given name in every wav of DIR (own word times from X.json, else the ear's). Log: file, second, phones only."""
import sys, os, json, re, glob, torch, librosa
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
from faster_whisper import WhisperModel
P = "facebook/wav2vec2-lv-60-espeak-cv-ft"; V = json.load(open(hf_hub_download(P, "vocab.json"))); IV = {i: k for k, i in V.items()}; pm = Wav2Vec2ForCTC.from_pretrained(P).eval(); W = WhisperModel("small.en", device="cpu", compute_type="int8")
N = sys.argv[3].split(','); res = {}
for f in sorted(glob.glob(sys.argv[1] + "/**/*.wav", recursive=True)):
    y = librosa.load(f, sr=16000)[0]; j = f[:-4] + '.json'
    ws = json.load(open(j))['words'] if os.path.exists(j) else [(a.word.strip(), a.start, a.end) for s in W.transcribe(y, word_timestamps=True, language="en", initial_prompt="Alexia Ashford, Alfred Ashford, Claire Redfield.")[0] for a in s.words]
    for w, a, b in ws:
        k = re.sub(r"[^a-z]", "", w.lower()); h = next((n for n in N if k.startswith(n)), None)
        if not h: continue
        i0, i1 = int(max(0, a - .6) * 16000), int((b + .6) * 16000); z = y[i0:i1]
        with torch.no_grad(): L = pm(torch.tensor((z - z.mean()) / (z.std() + 1e-7))[None]).logits[0]
        st = len(z) / 16000 / len(L); c = max(0, int((a - i0 / 16000 - .10) / st)); ph, last = [], -1
        for g in L[c:int((b - i0 / 16000 + .10) / st)].argmax(-1).tolist():
            if g != last and g != V["<pad>"]: ph.append(IV[g])
            last = g
        res.setdefault(h, []).append([os.path.basename(f), round(a, 1), "".join(ph)])
for h in res: print('NAME', h); [print('  ', *x) for x in res[h]]
json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False)
