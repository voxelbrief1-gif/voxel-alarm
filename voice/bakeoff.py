"""Voice bake-off (Dec 24): free, commercial-OK male voices, same 2 lines (excited hook + calm/sad) each.
Engines: Orpheus 3B (Apache-2.0 code, Llama 3.2 base; built-in made-up voices leo/dan/zac, emotion tags),
Chatterbox original (MIT, exaggeration control) and Chatterbox Turbo (MIT, current pipeline) cloned from an
Orpheus-made reference (no real person's voice). Baselines: current VoxelBrief host ref + Playnox Kokoro puck ref.
Each clip scored: UTMOS naturalness (1-5) + whisper word match. Run: modal run voice/bakeoff.py --refdir refs"""
import os, io, json, modal
app = modal.App("vb-voice-bakeoff")
HOOK = "Wait... GTA 6 just did WHAT? Nobody saw this coming. And honestly? It changes everything."
SAD = "And just like that, the studio behind our childhood games was gone. Three hundred people... one email."
REFTXT = ("Okay, so here's the thing nobody tells you. You grind for hours, you finally get the car you wanted, and then... "
          "boom. Gone. Honestly? I laughed. But then I figured out why it happens, and it's actually kind of genius.")
o_img = (modal.Image.debian_slim(python_version="3.11")
         .pip_install("torch==2.6.0", "transformers==4.51.3", "accelerate", "snac", "soundfile", "numpy<2", "huggingface_hub"))
c_img = (modal.Image.debian_slim(python_version="3.11").apt_install("ffmpeg", "espeak-ng", "git")
         .pip_install("chatterbox-tts==0.1.7", "torch==2.6.0", "torchaudio==2.6.0", "transformers==5.2.0", "numpy<2",
                      "setuptools<81", "librosa", "kokoro>=0.9.4", "soundfile", "faster-whisper"))

def _wav(a, sr):
    import soundfile as sf
    b = io.BytesIO(); sf.write(b, a, sr, format="WAV"); return b.getvalue()

@app.function(gpu="A10G", image=o_img, timeout=1800)
def orpheus(jobs):
    import torch, numpy as np
    from transformers import AutoTokenizer, AutoModelForCausalLM
    from snac import SNAC
    repo = None
    for r in ["canopylabs/orpheus-3b-0.1-ft", "unsloth/orpheus-3b-0.1-ft"]:
        try:
            tok = AutoTokenizer.from_pretrained(r); m = AutoModelForCausalLM.from_pretrained(r, torch_dtype=torch.bfloat16).cuda(); repo = r; break
        except Exception as e: print("ORPHEUS repo failed", r, str(e)[:150])
    snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval().cuda()
    out = {"_repo": repo.encode()}
    for name, voice, text, seed in jobs:
        torch.manual_seed(seed)
        ids = tok(f"{voice}: {text}", return_tensors="pt").input_ids
        ids = torch.cat([torch.tensor([[128259]]), ids, torch.tensor([[128009, 128260]])], 1).cuda()
        g = m.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=2400, do_sample=True, temperature=0.6,
                       top_p=0.95, repetition_penalty=1.1, eos_token_id=128258)[0]
        pos = (g == 128257).nonzero()
        c = g[pos[-1].item() + 1:] if len(pos) else g
        c = c[c != 128258]; c = c[: len(c) // 7 * 7].tolist(); c = [t - 128266 for t in c]
        l1, l2, l3 = [], [], []
        for i in range(len(c) // 7):
            k = c[7 * i:7 * i + 7]
            l1.append(k[0]); l2.append(k[1] - 4096); l3 += [k[2] - 2 * 4096, k[3] - 3 * 4096]
            l2.append(k[4] - 4 * 4096); l3 += [k[5] - 5 * 4096, k[6] - 6 * 4096]
        codes = [torch.tensor(x).unsqueeze(0).cuda() for x in (l1, l2, l3)]
        with torch.inference_mode(): a = snac.decode(codes).squeeze().float().cpu().numpy()
        out[name] = _wav(a, 24000); print("ORPHEUS", name, round(len(a) / 24000, 1), "s", flush=True)
    return out

@app.function(gpu="A10G", image=c_img, timeout=2400)
def chatter(refs, jobs):
    import torch, torchaudio, numpy as np, soundfile as sf, tempfile
    from huggingface_hub import snapshot_download
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    from chatterbox.tts import ChatterboxTTS
    from kokoro import KPipeline
    d = tempfile.mkdtemp(); rp = {}
    for k, b in refs.items(): rp[k] = f"{d}/{k}.wav"; open(rp[k], "wb").write(b)
    a = np.concatenate([au for _, _, au in KPipeline(lang_code="a")(
        "You know what's crazy? Most people never even notice this. I spent hours testing it, and honestly, "
        "the result surprised me. So here's the thing: it works every single time, and it takes ten seconds.", voice="am_puck")])
    rp["kokoro_puck"] = f"{d}/kokoro_puck.wav"; sf.write(rp["kokoro_puck"], a, 24000)
    T = ChatterboxTurboTTS.from_local(snapshot_download("ResembleAI/chatterbox-turbo", token=False), device="cuda")
    O = ChatterboxTTS.from_local(snapshot_download("ResembleAI/chatterbox", token=False), device="cuda")
    out = {}
    for name, kind, ref, text, ex, cfg, seed in jobs:
        if ref not in rp: print("SKIP no ref", name); continue
        torch.manual_seed(seed)
        if kind == "turbo": w, sr = T.generate(text, audio_prompt_path=rp[ref], norm_loudness=False, temperature=0.8), T.sr
        else: w, sr = O.generate(text, audio_prompt_path=rp[ref], exaggeration=ex, cfg_weight=cfg, temperature=0.8), O.sr
        out[name] = _wav(w.squeeze().cpu().numpy(), sr); print("CB", name, flush=True)
    return out

@app.function(gpu="A10G", image=c_img, timeout=1200)
def score(clips, texts):
    import torch, librosa, re, numpy as np
    from faster_whisper import WhisperModel
    mos = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True)
    wm = WhisperModel("small.en", device="cuda", compute_type="float16")
    norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", re.sub(r"<[^>]+>|\[[^\]]+\]", " ", s.lower())).split()
    res = {}
    for k, b in clips.items():
        y, _ = librosa.load(io.BytesIO(b), sr=16000)
        m = float(mos(torch.tensor(y).unsqueeze(0), 16000).item())
        heard = " ".join(s.text for s in wm.transcribe(y, language="en")[0])
        want = norm(texts[k]); got = set(norm(heard))
        acc = sum(w in got for w in want) / max(1, len(want))
        res[k] = {"mos": round(m, 2), "words": round(acc, 2), "sec": round(len(y) / 16000, 1), "heard": heard.strip()}
    return res

