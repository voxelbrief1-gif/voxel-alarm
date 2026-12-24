"""Blind per-line take tournament with free Gemini. python take_judge.py <takes.json> <dir with ref/id_k.flac|wav> [rounds]  -> judge.json + log (ids and scores only)"""
import sys, json, glob, os, random, base64, subprocess, time, re, urllib.request, collections, concurrent.futures as cf
J, D = json.load(open(sys.argv[1])), sys.argv[2]; RN = int(sys.argv[3]) if len(sys.argv) > 3 else 2
K = os.environ["GEMINI_API_KEY"].strip(); H = {"x-goog-api-key": K, "Content-Type": "application/json"}; API = "https://generativelanguage.googleapis.com/v1beta/models"
ml = [x["name"].split("/")[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + "?pageSize=200", headers=H), timeout=60)).get("models", []) if "generateContent" in x.get("supportedGenerationMethods", [])]
ver = lambda n: float((re.findall(r"gemini-(\d+(?:\.\d+)?)", n) or [0])[0])
ml = sorted([n for n in ml if n.startswith("gemini") and "flash" in n and not re.search("tts|image|embed|live|audio|exp|thinking|customtools|omni", n)], key=lambda n: ("lite" not in n, ver(n)), reverse=True)[:6]; print("MODELS", ml, flush=True)
P = ("You cast voice actors for a 10-minute YouTube story about the PS5. The narrator must sound like a REAL American man in his twenties, full of real feeling. Viewers leave at once if it sounds like A.I. Below are %d takes of ONE line. The line: \"%s\". How it should feel: %s. "
     "Judge like a picky viewer with headphones: does it sound like a real young American man talking to a friend, with natural breath, stress and melody? Punish robotic or sing-song melody, metallic buzz, slurred, cut or extra words, "
     "wrong emphasis, dragging or rushing. Use the whole 1-10 scale and do not give two takes the same total. Answer ONLY JSON: {\"takes\":[{\"take\":1,\"human\":1-10,\"feel\":1-10,\"clean\":1-10,\"note\":\"max 8 words\"}]}")
def one(l, rd):
    fs = sorted(glob.glob(f"{D}/*/{l['id']}_*.flac") + glob.glob(f"{D}/*/{l['id']}_*.wav")); random.Random(rd * 7 + hash(l["id"]) % 99).shuffle(fs); pt = [{"text": P % (len(fs), l["text"], l.get("feel", "curious, direct"))}]
    for i, f in enumerate(fs):
        m = f"/tmp/{l['id']}_{rd}_{i}.mp3"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "96k", m], check=True); pt += [{"text": f"Take {i + 1}:"}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(m, "rb").read()).decode()}}]
    for a in range(9):
        mm = ml[(a + rd) % len(ml)]
        try:
            r = urllib.request.Request(f"{API}/{mm}:generateContent", data=json.dumps({"contents": [{"parts": pt}], "generationConfig": {"temperature": .2, "response_mime_type": "application/json"}}).encode(), headers=H)
            j = json.loads(json.load(urllib.request.urlopen(r, timeout=150))["candidates"][0]["content"]["parts"][0]["text"]); j = j if isinstance(j, dict) else {"takes": j}
            return [("/".join(fs[int(t["take"]) - 1].split("/")[-2:]).rsplit(".", 1)[0], t["human"], t["feel"], t["clean"], t.get("note", ""), mm) for t in j["takes"]]
        except Exception as e: print("ERR", l["id"], mm, str(e)[:80], flush=True); time.sleep(6)
    return []
S = collections.defaultdict(list)
with cf.ThreadPoolExecutor(3) as ex:
    for res in ex.map(lambda a: one(*a), [(l, r) for l in J["lines"] for r in range(RN)]):
        for n, h, f, c, note, mm in res: S[n].append((h, f, c, note))
tot = {n: sum(h * 1.4 + f + c * .8 for h, f, c, _ in v) / len(v) / 3.2 for n, v in S.items()}
for l in J["lines"]:
    print("==", l["id"])
    for n in sorted([n for n in tot if n.split("/")[1].rsplit("_", 1)[0] == l["id"]], key=lambda n: -tot[n]): print("  %-12s %.2f  %s" % (n, tot[n], " | ".join("%s/%s/%s %s" % x for x in S[n])[:170]))
for r in sorted({n.split("/")[0] for n in tot}):
    v = [tot[n] for n in tot if n.startswith(r + "/")]; b = [max([tot[n] for n in tot if n.startswith(f"{r}/{l['id']}_")] or [0]) for l in J["lines"]]; print("REF", r, "avg all %.2f" % (sum(v) / len(v)), "avg of best per line %.2f" % (sum(b) / len(b)))
