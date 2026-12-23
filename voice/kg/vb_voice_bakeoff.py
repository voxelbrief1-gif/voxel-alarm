# Voice bake-off on a free Kaggle T4 (Dec 24). Stage 1 Orpheus (base env), stage 2 Chatterbox + scoring (own venv).
# Outputs /kaggle/working/*.mp3 + scores.json + summary.txt. REF_B64 (old VoxelBrief host ref, mp3) is appended at push time.
import os, sys, subprocess, json, base64, io, time
W = "/kaggle/working"; O = W + "/wav"; os.makedirs(O, exist_ok=True)
def sh(c): print("+", c[:150], flush=True); return subprocess.run(c, shell=True)
HOOK = "Wait... GTA 6 just did WHAT? Nobody saw this coming. And honestly? It changes everything."
SAD = "And just like that, the studio behind our childhood games was gone. Three hundred people... one email."
REFTXT = ("Okay, so here's the thing nobody tells you. You grind for hours, you finally get the car you wanted, and then... "
          "boom. Gone. Honestly? I laughed. But then I figured out why it happens, and it's actually kind of genius.")
json.dump({"HOOK": HOOK, "SAD": SAD, "REF": REFTXT}, open(W + "/lines.json", "w"))
t0 = time.time()
# ---------- stage 1: Orpheus ----------
sh("pip -q install snac soundfile")
import torch, numpy as np, soundfile as sf
from transformers import AutoTokenizer, AutoModelForCausalLM
from snac import SNAC
tok = m = None
for r in ["canopylabs/orpheus-3b-0.1-ft", "unsloth/orpheus-3b-0.1-ft"]:
    try:
        tok = AutoTokenizer.from_pretrained(r); m = AutoModelForCausalLM.from_pretrained(r, torch_dtype=torch.float16).cuda(); print("ORPHEUS REPO", r); break
    except Exception as e: print("ORPHEUS repo failed", r, str(e)[:200])
snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval().cuda()
def orph(name, voice, text, seed):
    torch.manual_seed(seed)
    ids = tok(f"{voice}: {text}", return_tensors="pt").input_ids
    ids = torch.cat([torch.tensor([[128259]]), ids, torch.tensor([[128009, 128260]])], 1).cuda()
    g = m.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=2400, do_sample=True, temperature=0.6,
                   top_p=0.95, repetition_penalty=1.1, eos_token_id=128258)[0]
    pos = (g == 128257).nonzero(); c = g[pos[-1].item() + 1:] if len(pos) else g
    c = c[c != 128258]; c = [t - 128266 for t in c[: len(c) // 7 * 7].tolist()]
    l1, l2, l3 = [], [], []
    for i in range(len(c) // 7):
        k = c[7 * i:7 * i + 7]
        l1.append(k[0]); l2.append(k[1] - 4096); l3 += [k[2] - 8192, k[3] - 12288]; l2.append(k[4] - 16384); l3 += [k[5] - 20480, k[6] - 24576]
    codes = [torch.tensor(x).unsqueeze(0).cuda() for x in (l1, l2, l3)]
    with torch.inference_mode(): a = snac.decode(codes).squeeze().float().cpu().numpy()
    sf.write(f"{O}/{name}.wav", a, 24000); print("ORPHEUS", name, round(len(a) / 24000, 1), "s", flush=True)
if m is not None:
    for v in ["leo", "dan", "zac"]:
        orph(f"ref_orpheus_{v}", v, REFTXT, 7)
        for ln, t in [("HOOK", "<gasp> " + HOOK), ("SAD", SAD.replace("gone.", "gone. <sigh>"))]:
            for s in (11, 22): orph(f"orpheus_{v}_{ln}_s{s}", v, t, s)
    del m; torch.cuda.empty_cache()
print("STAGE1 %.1f min" % ((time.time() - t0) / 60), flush=True)
# ---------- stage 2: Chatterbox (own venv) ----------
if "REF_B64" in globals() and REF_B64:
    open(W + "/host.mp3", "wb").write(base64.b64decode(REF_B64)); sh(f"ffmpeg -v error -y -i {W}/host.mp3 -ar 24000 -ac 1 {O}/voxelbrief_host_ref.wav")
sh("python -m venv /kaggle/cb && /kaggle/cb/bin/pip -q install chatterbox-tts==0.1.7 torch==2.6.0 torchaudio==2.6.0 transformers==5.2.0 'numpy<2' 'setuptools<81' librosa 'kokoro>=0.9.4' soundfile faster-whisper")
open(W + "/cb.py", "w").write(r'''
import os, json, io, re, torch, numpy as np, soundfile as sf, librosa
from huggingface_hub import snapshot_download
from chatterbox.tts_turbo import ChatterboxTurboTTS
from chatterbox.tts import ChatterboxTTS
W = "/kaggle/working"; O = W + "/wav"; L = json.load(open(W + "/lines.json"))
HOOK, SAD = L["HOOK"], L["SAD"]
try:
    from kokoro import KPipeline
    a = np.concatenate([au for _, _, au in KPipeline(lang_code="a")("You know what's crazy? Most people never even notice this. I spent hours testing it, and honestly, the result surprised me. So here's the thing: it works every single time, and it takes ten seconds.", voice="am_puck")])
    sf.write(O + "/kokoro_puck.wav", a, 24000)
except Exception as e: print("KOKORO failed", e)
T = ChatterboxTurboTTS.from_local(snapshot_download("ResembleAI/chatterbox-turbo", token=False), device="cuda")
C = ChatterboxTTS.from_local(snapshot_download("ResembleAI/chatterbox", token=False), device="cuda")
def gen(name, kind, ref, text, ex=0.5, cfg=0.5):
    p = O + "/" + ref + ".wav"
    if not os.path.exists(p): print("SKIP", name); return
    torch.manual_seed(11)
    if kind == "turbo": w, sr = T.generate(text, audio_prompt_path=p, norm_loudness=False, temperature=0.8), T.sr
    else: w, sr = C.generate(text, audio_prompt_path=p, exaggeration=ex, cfg_weight=cfg, temperature=0.8), C.sr
    sf.write(O + "/" + name + ".wav", w.squeeze().cpu().numpy(), sr); print("CB", name, flush=True)
for v in ["leo", "dan", "zac"]:
    r = "ref_orpheus_" + v
    gen("cbturbo_%s_HOOK" % v, "turbo", r, "[gasp] " + HOOK); gen("cbturbo_%s_SAD" % v, "turbo", r, SAD.replace("gone.", "gone. [sigh]"))
    gen("cbexpr_%s_HOOK" % v, "orig", r, HOOK, 0.8, 0.3); gen("cbexpr_%s_SAD" % v, "orig", r, SAD, 0.45, 0.5)
for r, nm in [("voxelbrief_host_ref", "OLD_voxelbrief"), ("kokoro_puck", "OLD_playnox")]:
    gen(nm + "_HOOK", "turbo", r, "[gasp] " + HOOK); gen(nm + "_SAD", "turbo", r, SAD.replace("gone.", "gone. [sigh]"))
del T, C; torch.cuda.empty_cache()
from faster_whisper import WhisperModel
mos = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True)
try:
    wm = WhisperModel("small.en", device="cuda", compute_type="float16"); list(wm.transcribe(np.zeros(16000, dtype=np.float32))[0])
except Exception as e:
    print("whisper cuda failed, cpu", str(e)[:120]); wm = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()
res = {}
for f in sorted(os.listdir(O)):
    if not f.endswith(".wav") or f in ("voxelbrief_host_ref.wav", "kokoro_puck.wav"): continue
    k = f[:-4]; y, _ = librosa.load(O + "/" + f, sr=16000)
    s = float(mos(torch.tensor(y).unsqueeze(0), 16000).item())
    heard = " ".join(x.text for x in wm.transcribe(y, language="en")[0]).strip()
    want = norm(L["REF"] if k.startswith("ref_") else HOOK if "HOOK" in k else SAD); got = set(norm(heard))
    # pitch spread (semitones) = how much the voice moves (flat = robotic)
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=300, sr=16000); f0 = f0[~np.isnan(f0)]
    st = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) > 10 else 0
    res[k] = {"mos": round(s, 2), "words": round(sum(w in got for w in want) / max(1, len(want)), 2), "pitch_st": round(st, 1),
              "sec": round(len(y) / 16000, 1), "heard": heard}
json.dump(res, open(W + "/scores.json", "w"), indent=1)
with open(W + "/summary.txt", "w") as fo:
    for k in sorted(res, key=lambda k: -res[k]["mos"]):
        r = res[k]; fo.write("SCORE %.2f words %.2f pitch %.1f %.1fs %s\n" % (r["mos"], r["words"], r["pitch_st"], r["sec"], k))
print(open(W + "/summary.txt").read())
''')
sh("/kaggle/cb/bin/python -W ignore " + W + "/cb.py")
for f in os.listdir(O):
    sh(f"ffmpeg -v error -y -i {O}/{f} -af loudnorm=I=-16:TP=-1.5 -b:a 128k {W}/{f[:-4]}.mp3")
sh(f"rm -rf {O} /kaggle/cb {W}/host.mp3")
print("TOTAL %.1f min" % ((time.time() - t0) / 60))
