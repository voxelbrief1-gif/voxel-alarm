"""Finished takes of a long: names by SOUND, voice check per take, everything in one tar for the edit. python px_takes_check.py job.json out 0
job: {"src":"reads_full","names":{"Lucia":{"see":[..]}},"wav":"optional finished track in the job folder"}"""
import sys, json, os, glob, subprocess, tarfile
subprocess.run([sys.executable, "-m", "pip", "-q", "install", "praat-parselmouth", "librosa"]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re, torch, numpy as np, librosa, vc_core as C
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); R = os.environ["OUTROOT"] + os.environ["JOB"] + "/"; subprocess.run(["rclone", "copy", R + J["src"], "t", "-q"])
P = "facebook/wav2vec2-lv-60-espeak-cv-ft"; V = json.load(open(hf_hub_download(P, "vocab.json"))); IV = {i: k for k, i in V.items()}; pm = Wav2Vec2ForCTC.from_pretrained(P).eval(); norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower()); rep = {}
for f in sorted(glob.glob("t/*.flac") + glob.glob("t/*.wav")):
    n = os.path.basename(f).rsplit(".", 1)[0]; x, sr = librosa.load(f, sr=16000); j = f.rsplit(".", 1)[0] + ".json"; ws = json.load(open(j))["words"] if os.path.exists(j) else []
    with torch.no_grad(): L = torch.log_softmax(pm(torch.tensor((x - x.mean()) / (x.std() + 1e-7))[None]).logits[0], -1)
    st = len(x) / 16000 / len(L); ph = []; last = -1
    for i, k in enumerate(L.argmax(-1).tolist()):
        if k != last and k != V["<pad>"]: ph.append([IV[k], round(i * st, 2)])
        last = k
    nm = []
    for name, ways in J.get("names", {}).items():
        for w, a, b in ws:
            if norm(w).startswith(norm(name)):
                S = L[max(0, int((a - .12) / st)):int((b + .12) / st)]; r = {}
                for k, q in ways.items():
                    t = torch.tensor([V[z] for z in q]); r[k] = round(-float(torch.nn.functional.ctc_loss(S[:, None], t[None], [len(S)], [len(t)], blank=V["<pad>"], reduction="sum", zero_infinity=True)), 1)
                nm.append([name, r, "".join(p for p, t in ph if a - .12 <= t <= b + .12)])
    X = C.load(f); real = [round(float(C.detector(C.tidy(X[int(s * C.SR):int(e * C.SR)]))), 2) for s, e in (C.chunks(X) if len(X) > 11 * C.SR else [[0, len(X) / C.SR]]) if e - s > .8]
    rep[n] = {"names": nm, "real": real, "phones": "".join(p for p, t in ph)}; print("TAKE", n, "real", min(real) if real else None, nm, flush=True)
json.dump(rep, open(out + "/takes_report.json", "w"), ensure_ascii=False, indent=0)
with tarfile.open(out + "/takes.tar", "w") as T:
    for f in glob.glob("t/*"): T.add(f, os.path.basename(f))
    T.add(out + "/takes_report.json", "takes_report.json")
subprocess.run(["rclone", "copy", out, R + "takes_ok", "-q"]); print("DONE", len(rep), os.path.getsize(out + "/takes.tar"))
