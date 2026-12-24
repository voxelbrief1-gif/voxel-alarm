"""More emotion on Orpheus lines (Dec 24). Text stays on Drive (public repo): job json {"voice", "lines": [{"i","mood","text","tagged"}]}.
  render <job.json> <pos> <out>   variants A plain t=.6 | B tagged+punctuation t=.6 | C tagged t=.8, 5 takes each, whisper word check
  judge  <job.json> <takes dir> <out>   blind Gemini per line (emotion fit + natural + fake sounds), winners + before/after sample
Logs print scores only, never script text."""
import os, sys, re, json, glob, random, base64, time, subprocess, urllib.request, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MOOD = {"W": "warm, intimate storyteller", "L": "low, sad, heavy", "S": "shocked, big reveal", "C": "dry, amused comedy (light smile, no big laugh)",
        "T": "tense", "E": "clear explaining", "H": "hype, excited", "D": "direct, confident"}
VAR = {"A": ("text", 0.6), "B": ("tagged", 0.6), "C": ("tagged", 0.8)}
if sys.argv[1] == "render":
    import soundfile as sf
    from orpheus_lines import Orph, words_ok
    J = json.load(open(sys.argv[2])); pos = int(sys.argv[3]); OUT = sys.argv[4]; os.makedirs(OUT, exist_ok=True)
    ln = J["lines"][pos]; o = Orph(J.get("voice", "dan")); meta = []
    for v, (fld, temp) in VAR.items():
        for s in range(5):
            a = o.say(ln[fld], seed=101 + 17 * s, temp=temp)
            if a is None or len(a) < 24000 * 0.3: continue
            a = np.trim_zeros(a, "fb"); sc, _ = words_ok(a, ln["text"])
            f = "l%03d_%s%d.wav" % (ln["i"], v, s); sf.write(os.path.join(OUT, f), a, 24000)
            meta.append({"f": f, "v": v, "words": round(sc, 2), "sec": round(len(a) / 24000, 2)}); print("take", ln["i"], v, s, "words %.2f" % sc, flush=True)
    json.dump(meta, open(os.path.join(OUT, "meta_%03d.json" % ln["i"]), "w"))
