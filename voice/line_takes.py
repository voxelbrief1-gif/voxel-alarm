"""Line-by-line takes in one cloned voice (Qwen3-TTS, Apache-2.0) plus a SOUND check of names: open phoneme model, not a spelling transcript.
python line_takes.py job.json out <shard>   job: {"ref","ref_text","temps":[..],"n":3,"seed":0,"dest","parts":[["id","text"],..],"names":{"Lucia":{"see":["l","uː","s","iː","ə"],..}},"check":["reads/x"]}
Every take: wav + json (word times, pitch, phones with times, per name the log score of each way to say it, higher = closer)."""
import sys, json, os, time, re, subprocess, difflib, torch, numpy as np, soundfile as sf, librosa, glob
J = json.load(open(sys.argv[1])); out = sys.argv[2]; sh = int(sys.argv[3]); os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count()); D = "gd:PX_build/" + os.environ["JOB"] + "/"
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
from faster_whisper import WhisperModel
P = "facebook/wav2vec2-lv-60-espeak-cv-ft"; V = json.load(open(hf_hub_download(P, "vocab.json"))); IV = {i: k for k, i in V.items()}; pm = Wav2Vec2ForCTC.from_pretrained(P).eval(); W = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()).split()
def look(x, sr, text):
    y = librosa.resample(x, orig_sr=sr, target_sr=16000); ws = [[a.word.strip(), float(a.start), float(a.end)] for s in W.transcribe(y, word_timestamps=True, language="en", initial_prompt="Red Dead, GTA 6, Lucia.")[0] for a in s.words]
    with torch.no_grad(): L = torch.log_softmax(pm(torch.tensor((y - y.mean()) / (y.std() + 1e-7))[None]).logits[0], -1)
    st = len(y) / 16000 / len(L); ph = []; last = -1
    for i, k in enumerate(L.argmax(-1).tolist()):
        if k != last and k != V["<pad>"]: ph.append([IV[k], round(i * st, 2)])
        last = k
    nm = []
    for name, ways in J.get("names", {}).items():
        for w, a, b in ws:
            if norm(name)[0] in norm(w)[0:1] or (norm(w) and norm(w)[0].startswith(norm(name)[0])):
                S = L[max(0, int((a - .12) / st)):int((b + .12) / st)]; r = {}
                for k, q in ways.items():
                    t = torch.tensor([V[z] for z in q]); r[k] = round(-float(torch.nn.functional.ctc_loss(S[:, None], t[None], [len(S)], [len(t)], blank=V["<pad>"], reduction="sum", zero_infinity=True)), 2)
                nm.append([name, a, b, r, "".join(p for p, t in ph if a - .12 <= t <= b + .12)])
    f, _, _ = librosa.pyin(y, fmin=60, fmax=350, sr=16000, frame_length=1024); f = f[~np.isnan(f)]; p = float(np.median(f)) if len(f) else 0
    return {"dur": len(x) / sr, "words": ws, "match": difflib.SequenceMatcher(None, norm(text), norm(" ".join(a[0] for a in ws))).ratio() if text else None, "pitch": p, "melody": float((12 * np.log2(f / p)).std()) if p else 0, "phones": ph, "names": nm}
def put(b, x, sr, r): sf.write(b + ".wav", x, sr); json.dump(r, open(b + ".json", "w"), ensure_ascii=False); subprocess.run(["rclone", "copy", out, D + J.get("dest", "reads3"), "-q"])
if sh == 0:
    for c in J.get("check", []):
        subprocess.run(["rclone", "copyto", D + c + ".wav", "c.wav", "-q"]); x, sr = librosa.load("c.wav", sr=24000); r = look(x, sr, ""); json.dump(r, open(f"{out}/check_{os.path.basename(c)}.json", "w"), ensure_ascii=False); print("CHECK", [(n[3], n[4]) for n in r["names"]], flush=True)
from qwen_tts import Qwen3TTSModel
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32); pr = m.create_voice_clone_prompt(ref_audio=J["ref"], ref_text=J["ref_text"]); T = J.get("temps", [.9])
for k in range(J.get("n", 3)):
    for pid, text in J["parts"]:
        s = J.get("seed", 0) + 100 * sh + k; torch.manual_seed(s); t = time.time(); w, sr = m.generate_voice_clone(text=text, language="English", voice_clone_prompt=pr, temperature=T[sh % len(T)], max_new_tokens=300); x = np.asarray(w[0], "f4"); r = look(x, sr, text); r.update(part=pid, seed=s); put(f"{out}/{pid}_{sh}{k}", x, sr, r)
        print(pid, sh, k, "len %.1f match %.2f pitch %.0f mel %.1f %.0fs" % (r["dur"], r["match"], r["pitch"], r["melody"], time.time() - t), [(n[3], n[4]) for n in r["names"]], flush=True)
