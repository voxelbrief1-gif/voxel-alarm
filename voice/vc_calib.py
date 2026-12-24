"""Can a tool tell real American men from our voices? Real clips: LibriSpeech dev-clean (CC BY 4.0), VCTK (CC BY 4.0), CREMA-D (ODbL). Used only as a yardstick, never to copy a voice.
python vc_calib.py <ours dir: <group>/*.wav|mp3>   -> calib.json + scores in the log (ids and numbers only)"""
import sys, os, re, csv, io, glob, json, random, subprocess, tarfile, time, numpy as np, soundfile as sf, urllib.request, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vc_core as C
R = random.Random(7); X = {}; T0 = time.time(); H2 = []; say = lambda *a: print("[%4ds]" % (time.time() - T0), *a, flush=True)
def put(g, i, x):
    if len(x) > 1.4 * C.SR: X[f"{g}__{i}"] = C.tidy(x)
def libri():
    os.makedirs("ls", exist_ok=True); subprocess.run("curl -sSL --retry 3 https://www.openslr.org/resources/12/dev-clean.tar.gz | tar -xz -C ls", shell=True, check=True)
    men = [l.split("|")[0].strip() for l in open("ls/LibriSpeech/SPEAKERS.TXT") if re.match(r"\d+\s*\| M \|.*dev-clean", l)]; say("libri men", len(men))
    for s in men[:18]:
        fs = [f for f in sorted(glob.glob(f"ls/LibriSpeech/dev-clean/{s}/*/*.flac")) if 5 < sf.info(f).duration < 10]
        if fs: put("H_story", os.path.basename(fs[len(fs) // 2])[:-5], C.load(fs[len(fs) // 2])); [H2.append(C.acoustic(C.tidy(C.load(q)))) for q in fs[::max(1, len(fs) // 4)][:4]]
def vctk():
    from remotezip import RemoteZip
    with RemoteZip("https://datashare.ed.ac.uk/bitstream/handle/10283/3443/VCTK-Corpus-0.92.zip") as z:
        N = z.namelist(); inf = z.read(next(n for n in N if n.endswith("speaker-info.txt"))).decode(); men = [l.split()[0] for l in inf.splitlines()[1:] if re.match(r"\S+\s+\d+\s+M\s+American", l)]; men = [m if m.startswith("p") else "p" + m for m in men]; say("vctk american men", men)
        for s in men:
            fs = [i for i in z.infolist() if re.search(rf"/{s}_\d+_mic1\.flac$", i.filename)]; fs.sort(key=lambda i: -i.file_size); fs = fs[3:40]
            for i in R.sample(fs, min(3, len(fs))): open("v.flac", "wb").write(z.read(i)); put("H_young", os.path.basename(i.filename)[:-10], C.load("v.flac"))
def arctic():
    for s in ("bdl", "rms", "aew"):   # American men, quiet studio
        for u in (f"http://festvox.org/cmu_arctic/packed/cmu_us_{s}_arctic.tar.bz2", f"http://www.festvox.org/cmu_arctic/cmu_arctic/packed/cmu_us_{s}_arctic-0.95-release.tar.bz2"):
            if subprocess.run(f"mkdir -p ar && curl -fsSL --retry 2 -m 240 {u} | tar -xj -C ar", shell=True).returncode == 0: break
        fs = sorted(glob.glob(f"ar/cmu_us_{s}_arctic*/wav/*.wav")); say("arctic", s, len(fs)); fs = [f for f in fs if sf.info(f).duration > 3.4]
        for f in R.sample(fs, min(6, len(fs))): put("H_studio", s + "_" + os.path.basename(f)[:-4], C.load(f))
def crema():
    b = "https://raw.githubusercontent.com/CheyneyComputerScience/CREMA-D/master/"; rows = list(csv.DictReader(io.StringIO(urllib.request.urlopen(b + "VideoDemographics.csv").read().decode())))
    men = [r["ActorID"] for r in rows if r["Sex"] == "Male" and int(r["Age"]) <= 30]; R.shuffle(men); say("crema men up to 30", len(men))
    for k, a in enumerate(men[:18]):
        n = f"{a}_IEO_{['ANG', 'HAP', 'SAD', 'FEA'][k % 4]}_{['MD', 'HI'][k % 2]}"
        try: open("c.wav", "wb").write(urllib.request.urlopen("https://media.githubusercontent.com/media/CheyneyComputerScience/CREMA-D/master/AudioWAV/" + n + ".wav").read()); put("H_acted", n, C.load("c.wav"))
        except Exception as e: say("crema", n, str(e)[:60])
for f in (libri, vctk, arctic, crema):
    try: f()
    except Exception: say("FAILED", f.__name__); traceback.print_exc()
for g in sorted(os.listdir(sys.argv[1])):
    P = []
    for f in sorted(glob.glob(f"{sys.argv[1]}/{g}/*")):
        if not f.endswith((".wav", ".mp3", ".flac")): continue
        x = C.load(f); n = os.path.basename(f).rsplit(".", 1)[0]
        P += [(n, x)] if len(x) < 11 * C.SR else [(f"{n}@{a:.0f}", x[int(a * C.SR):int(b * C.SR)]) for a, b in C.chunks(x)]
    P = [p for p in P if len(p[1]) > 2.2 * C.SR]; R.shuffle(P)
    for n, x in P[:14]: put(g, n, x)
G = sorted({k.split("__")[0] for k in X}); say({g: sum(k.startswith(g + "__") for k in X) for g in G}); os.makedirs("w", exist_ok=True); os.makedirs("wn", exist_ok=True); S = {}
for k, x in X.items(): sf.write(f"w/{k}.wav", x, C.SR); S[k] = C.acoustic(x)
json.dump({"human_story_lines": H2}, open("human.json", "w")); print("HUMAN", json.dumps([{a: (round(b, 3) if isinstance(b, float) else b) for a, b in h.items()} for h in H2])); say("acoustic done")
import torch
from huggingface_hub import model_info
from transformers import AutoFeatureExtractor, AutoModelForAudioClassification as A
for nm, n in (("det", "garystafford/wav2vec2-deepfake-voice-detector"), ("det_mm", "MelodyMachine/Deepfake-audio-detection-V2"), ("det_gk", "Gustking/wav2vec2-large-xlsr-deepfake-audio-classification")):
    try:
        i = model_info(n); lic = [q for q in i.tags if q.startswith("license")]; print("MODEL", n, lic, i.sha[:8], flush=True)
        if not any(q.split(":")[1] in ("apache-2.0", "mit") for q in lic): continue
        fe, m = AutoFeatureExtractor.from_pretrained(n), A.from_pretrained(n, use_safetensors=True).eval(); lab = {k: v.lower() for k, v in m.config.id2label.items()}; ri = next((k for k, v in lab.items() if re.search("real|bona|human", v)), 0); print("LABELS", lab, "real =", ri)
        for k, x in X.items():
            for vn, y in ((nm, x), (nm + "_n40", C.noisy(x, 40)), (nm + "_n30", C.noisy(x, 30))):
                with torch.no_grad(): S[k][vn] = float(torch.softmax(m(**fe(y[:8 * C.SR], sampling_rate=C.SR, return_tensors="pt")).logits, -1)[0, ri])
        say(nm, "done")
    except Exception: traceback.print_exc()
for k in X: d = C.frames_db(X[k]); S[k]["floor"] = float(np.percentile(d, 95) - np.percentile(d, 3))
json.dump(S, open("calib.json", "w"))
for k in sorted(S): print("ROW", k, json.dumps({a: (round(b, 3) if isinstance(b, float) else b) for a, b in S[k].items()}))
