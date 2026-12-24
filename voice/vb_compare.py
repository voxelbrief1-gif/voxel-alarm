"""VoxelBrief voice compare on REAL day lines. render: Chatterbox emotion model (what the voice cells run, mode B) with one
reference, per-line e/c/t/p from vo_jobs, best of 2 takes by whisper words; joins the first N lines of one od into one mp3.
  python vb_compare.py render <vo_jobs.json> <ref.wav> <name> <outdir> [od] [N]
  python vb_compare.py join <dir with lXX.wav> <name> <outdir> [N]
  python vb_compare.py judge <dir with *.mp3>      (free Gemini, all takes in one call, 3 shuffled rounds; scores only)"""
import os, sys, re, json, glob, random, subprocess, base64, time, urllib.request, numpy as np
def join(wavs, out):
    import soundfile as sf, librosa
    parts = []
    for w in wavs:
        x, sr = librosa.load(w, sr=24000); parts += [x, np.zeros(int(24000 * 0.25), dtype=np.float32)]
    sf.write(out + ".wav", np.concatenate(parts), 24000)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".wav", "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "96k", out + ".mp3"], check=True); os.remove(out + ".wav")
if sys.argv[1] == "render":
    import torch, soundfile as sf, librosa
    from huggingface_hub import snapshot_download
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    J, REF, NM, OUT = sys.argv[2:6]; OD = sys.argv[6] if len(sys.argv) > 6 else "vo_long"; N = int(sys.argv[7]) if len(sys.argv) > 7 else 10
    torch.set_num_threads(os.cpu_count()); os.makedirs(OUT + "/" + NM, exist_ok=True)
    L = sorted([j for j in json.load(open(J, encoding="utf-8"))["lines"] if j["od"] == OD], key=lambda j: j["k"])[:N]
    m = ChatterboxTTS.from_local(snapshot_download("ResembleAI/chatterbox", token=False), device="cpu")
    wm = WhisperModel("base.en", device="cpu", compute_type="int8")
    nz = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower()).split(); ws = []
    for j in L:
        sty = {"t": 0.8, "p": 1.0, "e": 0.5, "c": 0.5}
        for kv in j.get("sty", "").split(";"):
            if "=" in kv:
                k, v = kv.split("=", 1)
                try: sty[k.strip()] = float(v)
                except ValueError: pass
        txt = " ".join(re.sub(r"\[[^\]]*\]", " ", j["text"]).split()); best = (-1, None)
        for seed in (1234, 77):
            torch.manual_seed(seed)
            w = m.generate(txt, audio_prompt_path=REF, exaggeration=min(0.9, max(0.25, sty["e"])), cfg_weight=min(0.8, max(0.2, sty["c"])),
                           temperature=min(0.95, max(0.6, sty["t"]))).squeeze().numpy()
            y = librosa.resample(w, orig_sr=m.sr, target_sr=16000); heard = " ".join(s.text for s in wm.transcribe(y, language="en")[0])
            sc = sum(x in set(nz(heard)) for x in nz(txt)) / max(1, len(nz(txt)))
            if sc > best[0]: best = (sc, w)
            if sc >= 0.92: break
        p = "%s/%s/l%02d.wav" % (OUT, NM, j["k"]); sf.write(p + ".r.wav", best[1], m.sr)
        pp = min(1.06, max(0.94, sty["p"]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p + ".r.wav", "-af", ("atempo=%.3f," % pp if abs(pp - 1) > .004 else "") + "highpass=f=70", p], check=True); os.remove(p + ".r.wav")
        ws.append(p); print("done", NM, j["k"], "words %.2f" % best[0], flush=True)
    join(ws, OUT + "/" + NM)
elif sys.argv[1] == "join":
    D, NM, OUT = sys.argv[2:5]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    join(sorted(glob.glob(D + "/l*.wav"))[:N], OUT + "/" + NM)
else:
    D = sys.argv[2]; K = os.environ["GEMINI_API_KEY"].strip(); H = {"x-goog-api-key": K, "Content-Type": "application/json"}
    API = "https://generativelanguage.googleapis.com/v1beta/models"
    ml = [x["name"].split("/")[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + "?pageSize=200", headers=H), timeout=60)).get("models", []) if "generateContent" in x.get("supportedGenerationMethods", [])]
    ver = lambda n: float((re.findall(r"gemini-(\d+(?:\.\d+)?)", n) or [0])[0])
    ml = sorted([n for n in ml if n.startswith("gemini") and not re.search("tts|image|embed|live|audio|exp|thinking|nano|lite|customtools", n)], key=lambda n: ("flash" in n, ver(n), "preview" not in n), reverse=True)[:6]; print("MODELS", ml, flush=True)
    clips = {os.path.basename(f)[:-4]: f for f in sorted(glob.glob(D + "/*.mp3"))}
    P = ("You hire voice actors. You hear %d takes of the same script by different male narrators for a YouTube gaming story/news channel. Judge the voice only. "
         "Would a normal viewer believe a real person recorded it? Listen for flat or repeating melody, buzz/metallic sound, missing breaths, slurred or cut words, wrong emphasis, "
         "wrong emotion, odd pauses, too slow or too fast. Answer ONLY JSON: {\"takes\":[{\"take\":1,\"human\":1-10,\"emotion\":1-10,\"energy\":1-10,\"glitches\":\"short\"}],\"best\":take number,\"why\":\"short\"}")
    tot = {n: [] for n in clips}; bestc = {n: 0 for n in clips}
    for seed in (1, 2, 3):
        o = list(clips); random.Random(seed).shuffle(o); pt = [{"text": P % len(o)}]
        for i, n in enumerate(o): pt += [{"text": "Take %d:" % (i + 1)}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(clips[n], "rb").read()).decode()}}]
        for mm in ml:
            try:
                r = urllib.request.Request("%s/%s:generateContent" % (API, mm), data=json.dumps({"contents": [{"parts": pt}], "generationConfig": {"temperature": .2, "response_mime_type": "application/json"}}).encode(), headers=H)
                j = json.loads(json.load(urllib.request.urlopen(r, timeout=180))["candidates"][0]["content"]["parts"][0]["text"])
                for t in j["takes"]:
                    n = o[int(t["take"]) - 1]; tot[n].append((t["human"], t["emotion"], t["energy"])); print(mm, n, t["human"], t["emotion"], t["energy"], str(t.get("glitches"))[:140])
                bestc[o[int(j["best"]) - 1]] += 1; print("BEST", o[int(j["best"]) - 1], str(j.get("why"))[:200], flush=True); break
            except Exception as e: print("ERR", mm, str(e)[:100], flush=True); time.sleep(5)
    for n, t in tot.items(): print("TOTAL", n, "human/emotion/energy", np.round(np.mean(t, 0), 1).tolist() if t else "none", "best in", bestc[n], "rounds")
