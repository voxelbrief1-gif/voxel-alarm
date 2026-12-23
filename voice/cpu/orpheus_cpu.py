# Orpheus 3B (GGUF Q8 via llama.cpp) on CPU: one voice -> ref + hook + sad wavs. usage: orpheus_cpu.py <voice> <outdir>
import sys, os, time, numpy as np, soundfile as sf, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lines import HOOK, SAD, REFTXT
from huggingface_hub import HfApi, hf_hub_download
from llama_cpp import Llama
from snac import SNAC
V, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
api = HfApi(); path = None
for q in ["orpheus-3b-0.1-ft", "Orpheus-3b-FT"]:
    for mdl in api.list_models(search=q + " gguf", limit=40):
        try: fs = [f.rfilename for f in api.model_info(mdl.id, files_metadata=False).siblings]
        except Exception: continue
        q8 = [f for f in fs if f.lower().endswith(".gguf") and "q8_0" in f.lower()]
        if q8 and ("0.1-ft" in mdl.id.lower() or "ft" in mdl.id.lower()) and "pretrain" not in mdl.id.lower():
            try: path = hf_hub_download(mdl.id, q8[0]); print("GGUF", mdl.id, q8[0], flush=True); break
            except Exception as e: print("dl fail", mdl.id, str(e)[:100])
    if path: break
llm = Llama(model_path=path, n_ctx=4096, n_threads=os.cpu_count(), verbose=False, logits_all=False)
snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval()
def gen(name, text, seed, maxtok=2200):
    t0 = time.time(); llm.reset(); llm.set_seed(seed)
    ids = [128259] + llm.tokenize(f"{V}: {text}".encode(), add_bos=True, special=False) + [128009, 128260]
    out = []
    for tk in llm.generate(ids, temp=0.6, top_p=0.95, repeat_penalty=1.1, reset=True):
        if tk == 128258 or len(out) >= maxtok: break
        out.append(tk)
    if 128257 in out: out = out[len(out) - out[::-1].index(128257):]
    c = [t - 128266 for t in out if t >= 128266]; c = c[: len(c) // 7 * 7]
    l1, l2, l3 = [], [], []
    for i in range(len(c) // 7):
        k = c[7 * i:7 * i + 7]
        l1.append(k[0]); l2.append(k[1] - 4096); l3 += [k[2] - 8192, k[3] - 12288]; l2.append(k[4] - 16384); l3 += [k[5] - 20480, k[6] - 24576]
    if not l1 or min(l1 + l2 + l3) < 0 or max(l1 + l2 + l3) > 4095: print("BAD codes", name); return
    with torch.inference_mode(): a = snac.decode([torch.tensor(x).unsqueeze(0) for x in (l1, l2, l3)]).squeeze().numpy()
    sf.write(f"{OUT}/{name}.wav", a, 24000); print("ORPHEUS", name, "%.1fs audio in %.0fs" % (len(a) / 24000, time.time() - t0), flush=True)
gen(f"ref_orpheus_{V}", REFTXT, 7)
gen(f"orpheus_{V}_HOOK", "<gasp> " + HOOK, 11)
gen(f"orpheus_{V}_SAD", SAD.replace("gone.", "gone. <sigh>"), 11)
