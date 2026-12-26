"""name_check.py OUT : how the name in NAME sounds in every take (open phoneme model). Reads gdsafe:PX_build/$JOB/<folder>/ wavs that match INC. Log: file, time, score per way (higher = closer), heard phones. No script text."""
import sys, os, json, re, subprocess, glob, torch, numpy as np, librosa, soundfile as sf
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
from faster_whisper import WhisperModel
P = "facebook/wav2vec2-lv-60-espeak-cv-ft"; V = json.load(open(hf_hub_download(P, "vocab.json"))); IV = {i: k for k, i in V.items()}; pm = Wav2Vec2ForCTC.from_pretrained(P).eval(); W = WhisperModel("small.en", device="cpu", compute_type="int8")
WAYS = {"see": ["l", "uː", "s", "iː", "ə"], "shee": ["l", "uː", "ʃ", "iː", "ə"], "sha": ["l", "uː", "ʃ", "ə"]}; res = {}
for f in sorted(glob.glob("w/**/*.wav", recursive=True) + glob.glob("w/**/*.mp3", recursive=True)):
    y = librosa.load(f, sr=16000)[0]; ws = [(a.word.strip(), a.start, a.end) for s in W.transcribe(y, word_timestamps=True, language="en", initial_prompt="GTA 6, Lucia, Linda, Jason.")[0] for a in s.words]; n = []
    for w, a, b in ws:
        k = re.sub(r"[^a-z]", "", w.lower())
        if not re.match(r"lu[cs]|loo[sc]", k): continue
        i0, i1 = int(max(0, a - .5) * 16000), int((b + .5) * 16000); z = y[i0:i1]
        with torch.no_grad(): L = torch.log_softmax(pm(torch.tensor((z - z.mean()) / (z.std() + 1e-7))[None]).logits[0], -1)
        st = len(z) / 16000 / len(L); S = L[int((a - i0 / 16000 - .12) / st) if a - i0 / 16000 > .12 else 0:int((b - i0 / 16000 + .12) / st)]; r = {}
        for q, c in WAYS.items():
            t = torch.tensor([V[x] for x in c]); r[q] = round(-float(torch.nn.functional.ctc_loss(S[:, None], t[None], [len(S)], [len(t)], blank=V["<pad>"], reduction="sum", zero_infinity=True)), 1)
        ph = []; last = -1
        for g in S.argmax(-1).tolist():
            if g != last and g != V["<pad>"]: ph.append(IV[g])
            last = g
        n.append([round(a, 2), round(b, 2), r, "".join(ph)])
    if n: res[f] = n; print(os.path.basename(f), "SEE" if all(x[2]["see"] > max(x[2]["shee"], x[2]["sha"]) for x in n) else "SHEE", n, flush=True)
json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False)