else:
    J = json.load(open(sys.argv[2])); D, OUT = sys.argv[3], sys.argv[4]; os.makedirs(OUT, exist_ok=True)
    K = os.environ["GEMINI_API_KEY"].strip(); H = {"x-goog-api-key": K, "Content-Type": "application/json"}; API = "https://generativelanguage.googleapis.com/v1beta/models"
    ml = [x["name"].split("/")[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + "?pageSize=200", headers=H), timeout=60)).get("models", []) if "generateContent" in x.get("supportedGenerationMethods", [])]
    ver = lambda n: float((re.findall(r"gemini-(\d+(?:\.\d+)?)", n) or [0])[0])
    ml = sorted([n for n in ml if n.startswith("gemini") and not re.search("tts|image|embed|live|audio|exp|thinking|nano|lite|customtools", n)], key=lambda n: ("flash" in n, ver(n), "preview" not in n), reverse=True)[:6]; print("MODELS", ml, flush=True)
    def mp3(f):
        q = f[:-4] + ".mp3"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-b:a", "96k", q], check=True); return base64.b64encode(open(q, "rb").read()).decode()
    wins = {}; tally = {v: 0 for v in VAR}; rows = []
    for ln in J["lines"]:
        meta = json.load(open(os.path.join(D, "meta_%03d.json" % ln["i"])))
        c = []
        for v in VAR:
            mv = sorted([m for m in meta if m["v"] == v], key=lambda m: -m["words"]); ok = [m for m in mv if m["words"] >= 0.85] or mv[:1]; c += ok[:2]
        P = ("You are a strict voice director. Same line, %d takes by one male narrator for a YouTube gaming documentary. The line: \"%s\". "
             "The intended feeling: %s. Score each take: emotion (does it really sound %s, like a real person feeling it, not acted), natural (would viewers believe "
             "a real human recorded it: no buzz, no robotic melody, no odd pauses), fake (true if any laugh/sigh/gasp sounds fake or wrong for the line). "
             'Answer ONLY JSON: {"takes":[{"take":1,"emotion":1-10,"natural":1-10,"fake":false,"note":"short"}],"best":take number}') % (len(c), ln["text"], MOOD.get(ln["mood"], ""), MOOD.get(ln["mood"], ""))
        sc = {m["f"]: [] for m in c}
        for seed in (1, 2):
            o = list(c); random.Random(seed + ln["i"]).shuffle(o); pt = [{"text": P}]
            for k, m in enumerate(o): pt += [{"text": "Take %d:" % (k + 1)}, {"inline_data": {"mime_type": "audio/mp3", "data": mp3(os.path.join(D, m["f"]))}}]
            for mm in ml:
                try:
                    r = urllib.request.Request("%s/%s:generateContent" % (API, mm), data=json.dumps({"contents": [{"parts": pt}], "generationConfig": {"temperature": .2, "response_mime_type": "application/json"}}).encode(), headers=H)
                    j = json.loads(json.load(urllib.request.urlopen(r, timeout=180))["candidates"][0]["content"]["parts"][0]["text"])
                    for t in j["takes"]:
                        f = o[int(t["take"]) - 1]["f"]; sc[f].append(t["emotion"] + t["natural"] - (6 if t.get("fake") else 0) + (0 if t["natural"] >= 6 else -4))
                    break
                except Exception as e: print("ERR", mm, str(e)[:90], flush=True); time.sleep(5)
        avg = {f: (np.mean(v) if v else -99) for f, v in sc.items()}
        best = max(c, key=lambda m: (avg[m["f"]], m["words"])); base = max([m for m in c if m["v"] == "A"], key=lambda m: (avg[m["f"]], m["words"]), default=best)
        wins[ln["i"]] = best["f"]; tally[best["v"]] += 1
        rows.append("line %03d mood %s winner %s (%.1f, words %.2f) | best plain %s (%.1f)" % (ln["i"], ln["mood"], best["f"], avg[best["f"]], best["words"], base["f"], avg[base["f"]]))
        print(rows[-1], flush=True)
        for f, tg in ((best["f"], "l%03d.wav" % ln["i"]), (base["f"], "plain_l%03d.wav" % ln["i"])):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(D, f), "-af", "highpass=f=70", "-ar", "48000", "-ac", "1", os.path.join(OUT, tg)], check=True)
    # before/after sample: each line plain best, short gap, new winner
    L = "\n".join("file '%s'\nfile '%s/gap.wav'\nfile '%s'\nfile '%s/gap2.wav'" % (os.path.abspath(os.path.join(OUT, "plain_l%03d.wav" % l["i"])), os.path.abspath(OUT),
                  os.path.abspath(os.path.join(OUT, "l%03d.wav" % l["i"])), os.path.abspath(OUT)) for l in J["lines"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.5", os.path.join(OUT, "gap.wav")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "1.1", os.path.join(OUT, "gap2.wav")], check=True)
    open(os.path.join(OUT, "list.txt"), "w").write(L + "\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "list.txt"), "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "128k", os.path.join(OUT, "before_after_sample.mp3")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/dev/stdin", "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "128k", os.path.join(OUT, "new_only_sample.mp3")],
                   input="".join("file '%s'\nfile '%s/gap.wav'\n" % (os.path.abspath(os.path.join(OUT, "l%03d.wav" % l["i"])), os.path.abspath(OUT)) for l in J["lines"]).encode(), check=True)
    for f in ("gap.wav", "gap2.wav", "list.txt"): os.remove(os.path.join(OUT, f))
    json.dump({"winners": wins, "variant_wins": tally, "rows": rows}, open(os.path.join(OUT, "result.json"), "w"), indent=1)
    print("VARIANT WINS", tally)
