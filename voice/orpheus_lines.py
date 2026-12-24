"""Orpheus 3B (Canopy Labs, Apache-2.0; Llama 3.2 base) voice lines on CPU via llama.cpp Q8 GGUF. Made-up voices only
(leo/dan/zac/tara-style built-ins, no real person). Each line: whisper word check, up to 3 seeds, best kept.
  python orpheus_lines.py <jobs.json> <outdir> <voice> [shard] [nshards]
jobs.json: {"lines": [{"od": "vo_s1", "k": 0, "text": "...", "sty": "p=0.94;..."}]} -> <outdir>/<od>/l00.wav (48 kHz mono)
Also importable: Orph(voice).say(text, seed) -> float32 24 kHz numpy."""
import os, sys, re, json, time, subprocess, numpy as np
TAGS = {"laugh": "<laugh>", "laughs": "<laugh>", "chuckle": "<chuckle>", "sigh": "<sigh>", "sighs": "<sigh>", "gasp": "<gasp>", "groan": "<groan>"}
def prep(t):   # [laugh] / (laughs) style tags -> Orpheus tags; any other [tag] dropped
    t = re.sub(r"[\[(]\s*([a-z]+)\s*[\])]", lambda m: " " + TAGS.get(m.group(1).lower(), "") + " ", t)
    return " ".join(t.split())
class Orph:
    def __init__(self, voice):
        from huggingface_hub import hf_hub_download
        from llama_cpp import Llama
        from snac import SNAC
        import torch; self.torch = torch
        p = hf_hub_download("PkmX/orpheus-3b-0.1-ft-Q8_0-GGUF", "orpheus-3b-0.1-ft-q8_0.gguf")
        self.llm = Llama(model_path=p, n_ctx=4096, n_threads=os.cpu_count(), verbose=False)
        self.snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval(); self.voice = voice
    def say(self, text, seed=11, temp=0.6):
        llm = self.llm; llm.reset(); llm.set_seed(seed)
        ids = [128259] + llm.tokenize(f"{self.voice}: {prep(text)}".encode(), add_bos=True, special=False) + [128009, 128260]
        mx = int(len(text.split()) * 95 + 300); out = []
        for tk in llm.generate(ids, temp=temp, top_p=0.95, repeat_penalty=1.1, reset=True):
            if tk == 128258 or len(out) >= mx: break
            out.append(tk)
        if 128257 in out: out = out[len(out) - out[::-1].index(128257):]
        c = [t - 128266 for t in out if t >= 128266]; c = c[: len(c) // 7 * 7]
        l1, l2, l3 = [], [], []
        for i in range(len(c) // 7):
            k = c[7 * i:7 * i + 7]
            l1.append(k[0]); l2.append(k[1] - 4096); l3 += [k[2] - 8192, k[3] - 12288]; l2.append(k[4] - 16384); l3 += [k[5] - 20480, k[6] - 24576]
        if not l1 or min(l1 + l2 + l3) < 0 or max(l1 + l2 + l3) > 4095: return None
        with self.torch.inference_mode():
            return self.snac.decode([self.torch.tensor(x).unsqueeze(0) for x in (l1, l2, l3)]).squeeze().numpy().astype(np.float32)
_W = None
def words_ok(a, text):
    global _W
    from faster_whisper import WhisperModel
    import librosa
    if _W is None: _W = WhisperModel("base.en", device="cpu", compute_type="int8")
    y = librosa.resample(a, orig_sr=24000, target_sr=16000)
    heard = " ".join(s.text for s in _W.transcribe(y, language="en")[0])
    n = lambda s: re.sub(r"[^a-z0-9 ]", " ", re.sub(r"<[^>]+>|\[[^\]]+\]", " ", s.lower())).split()
    want, got = n(text), set(n(heard)); return sum(w in got for w in want) / max(1, len(want)), heard
def best_take(o, text, seeds=(11, 23, 37)):
    best = (-1, None, "")
    for s in seeds:
        a = o.say(text, s)
        if a is None or len(a) < 24000 * 0.4: continue
        a = np.trim_zeros(a, "fb")
        sc, heard = words_ok(a, text)
        if sc > best[0]: best = (sc, a, heard)
        if sc >= 0.9: break
    return best
if __name__ == "__main__":
    import soundfile as sf, imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    J, OUT, V = sys.argv[1], sys.argv[2], sys.argv[3]
    sh, ns = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
    L = json.load(open(J, encoding="utf-8"))["lines"]
    L = [j for i, j in enumerate(sorted(L, key=lambda j: (j["od"], j["k"]))) if i % ns == sh]
    o = Orph(V); t0 = time.time(); rep = []
    for j in L:
        d = os.path.join(OUT, j["od"]); os.makedirs(d, exist_ok=True); fin = os.path.join(d, "l%02d.wav" % j["k"])
        sc, a, heard = best_take(o, j["text"])
        if a is None: print("FAIL", j["od"], j["k"], flush=True); rep.append((j["od"], j["k"], 0)); continue
        sty = dict(kv.split("=", 1) for kv in j.get("sty", "").split(";") if "=" in kv)
        p = min(1.06, max(0.94, float(sty.get("p", 1) or 1)))
        raw = fin + ".raw.wav"; sf.write(raw, a, 24000)
        subprocess.run([FF, "-y", "-v", "error", "-i", raw, "-af", ("atempo=%.3f," % p if abs(p - 1) > 0.004 else "") +
                        "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150", "-ar", "48000", "-ac", "1", fin], check=True)
        os.remove(raw); rep.append((j["od"], j["k"], sc))
        print("done %s/%02d %.1fs words=%.2f (%.0fs so far)" % (j["od"], j["k"], len(a) / 24000 / p, sc, time.time() - t0), flush=True)
    json.dump(rep, open(os.path.join(OUT, "report_%d.json" % sh), "w"))
