"""EAR: hears a finished voice track and lists the weak spots. python ear.py IN_DIR OUT_DIR
IN_DIR: job.json {"lines":[{"id","t0","t1","text","who","feel"}]}, mix.mp3 (what the viewer hears), voice.flac (voices only), bed.mp3 (optional: music+room+sounds without voice),
        calib/ (optional: good_*.flac bad_*.flac pairs with the same name, happy_*.flac sad_*.flac) = proves on known lines that a score can hear at all
Checks: words (whisper on the MIX) | natural (UTMOSv2, MIT) | feeling (emotion2vec+ large, FunASR model licence, name kept) | level, gaps, bed over a word, clicks (measured) | two passes of a free A.I. that hears (Gemini)
OUT: report.json + SPOTS.md. The log holds ids and numbers only, never script words."""
import sys, os, json, re, glob, subprocess, base64, time, urllib.request, collections, traceback, numpy as np
I, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); J = json.load(open(I + "/job.json")); LN = J["lines"]; SR = 24000; REP = {l["id"]: dict(l) for l in LN}; SKIP = os.environ.get("SKIP", "").split(",")
def rd(p, sr=SR): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p] + (["-af", "pan=mono|c0=c0"] if "bed" in p or "mix" in p else []) + ["-f", "f32le", "-ac", "1", "-ar", str(sr), "pipe:1"], capture_output=True, check=True).stdout, "<f4").copy()
def wr(p, x, sr): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-i", "pipe:0", p], input=x.astype("<f4").tobytes(), check=True)
def spot(i, kind, sev, why, src): REP[i].setdefault("spots", []).append(dict(kind=kind, sev=sev, why=why, src=src))
db = lambda v: 20 * np.log10(max(1e-9, v)); rms = lambda x: float(np.sqrt(np.mean(x ** 2))) if len(x) else 0
T0 = time.time(); say = lambda *a: print("[%4d s]" % (time.time() - T0), *a, flush=True)
V = rd(I + "/voice.flac") if os.path.exists(I + "/voice.flac") else np.zeros(SR, "f4"); cut = lambda x, a, b, sr=SR: x[int(max(0, a) * sr):int(b * sr)]
def measured():
    B = rd(I + "/bed.mp3") if os.path.exists(I + "/bed.mp3") else None; w = int(.02 * SR); prev = None
    for l in LN:
        x = cut(V, l["t0"], l["t1"]); n = len(x) // w
        if n < 5: continue
        e = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1)); on = e > e.max() * .1; r = REP[l["id"]]; r["level"] = round(db(np.sqrt((e[on] ** 2).mean())), 1); pk = e.max()
        if db(np.abs(x[:int(.004 * SR)]).max()) > db(pk) - 10: spot(l["id"], "cut-start", 2, "starts at full level", "measured")
        if db(np.abs(x[-int(.004 * SR):]).max()) > db(pk) - 14: spot(l["id"], "cut-end", 2, "ends while the voice still sounds", "measured")
        d = np.abs(np.diff(x, 2)); k = int(d.argmax()); loc = np.sqrt((d[max(0, k - 480):k + 480] ** 2).mean()); a = float(d[k])
        if a > .30 and a > 14 * loc: spot(l["id"], "click", 2, "jump in the wave at %.2f s" % (l["t0"] + k / SR), "measured")
        g = 0; best = (0, 0)
        for j, q in enumerate(on):
            g = 0 if q else g + 1
            if g > best[0]: best = (g, j)
        r["pause"] = round(best[0] * .02, 2)
        if r["pause"] > 1.3: spot(l["id"], "pause", 1, "%.1f s of silence inside, up to %.1f s" % (r["pause"], l["t0"] + best[1] * .02), "measured")
        if B is not None:
            b = cut(B, l["t0"], l["t1"]); b = b[:n * w]; m = min(n, len(b) // w); eb = np.sqrt((b[:m * w].reshape(m, w) ** 2).mean(1)); s_ = 12; lo = [db(np.sqrt((e[i:i + s_] ** 2).mean())) - db(np.sqrt((eb[i:i + s_] ** 2).mean())) for i in range(0, m - s_, 4) if on[i:i + s_].mean() > .8]
            if lo: r["bed_gap"] = round(float(min(lo)), 1); (r["bed_gap"] < 7) and spot(l["id"], "covered", 2, "music or a sound only %.1f dB under the voice" % r["bed_gap"], "measured")
        if prev and prev["who"] == l["who"] and abs(r["level"] - REP[prev["id"]]["level"]) > 3 and l["t0"] - prev["t1"] < 1.5: spot(l["id"], "level", 1, "%+.1f dB against the line before" % (r["level"] - REP[prev["id"]]["level"]), "measured")
        if prev:
            g = l["t0"] - prev["t1"]; r["gap"] = round(g, 2); (g < .12) and spot(l["id"], "gap", 1, "only %.2f s after the line before" % g, "measured")
        prev = l
NUM = {"6:52": "six fifty two"}
def norm(s):
    s = s.lower().replace("’", "'").replace("ps 5", "ps5").replace("ps 4", "ps4"); s = re.sub(r"(\d),(\d)", r"\1\2", s)
    one = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); ten = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
    two = lambda n: [one[n]] if n < 20 else [ten[n // 10]] + ([one[n % 10]] if n % 10 else [])
    def num(m):
        n = m.group(0); v = int(n)
        if len(n) == 3 or len(n) == 4 and v % 1000: h = n[:-2]; r = int(n[-2:]); return " ".join([""] + two(int(h)) + (two(r) if r > 9 else ["oh"] * (r > 0) + two(r) if r else ["hundred"]) + [""])
        return " " + " ".join(two(v)) + " " if v < 100 else " " + n + " "
    s = re.sub(r"(?<![a-z])\d+", num, re.sub(r"[:$]", "", s)); s = re.sub(r"[^a-z0-9' ]+", " ", s).replace("'", ""); return s.split()
def words():
    from faster_whisper import WhisperModel; import difflib; m = WhisperModel("large-v3-turbo", compute_type="int8", cpu_threads=4); mix = I + "/mix.mp3"; M = rd(mix, 16000); bad = 0
    for l in LN:
        if not re.search("[a-z]{3}", l["text"].lower()) or l.get("sound"): continue
        h = []
        for p in (.25, .05):
            seg, _ = m.transcribe(cut(M, l["t0"] - p, l["t1"] + p, 16000), language="en", beam_size=5, condition_on_previous_text=False); h.append(" ".join(s.text for s in seg))
        a = norm(l["text"]); best = None
        for t in h:
            b = norm(t); d = [(o, " ".join(a[i:j]), " ".join(b[k:q])) for o, i, j, k, q in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o != "equal" and "".join(a[i:j]) != "".join(b[k:q])]
            if best is None or len(d) < len(best[1]): best = (t, d)
        REP[l["id"]]["heard"] = best[0].strip()
        if best[1]: bad += 1; spot(l["id"], "words", 2, "; ".join("%s: '%s' heard as '%s'" % x for x in best[1])[:200], "whisper")
    say("words: lines that differ", bad, "of", len(LN))
def background():
    "scene by scene: how calm is what lies under the voice (rule in BUILD_START_KIT.md, MUSIC UNDER THE VOICE)"
    M = rd(I + "/mix.mp3", 32000); B = rd(I + "/bed.mp3", 32000) if os.path.exists(I + "/bed.mp3") else None; W = 2048; f = np.fft.rfftfreq(W, 1 / 32000); out = {}
    for name, a, b in J.get("scenes", [["all", 0, len(M) / 32000]]):
        x = cut(M, a, b, 32000); r = 20 * np.log10(np.sqrt((x[:len(x) // 3200 * 3200].reshape(-1, 3200) ** 2).mean(1)) + 1e-9); S = np.abs(np.fft.rfft(x[:len(x) // W * W].reshape(-1, W) * np.hanning(W))) ** 2; e = S.sum(1); Q = S[e <= np.percentile(e, 15)].mean(0); h = 10 * np.log10(Q[(f > 2000) & (f < 10000)].sum() / W / W + 1e-12); g = np.percentile(r, 90) - np.percentile(r, 10); q = dict(gap=round(float(g), 1), hiss=round(float(h), 1))
        if B is not None:
            y = cut(B, a, b, 32000); Z = np.abs(np.fft.rfft(y[:len(y) // W * W].reshape(-1, W) * np.hanning(W))) ** 2; z = Z.mean(0); q["shrill"] = round(float(10 * np.log10(z[(f > 2500) & (f < 8000)].sum() / (z[f > 60].sum() + 1e-12) + 1e-9)), 1)
        q["ok"] = bool(g >= 10 and h <= -40); out[name] = q; say("background", name, q)
    REP["_background"] = out
def pieces(): 
    os.makedirs("p16", exist_ok=True); V16 = rd(I + "/voice.flac", 16000)
    for l in LN: x = cut(V16, l["t0"] - .02, l["t1"] + .05, 16000); wr("p16/L_%s.wav" % l["id"], x / max(.05, np.abs(x).max()) * .7, 16000)
    for f in glob.glob(I + "/calib/*"): x = rd(f, 16000); wr("p16/C_" + os.path.basename(f).rsplit(".", 1)[0] + ".wav", x / max(.05, np.abs(x).max()) * .7, 16000)
def pairs(S, a, b):
    ok = n = 0
    for f in S:
        if f.startswith("C_" + a + "_") and f.replace("C_" + a + "_", "C_" + b + "_") in S: n += 1; ok += S[f] > S[f.replace("C_" + a + "_", "C_" + b + "_")]
    return ok, n
def natural():
    import utmosv2; m = utmosv2.create_model(pretrained=True, device="cpu"); r = m.predict(input_dir="p16", device="cpu", num_workers=2, batch_size=4, num_repetitions=1, remove_silent_section=True); S = {os.path.basename(str(x["file_path"])).rsplit(".", 1)[0]: float(x["predicted_mos"]) for x in r}; ok, n = pairs(S, "good", "bad"); REP["_natural"] = dict(right=ok, pairs=n, calib={k: round(v, 2) for k, v in S.items() if k[0] == "C"}); say("natural: known good over known bad in", ok, "of", n, REP["_natural"]["calib"])
    trust = n == 0 or ok >= .8 * n; v = [S["L_" + l["id"]] for l in LN if "L_" + l["id"] in S]; md, sd = np.median(v), np.std(v)
    for l in LN:
        q = S.get("L_" + l["id"]); 
        if q is None: continue
        REP[l["id"]]["natural"] = round(q, 2); trust and not l.get("sound") and q < md - 1.3 * sd and spot(l["id"], "natural", 2, "%.2f against a middle of %.2f" % (q, md), "UTMOSv2")
    say("natural: middle %.2f, spread %.2f, trusted %s" % (md, sd, trust))
WANT = dict(happy=("happy", "surprised"), panic=("fearful", "surprised", "sad", "angry"), soft=("sad", "neutral", "fearful"), near=("sad", "neutral"), flat=("neutral", "sad", "angry", "disgusted"), friend=("neutral", "happy"))
def feeling():
    from funasr import AutoModel; m = AutoModel(model="emotion2vec/emotion2vec_plus_large", hub="hf", disable_update=True); S = {}
    for f in sorted(glob.glob("p16/*.wav")):
        r = m.generate(f, granularity="utterance", extract_embedding=False, disable_pbar=True)[0]; S[os.path.basename(f)[:-4]] = {k.split("/")[-1]: round(float(v), 3) for k, v in zip(r["labels"], r["scores"])}
    v = lambda d: d.get("happy", 0) - d.get("sad", 0); H = [v(d) for k, d in S.items() if k.startswith("C_happy")]; D = [v(d) for k, d in S.items() if k.startswith("C_sad")]; au = float(np.mean([a > b for a in H for b in D])) if H and D else 1; REP["_feeling"] = dict(auc=round(au, 2), calib={k: max(d, key=d.get) for k, d in S.items() if k[0] == "C"}); say("feeling: happy over sad in %.0f%% of pairs" % (100 * au), REP["_feeling"]["calib"])
    for l in LN:
        d = S["L_" + l["id"]]; t = sorted(d.items(), key=lambda q: -q[1])[:2]; REP[l["id"]]["feeling"] = ", ".join("%s %.2f" % q for q in t)
        w = WANT.get(l.get("feel")); au >= .8 and w and not l.get("sound") and sum(d.get(q, 0) for q in w) < .15 and spot(l["id"], "feeling", 1, "should be %s, sounds %s" % (l["feel"], t[0][0]), "emotion2vec")
def ears():
    K = os.environ.get("GEMINI_API_KEY", "").strip(); H = {"x-goog-api-key": K, "Content-Type": "application/json"}; A = "https://generativelanguage.googleapis.com/v1beta/models"
    ml = [x["name"].split("/")[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(A + "?pageSize=200", headers=H), timeout=60)).get("models", []) if "generateContent" in x.get("supportedGenerationMethods", [])]; ver = lambda n: float((re.findall(r"gemini-(\d+(?:\.\d+)?)", n) or [0])[0])
    ml = sorted([n for n in ml if n.startswith("gemini") and "flash" in n and not re.search("tts|image|embed|live|audio|exp|thinking|customtools|omni", n)], key=lambda n: ("lite" not in n, ver(n)), reverse=True)[:7]; say("ears: models", ml); dead = collections.Counter()
    P = ("You are the sound editor of a 3D animated film. This is a %d second piece of the finished mix (voices, soft music, room sounds). The lines in it, with their start second in this clip, the speaker and the feeling the director wants:\n%s\n"
         "Listen with headphones. Some lines have faults, most are fine. For EVERY line give: human 1-10 (10 = certainly a real person), feel 1-10 (does the feeling fit the direction), and the faults you really hear, each with its second in the clip. Kinds: stress (wrong word stressed), robotic, flat, wrong-emotion, pause (odd pause), cut (start or end cut off), click, breath (breath in the wrong place), accent (slips), overlap (two voices), covered (music or a sound over a word), slurred, extra (extra or missing word), voice (sounds like another person than in the other lines). sev 1 = only an expert hears it, 2 = a normal viewer notices, 3 = breaks the scene. "
         'No fault = empty list. Do not invent faults. Answer ONLY JSON: {"lines":[{"id":"..","human":n,"feel":n,"faults":[{"t":s,"kind":"..","sev":n,"why":"max 12 words"}]}]}')
    for rd_ in range(2):
        G = []; cur = []
        for l in LN[(0 if rd_ == 0 else 0):]:
            if cur and (l["t1"] - cur[0]["t0"] > (26 if rd_ == 0 else 19) or l["t0"] - cur[-1]["t1"] > 4): G.append(cur); cur = []
            cur.append(l)
        G.append(cur); done = 0
        for gi, g in enumerate(G):
            a, b = max(0, g[0]["t0"] - .5), g[-1]["t1"] + .6; f = "/tmp/e%d_%d.mp3" % (rd_, gi); subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-to", str(b), "-i", I + "/mix.mp3", "-b:a", "128k", f], check=True)
            tx = "\n".join('%s | %.1f s | %s | %s | "%s"' % (l["id"], l["t0"] - a, l["who"], J.get("feels", {}).get(l.get("feel"), l.get("feel", "")), l["text"]) for l in g); pt = [{"text": P % (b - a, tx)}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(f, "rb").read()).decode()}}]
            for t in range(12):
                L_ = [m for m in ml if dead[m] < 3] or ml; mm = L_[(t + gi + rd_ * 2) % len(L_)]
                try:
                    r = urllib.request.Request(f"{A}/{mm}:generateContent", data=json.dumps({"contents": [{"parts": pt}], "generationConfig": {"temperature": .2, "response_mime_type": "application/json"}}).encode(), headers=H); j = json.loads(json.load(urllib.request.urlopen(r, timeout=120))["candidates"][0]["content"]["parts"][0]["text"]); j = j if isinstance(j, dict) else {"lines": j}
                    for q in j["lines"]:
                        if q["id"] in REP: REP[q["id"]].setdefault("ears", []).append(dict(model=mm, human=q.get("human"), feel=q.get("feel"), faults=[dict(x, t=round(a + float(x.get("t") or 0), 1)) for x in q.get("faults", [])]))
                    done += 1; break
                except Exception as e: dead[mm] += "429" in str(e); time.sleep(5 if "429" in str(e) else 3)
            time.sleep(2)
        say("ears: pass", rd_ + 1, "answered", done, "of", len(G))
    for l in LN:
        E_ = REP[l["id"]].get("ears", []); F = [[x for x in e["faults"] if x.get("sev", 1) >= 2] for e in E_]
        if len(F) > 1 and all(F): spot(l["id"], "ear:" + "+".join(sorted({x["kind"] for f in F for x in f})), 3, " | ".join("%.1f s %s: %s" % (x["t"], x["kind"], x.get("why", "")) for f in F for x in f)[:300], "both passes")
        elif any(F): spot(l["id"], "ear1:" + "+".join(sorted({x["kind"] for f in F for x in f})), 1, " | ".join("%.1f s %s: %s" % (x["t"], x["kind"], x.get("why", "")) for f in F for x in f)[:200], "one pass")
def takes():
    "other takes of weak lines (IN/takes.tar: ID_K.flac): words + naturalness side by side, so the better one is picked by number, not by feeling"
    from faster_whisper import WhisperModel; import difflib, shutil, utmosv2
    F = sorted(glob.glob(I + "/takes/*.flac")); shutil.rmtree("p16", ignore_errors=True); os.makedirs("p16"); m = WhisperModel("large-v3-turbo", compute_type="int8", cpu_threads=4); T = {}; TX = {l["id"]: l["text"] for l in LN}
    for f in F:
        n = os.path.basename(f)[:-5]; x = rd(f, 16000); wr("p16/L_%s.wav" % n, x / max(.05, np.abs(x).max()) * .7, 16000); seg, _ = m.transcribe(np.concatenate([np.zeros(4000, "f4"), x, np.zeros(4000, "f4")]).astype("f4"), language="en", beam_size=5, condition_on_previous_text=False); h = " ".join(q.text for q in seg)
        a_, b_ = norm(TX[n.rsplit("_", 1)[0]]), norm(h); T[n] = dict(heard=h.strip(), wrong=sum(o[0] != "equal" and "".join(a_[o[1]:o[2]]) != "".join(b_[o[3]:o[4]]) for o in difflib.SequenceMatcher(None, a_, b_, autojunk=False).get_opcodes()), sec=round(len(x) / 16000, 2))
    r = utmosv2.create_model(pretrained=True, device="cpu").predict(input_dir="p16", device="cpu", num_workers=2, batch_size=4, num_repetitions=1, remove_silent_section=True)
    for x in r: T[os.path.basename(str(x["file_path"]))[2:-4]]["natural"] = round(float(x.get("predicted_mos", 0)), 2)
    REP["_takes"] = T; [say("take %-7s natural %.2f, wrong words %d, %.1f s" % (n, q.get("natural", 0), q["wrong"], q["sec"])) for n, q in T.items()]
def save():
    json.dump(REP, open(O + "/report.json", "w"), indent=1, default=float); L = []
    for l in LN:
        r = REP[l["id"]]; S = r.get("spots", []); n = sum(s["sev"] for s in S); src = {s["src"] for s in S}
        if S: L.append((n + 2 * (len(src) > 1), l, S))
    L.sort(key=lambda q: -q[0]); open(O + "/SPOTS.md", "w").write("# Weak spots, worst first (score: how many checks agree)\n" + "\n".join("- **%s** %d:%04.1f, score %d, \"%s\"\n%s" % (l["id"], l["t0"] // 60, l["t0"] % 60, n, l["text"][:60], "\n".join("  - %s (%s): %s" % (s["kind"], s["src"], s["why"]) for s in S)) for n, l, S in L)); return L
if os.path.exists(I + "/voice.flac"): pieces()
for name, fn in dict(measured=measured, background=background, words=words, natural=natural, feeling=feeling, ears=ears, takes=takes).items():
    if name in SKIP: continue
    try: fn(); say(name, "done")
    except Exception: say(name, "FAILED", traceback.format_exc()[-600:])
    save()
for n, l, S in save()[:30]: print("  %-6s %6.1f score %2d " % (l["id"], l["t0"], n), " ".join(s["kind"] for s in S), "| nat", REP[l["id"]].get("natural"))
