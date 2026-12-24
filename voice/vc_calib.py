"""Can a tool tell real American men from our voices? Real clips: LibriSpeech dev-clean (CC BY 4.0), VCTK (CC BY 4.0), CREMA-D (ODbL). Used only as a yardstick, never to copy a voice.
python vc_calib.py <ours dir: <group>/*.wav|mp3>   -> calib.json + scores in the log (ids and numbers only)"""
import sys, os, re, csv, io, glob, json, random, subprocess, tarfile, time, numpy as np, soundfile as sf, urllib.request, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vc_core as C
R = random.Random(7); X = {}; T0 = time.time(); say = lambda *a: print("[%4ds]" % (time.time() - T0), *a, flush=True)
def put(g, i, x):
    if len(x) > 1.4 * C.SR: X[f"{g}__{i}"] = C.tidy(x)
def libri():
    os.makedirs("ls", exist_ok=True); subprocess.run("curl -sSL --retry 3 https://www.openslr.org/resources/12/dev-clean.tar.gz | tar -xz -C ls", shell=True, check=True)
    men = [l.split("|")[0].strip() for l in open("ls/LibriSpeech/SPEAKERS.TXT") if re.match(r"\d+\s*\| M \|.*dev-clean", l)]; say("libri men", len(men))
    for s in men[:18]:
        fs = [f for f in sorted(glob.glob(f"ls/LibriSpeech/dev-clean/{s}/*/*.flac")) if 5 < sf.info(f).duration < 10]
        if fs: put("H_story", os.path.basename(R.choice(fs))[:-5], C.load(fs[len(fs) // 2]))
def vctk():
    from remotezip import RemoteZip
    with RemoteZip("https://huggingface.co/datasets/CSTR-Edinburgh/vctk/resolve/main/VCTK-Corpus-0.92.zip") as z:
        N = z.namelist(); inf = z.read(next(n for n in N if n.endswith("speaker-info.txt"))).decode(); men = [l.split()[0] for l in inf.splitlines()[1:] if re.match(r"\S+\s+\d+\s+M\s+American", l)]; men = [m if m.startswith("p") else "p" + m for m in men]; say("vctk american men", men)
        for s in men:
            fs = [i for i in z.infolist() if re.search(rf"/{s}_\d+_mic1\.flac$", i.filename)]; fs.sort(key=lambda i: -i.file_size); fs = fs[3:40]
            for i in R.sample(fs, min(3, len(fs))): open("v.flac", "wb").write(z.read(i)); put("H_young", os.path.basename(i.filename)[:-10], C.load("v.flac"))
def crema():
    b = "https://raw.githubusercontent.com/CheyneyComputerScience/CREMA-D/master/"; rows = list(csv.DictReader(io.StringIO(urllib.request.urlopen(b + "VideoDemographics.csv").read().decode())))
    men = [r["ActorID"] for r in rows if r["Sex"] == "Male" and int(r["Age"]) <= 30]; R.shuffle(men); say("crema men up to 30", len(men))
    for k, a in enumerate(men[:18]):
        n = f"{a}_IEO_{['ANG', 'HAP', 'SAD', 'FEA'][k % 4]}_{['MD', 'HI'][k % 2]}"
        try: open("c.wav", "wb").write(urllib.request.urlopen("https://media.githubusercontent.com/media/CheyneyComputerScience/CREMA-D/master/AudioWAV/" + n + ".wav").read()); put("H_acted", n, C.load("c.wav"))
        except Exception as e: say("crema", n, str(e)[:60])
for f in (libri, vctk, crema):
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
say("acoustic done"); sub = set()
def save(): json.dump(S, open("calib.json", "w"))
def gem():
    import vc_gem; ks = [k for k in X if S[k]["dur"] >= 2]; pick = []
    for g in G: pick += [k for k in ks if k.startswith(g + "__")][:6 if g.startswith("H_") else 4]
    for k, v in vc_gem.judge({k: f"w/{k}.wav" for k in pick}, 2).items(): S[k]["gem"] = v
import threading; t = threading.Thread(target=lambda: gem() if os.environ.get("GEMINI_API_KEY") else None); t.start()
try:
    for k, x in X.items(): S[k]["det"] = C.detector(x); S[k]["det_noise"] = C.detector(C.noisy(x))
    say("detector done")
except Exception: traceback.print_exc()
save()
try:
    for k, v in C.utmos("w").items(): S[k]["utmos"] = v
    say("utmos 1"); save()
    for g in G:
        for k in [k for k in X if k.startswith(g + "__")][:5]: sub.add(k); sf.write(f"wn/{k}.wav", C.noisy(X[k]), C.SR); os.makedirs("w2", exist_ok=True); sf.write(f"w2/{k}.wav", X[k], C.SR)
    for k, v in C.utmos("w2").items(): S[k]["utmos_again"] = v
    for k, v in C.utmos("wn").items(): S[k]["utmos_noise"] = v
    say("utmos 2")
except Exception: traceback.print_exc()
t.join(600); save()
for k in sorted(S): print("ROW", k, json.dumps({a: (round(b, 3) if isinstance(b, float) else b) for a, b in S[k].items()}))
