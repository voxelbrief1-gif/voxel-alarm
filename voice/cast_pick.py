"""Best take per line of a play: hard gates (words, same voice print, length) then a blind free-Gemini ranking. Audio stays on the private Drive; the log has ids and numbers only.
python cast_pick.py pick_job.json   job: {"dirs":["takes1",..],"lines":[{"id","text","feel","ids":[glob,..]}],"near":.90,"out":"picked"}"""
import sys, json, glob, os, random, base64, subprocess, time, re, urllib.request, concurrent.futures as cf
J = json.load(open(sys.argv[1])); JOB = os.environ["JOB"]; sh = lambda *a: subprocess.run(a, check=False)
for d in J["dirs"]: sh("rclone", "copy", f"gd:PX_build/{JOB}/{d}", d, "-q")
K = os.environ["GEMINI_API_KEY"].strip(); H = {"x-goog-api-key": K, "Content-Type": "application/json"}; API = "https://generativelanguage.googleapis.com/v1beta/models"
ml = [x["name"].split("/")[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + "?pageSize=200", headers=H), timeout=60)).get("models", []) if "generateContent" in x.get("supportedGenerationMethods", [])]
ver = lambda n: float((re.findall(r"gemini-(\d+(?:\.\d+)?)", n) or [0])[0]); ml = sorted([n for n in ml if n.startswith("gemini") and "flash" in n and not re.search("tts|image|embed|live|audio|exp|thinking|customtools|omni", n)], key=lambda n: ("lite" not in n, ver(n)), reverse=True)[:6]; print("MODELS", ml, flush=True)
P = ('You cast voice actors for an animated family film. Below are %d takes of ONE line, spoken by %s. The line: "%s". How it should feel: %s. Judge like a picky viewer with headphones: a real person living this moment, natural breath, stress and melody? Punish robotic or sing-song melody, metallic buzz, slurred, cut or extra words, wrong emphasis, wrong mood. '
     'Use the whole 1-10 scale, no two takes the same total. Answer ONLY JSON: {"takes":[{"take":1,"human":1-10,"feel":1-10,"clean":1-10}]}')
L_ERR = []
def one(l):
    c = []
    for g in l["ids"]:
        for f in glob.glob(g + ".wav", recursive=True):
            m = json.load(open(f[:-4] + ".json")) if os.path.exists(f[:-4] + ".json") else {}
            c.append((f, m))
    n = max(1, len(l["text"].split())); ok = [x for x in c if l.get("free") or (x[1].get("match", 1) >= l.get("match", .86) and x[1].get("near", 1) >= J.get("near", .9) and .16 < x[1].get("dur", 1) / n < .95)] or sorted(c, key=lambda x: -(x[1].get("match", 0) + x[1].get("near", 0)))[:3]
    if not ok: return l, c, ok, {}
    ok = sorted(ok, key=lambda x: -(x[1].get('match', 1) * 2 + x[1].get('near', 1) + min(x[1].get('melody', 4) or 0, 8) * .02))[:5]; random.Random(5).shuffle(ok); pt = [{"text": P % (len(ok), l.get("who", "a man"), l["text"], l["feel"])}]
    for i, (f, m) in enumerate(ok):
        o = f"/tmp/{l['id']}_{i}.mp3"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "96k", o], check=True); pt += [{"text": f"Take {i + 1}:"}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(o, "rb").read()).decode()}}]
    sc = {}
    for a in range(0 if J.get('nojudge') else 6):
        mm = ml[(a + hash(l["id"])) % len(ml)]
        try:
            r = urllib.request.Request(f"{API}/{mm}:generateContent", data=json.dumps({"contents": [{"parts": pt}], "generationConfig": {"temperature": .2, "response_mime_type": "application/json"}}).encode(), headers=H); j = json.loads(json.load(urllib.request.urlopen(r, timeout=70))["candidates"][0]["content"]["parts"][0]["text"]); j = j if isinstance(j, dict) else {"takes": j}
            sc = {int(t["take"]) - 1: (t["human"], t["feel"], t["clean"]) for t in j["takes"]}; break
        except Exception as e: L_ERR.append((mm, str(e)[:60])); time.sleep(4)
    return l, c, ok, sc
os.makedirs("picked", exist_ok=True); out = {}
def push(): json.dump(out, open("picked/pick.json", "w")); sh("tar", "cf", "picked.tar", "picked"); sh("rclone", "copyto", "picked.tar", f"gd:PX_build/{JOB}/{J['out']}.tar", "-q")
with cf.ThreadPoolExecutor(3) as ex:
    for l, c, ok, sc in ex.map(one, J["lines"]):
        r = sorted(range(len(ok)), key=lambda i: -(sc[i][0] * 1.4 + sc[i][1] * 1.3 + sc[i][2] * .8 if i in sc else 9 + 5 * (ok[i][1].get('near', 0) or 0) + min(ok[i][1].get('melody', 0) or 0, 8) * .3)); out[l["id"]] = [dict(file=ok[i][0], score=sc.get(i), **{k: v for k, v in ok[i][1].items() if k != "id"}) for i in r]
        for q, i in enumerate(r[:J.get('keep', 2)]): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ok[i][0], "-c:a", "flac", f"picked/{l['id']}_{q}.flac"])
        b = out[l["id"]][0] if r else {}; print("%-8s takes %d passed %d best %s near %.2f pitch %s len %.1f" % (l["id"], len(c), len(ok), b.get("score"), b.get("near", 0) or 0, round(b.get("pitch", 0)), b.get("dur", 0)), os.path.basename(b.get("file", "-"))[:40], flush=True); n_ = len(out); (n_ % 12 == 0) and push()
push(); print("size", os.path.getsize("picked.tar"), "errors", len(L_ERR), L_ERR[:5])
if os.path.getsize("picked.tar") > 9e6:
    sh("split", "-b", "9000000", "-d", "picked.tar", f"{J['out']}.part"); [sh("rclone", "copyto", f, f"gd:PX_build/{JOB}/{f}", "-q") for f in sorted(glob.glob(f"{J['out']}.part*"))]; print("parts", len(glob.glob(f"{J['out']}.part*")))
