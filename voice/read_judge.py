"""Blind ranking of whole reads on: real person, American, under 30, emotion, clear words. python read_judge.py <dir> [rounds] [name filter]"""
import sys, json, glob, os, random, base64, subprocess, time, re, urllib.request, collections
D = sys.argv[1]; RN = int(sys.argv[2]) if len(sys.argv) > 2 else 3; FL = sys.argv[3] if len(sys.argv) > 3 else ""
K = os.environ["GEMINI_API_KEY"].strip(); H = {"x-goog-api-key": K, "Content-Type": "application/json"}; API = "https://generativelanguage.googleapis.com/v1beta/models"
ml = [x["name"].split("/")[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + "?pageSize=200", headers=H), timeout=60)).get("models", []) if "generateContent" in x.get("supportedGenerationMethods", [])]
ver = lambda n: float((re.findall(r"gemini-(\d+(?:\.\d+)?)", n) or [0])[0])
ml = sorted([n for n in ml if n.startswith("gemini") and "flash" in n and not re.search("tts|image|embed|live|audio|exp|thinking|customtools|omni", n)], key=lambda n: ("lite" not in n, ver(n)), reverse=True)[:6]; print("MODELS", ml, flush=True)
fs = []
for f in sorted(glob.glob(D + "/*.wav")):
    j = f[:-4] + ".json"; q = json.load(open(j)) if os.path.exists(j) else {"match": 1, "dur": 25}; n = os.path.basename(f)[:-4]
    if FL and not re.search(FL, n): continue
    ok = q["match"] >= .9 and float(os.environ.get("MIND",15)) < q["dur"] < 42; print(n, "match %.2f dur %.1f" % (q["match"], q["dur"]), "" if ok else "OUT")
    if ok: fs.append(f)
P = ("You screen narrators for a US gaming YouTube channel. Some clips are real people, some are A.I. voices. Listen to each of the %d reads of the same short script with headphones and be suspicious. "
     "Score 1-10 each: real (10 = certainly a real human recording, 1 = obvious text to speech; punish even melody, equal gaps, metallic sheen, odd stress, glitches), american (native US accent), young (sounds 20-29 years old), emotion (surprise, disgust, humor, excitement you actually feel), clean (every word clear, no cut or invented words, no noise). "
     'Use the whole scale, no two reads with identical scores. Answer ONLY JSON: {"takes":[{"take":1,"real":n,"american":n,"young":n,"emotion":n,"clean":n,"sex":"m|f","note":"max 14 words: weakest second and why"}]}')
S = collections.defaultdict(list)
def ask(g, rd):
    pt = [{"text": P % len(g)}]
    for i, f in enumerate(g):
        m = f"/tmp/{os.path.basename(f)[:-4]}.mp3"
        if not os.path.exists(m): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "128k", m], check=True)
        pt += [{"text": f"Take {i + 1}:"}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(m, "rb").read()).decode()}}]
    for a in range(10):
        mm = ml[(a + rd) % len(ml)]
        try:
            r = urllib.request.Request(f"{API}/{mm}:generateContent", data=json.dumps({"contents": [{"parts": pt}], "generationConfig": {"temperature": .3, "response_mime_type": "application/json"}}).encode(), headers=H)
            j = json.loads(json.load(urllib.request.urlopen(r, timeout=90))["candidates"][0]["content"]["parts"][0]["text"]); j = j if isinstance(j, dict) else {"takes": j}
            for t in j["takes"]: S[os.path.basename(g[int(t["take"]) - 1])[:-4]].append((t["real"], t["american"], t["young"], t["emotion"], t["clean"], t.get("sex"), t.get("note", ""), mm))
            return
        except Exception as e: print("ERR", mm, str(e)[:60], flush=True); time.sleep(5)
for rd in range(RN):
    random.Random(rd).shuffle(fs); [ask(fs[i:i + 6], rd) for i in range(0, len(fs), 6)]
tot = {n: sum(r * 1.6 + a * .6 + y * .6 + e * 1.2 + c * .8 for r, a, y, e, c, *_ in v) / len(v) / 4.8 for n, v in S.items()}
for n in sorted(tot, key=lambda n: -tot[n]): print("  %-18s %.2f  " % (n, tot[n]), " | ".join("/".join(map(str, x[:5])) + f" {x[5]} {x[6]}" for x in S[n])[:330])
G = collections.defaultdict(list); [G[n.split("__")[0]].append(tot[n]) for n in tot]
for g, v in sorted(G.items(), key=lambda q: -max(q[1])): print("VOICE", g, "best %.2f avg %.2f n %d" % (max(v), sum(v) / len(v), len(v)))
json.dump({"tot": tot, "notes": S}, open("read_judge.json", "w"), indent=1)