@app.local_entrypoint()
def main(refdir: str = "refs", outdir: str = "out"):
    os.makedirs(outdir, exist_ok=True)
    tag = {"HOOK": ("<gasp> " + HOOK, "[gasp] " + HOOK, HOOK), "SAD": (SAD.replace("gone.", "gone. <sigh>"),
           SAD.replace("gone.", "gone. [sigh]"), SAD)}
    oj = []
    for v in ["leo", "dan", "zac"]:
        oj.append((f"ref_orpheus_{v}", v, REFTXT, 7))
        for ln, (ot, _, _) in tag.items():
            for s in (11, 22): oj.append((f"orpheus_{v}_{ln}_s{s}", v, ot, s))
    o = orpheus.remote(oj); print("ORPHEUS REPO", o.pop("_repo").decode())
    refs = {k: v for k, v in o.items() if k.startswith("ref_")}
    for f in os.listdir(refdir): refs[f[:-4]] = open(os.path.join(refdir, f), "rb").read()
    cj = []
    for r in ["ref_orpheus_leo", "ref_orpheus_dan", "ref_orpheus_zac"]:
        v = r.split("_")[-1]
        cj += [(f"cbturbo_{v}_HOOK", "turbo", r, tag["HOOK"][1], 0, 0, 11), (f"cbturbo_{v}_SAD", "turbo", r, tag["SAD"][1], 0, 0, 11),
               (f"cbexpr_{v}_HOOK", "orig", r, HOOK, 0.8, 0.3, 11), (f"cbexpr_{v}_SAD", "orig", r, SAD, 0.45, 0.5, 11)]
    for r, nm in [("voxelbrief_host_ref", "OLD_voxelbrief"), ("kokoro_puck", "OLD_playnox")]:
        cj += [(f"{nm}_HOOK", "turbo", r, tag["HOOK"][1], 0, 0, 11), (f"{nm}_SAD", "turbo", r, tag["SAD"][1], 0, 0, 11)]
    c = chatter.remote(refs, cj)
    allc = {**{k: v for k, v in o.items()}, **c}
    texts = {k: (REFTXT if k.startswith("ref_") else HOOK if "HOOK" in k else SAD) for k in allc}
    sc = score.remote(allc, texts)
    for k, b in allc.items(): open(os.path.join(outdir, k + ".wav"), "wb").write(b)
    json.dump(sc, open(os.path.join(outdir, "scores.json"), "w"), indent=1)
    for k in sorted(sc, key=lambda k: -sc[k]["mos"]): print(f"SCORE {sc[k]['mos']:.2f} words {sc[k]['words']:.2f} {sc[k]['sec']}s {k}")
