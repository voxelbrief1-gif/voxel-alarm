# Orpheus 3B (GGUF Q8, llama.cpp, CPU) line reader for a real build: work/spec_orph.json {voice, takes, groups:[{id,text,seed}]} -> work/vo/<id>.wav + <id>.json (word times).
# Two or three sentences are read in one breath (natural pauses), checked with Whisper, best take kept. Logs show ids and scores only, never the script.
# usage: PART=0/8 python orpheus_lines.py work
import sys, os, re, json, time, difflib, numpy as np, soundfile as sf, torch
from huggingface_hub import hf_hub_download
from llama_cpp import Llama
from snac import SNAC
from faster_whisper import WhisperModel
W = sys.argv[1]; S = json.load(open(f"{W}/spec_orph.json")); V = S["voice"]; OUT = f"{W}/vo"; os.makedirs(OUT, exist_ok=True)
a, b = (int(x) for x in os.environ.get("PART", "0/1").split("/"))
llm = Llama(model_path=hf_hub_download("PkmX/orpheus-3b-0.1-ft-Q8_0-GGUF", "orpheus-3b-0.1-ft-q8_0.gguf"), n_ctx=4096, n_threads=os.cpu_count(), verbose=False)
snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval(); asr = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", re.sub(r"<[a-z]+>", " ", s.lower()).replace("-", " ")).split()
def gen(text, seed, temp):
    llm.reset(); llm.set_seed(seed); cap = int(len(text.split()) / 1.9 * 84) + 200; out = []
    ids = [128259] + llm.tokenize(f"{V}: {text}".encode(), add_bos=True, special=False) + [128009, 128260]
    for tk in llm.generate(ids, temp=temp, top_p=0.95, repeat_penalty=1.1, reset=True):
        if tk == 128258 or len(out) >= cap: break
        out.append(tk)
    if 128257 in out: out = out[len(out) - out[::-1].index(128257):]
    c = [t - 128266 for t in out if t >= 128266]; c = c[: len(c) // 7 * 7]; l1, l2, l3 = [], [], []
    for i in range(len(c) // 7):
        k = c[7 * i:7 * i + 7]; l1.append(k[0]); l2 += [k[1] - 4096, k[4] - 16384]; l3 += [k[2] - 8192, k[3] - 12288, k[5] - 20480, k[6] - 24576]
    if not l1 or min(l1 + l2 + l3) < 0 or max(l1 + l2 + l3) > 4095: return None
    with torch.inference_mode(): return snac.decode([torch.tensor(x).unsqueeze(0) for x in (l1, l2, l3)]).squeeze().numpy()
for i, g in enumerate(S["groups"]):
    p = f"{OUT}/{g['id']}"
    if i % b != a or os.path.exists(p + ".wav"): continue
    best = None; t0 = time.time()
    for k in range(S.get("takes", 3)):
        x = gen(g["text"], g.get("seed", 11) + 101 * k, S.get("temp", 0.6))
        if x is None: continue
        sf.write("tmp.wav", x, 24000); ws = [w for s in asr.transcribe("tmp.wav", word_timestamps=True)[0] for w in (s.words or [])]
        want, got = norm(g["text"]), norm(" ".join(w.word for w in ws)); r = difflib.SequenceMatcher(None, want, got).ratio(); wps = len(want) / max(.3, len(x) / 24000)
        sc = r - .2 * max(0, wps - 4.0) - .2 * max(0, 1.9 - wps)
        if best is None or sc > best[0]: best = (sc, r, wps, x, ws)
        if r > .955 and 2.1 < wps < 3.9: break
    if best is None: print("FAIL", g["id"], flush=True); continue
    sc, r, wps, x, ws = best; sf.write(p + ".wav", x, 24000); json.dump([[w.word.strip(), round(w.start, 3), round(w.end, 3)] for w in ws], open(p + ".json", "w"))
    print(f"{g['id']} match {r:.2f} wps {wps:.1f} takes {k + 1} {len(x) / 24000:.1f}s in {time.time() - t0:.0f}s", flush=True)
