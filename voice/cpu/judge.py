# Blind listening judge: free Gemini hears each mp3 (name hidden) and rates how human vs synthetic it sounds. usage: judge.py <dir>
import os, sys, json, base64, time, random, urllib.request
D = sys.argv[1]; K = os.environ["GEMINI_API_KEY"].strip()
P = ("You are a strict audio producer who hires voice actors. Listen to this male voice-over clip for a YouTube gaming channel. "
     "Judge ONLY the voice, not the script. Would a normal viewer believe a real human narrator recorded it? Listen for: flat or "
     "sing-song prosody, same rhythm every sentence, metallic/buzzy/robotic timbre, missing or fake breaths, unnatural pauses, "
     "wrong emphasis, emotion that does not match the words (excited lines must sound excited, sad lines sad), slurred words, glitches. "
     'Answer ONLY JSON: {"human": 1-10 (10 = indistinguishable from a real human), "emotion": 1-10, "robotic_signs": "short list", '
     '"best_quality": "short", "real_human": true/false}')
H = {"x-goog-api-key": K, "Content-Type": "application/json"}
ml = json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", headers=H), timeout=60))
names = [m["name"].split("/")[-1] for m in ml.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
def rank(n):
    import re as _r
    v = _r.findall(r"gemini-(\d+(?:\.\d+)?)", n); v = float(v[0]) if v else 0
    bad = any(x in n for x in ("tts", "image", "embedding", "lite", "live", "audio", "exp", "preview", "thinking", "learnlm", "gemma", "nano"))
    return (not bad, v, "pro" in n, "flash" in n)
models = sorted(names, key=rank, reverse=True)[:4]; print("MODELS", models, flush=True)
def ask(b64, m):
    body = {"contents": [{"parts": [{"text": P}, {"inline_data": {"mime_type": "audio/mp3", "data": b64}}]}],
            "generationConfig": {"temperature": 0.2, "response_mime_type": "application/json"}}
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                               data=json.dumps(body).encode(), headers=H)
    j = json.load(urllib.request.urlopen(r, timeout=120))
    return json.loads(j["candidates"][0]["content"]["parts"][0]["text"])
files = sorted(f for f in os.listdir(D) if f.endswith(".mp3") and not f.startswith("ref_")); random.seed(3); random.shuffle(files)
res = {}; mi = 0
for f in files:
    b64 = base64.b64encode(open(os.path.join(D, f), "rb").read()).decode(); out = []
    for rep in range(2):
        for tries in range(4):
            try: out.append(ask(b64, models[mi])); break
            except Exception as e:
                print("ERR", models[mi], f, str(e)[:120], flush=True)
                if any(c in str(e) for c in ("404", "400", "429", "403")): mi = (mi + 1) % len(models)
                time.sleep(8)
        time.sleep(4)
    if out:
        res[f[:-4]] = {"human": round(sum(o.get("human", 0) for o in out) / len(out), 1), "emotion": round(sum(o.get("emotion", 0) for o in out) / len(out), 1),
                       "real": sum(bool(o.get("real_human")) for o in out), "signs": " | ".join(str(o.get("robotic_signs", ""))[:140] for o in out), "model": models[mi]}
        print("JUDGE human %.1f emotion %.1f real %d/%d %s :: %s" % (res[f[:-4]]["human"], res[f[:-4]]["emotion"], res[f[:-4]]["real"], len(out), f[:-4], res[f[:-4]]["signs"][:200]), flush=True)
json.dump(res, open(os.path.join(D, "judge.json"), "w"), indent=1)
