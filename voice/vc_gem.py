"""Free Gemini listens blind: how sure is it that a clip is a real person (0-100). judge({id: wav}, rounds) -> {id: [[score, remark, model], ...]}"""
import json, os, re, random, base64, subprocess, time, urllib.request, collections
API = "https://generativelanguage.googleapis.com/v1beta/models"
P = ("Each of these %d short clips is either a recording of a real person or a text to speech voice. The mix is random and may be all of one kind. Sound quality, room noise and length say nothing about it; listen only to HOW it is spoken: "
     "breath, melody, stress, uneven timing. For each clip give real = 0-100, how sure you are that it is a real person, and the main reason. Answer ONLY JSON: {\"clips\":[{\"clip\":1,\"real\":n,\"why\":\"max 9 words\"}]}")
def judge(W, rounds=2, size=6, prompt=P):
    H = {"x-goog-api-key": os.environ["GEMINI_API_KEY"].strip(), "Content-Type": "application/json"}
    ml = [x["name"].split("/")[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + "?pageSize=200", headers=H), timeout=60)).get("models", []) if "generateContent" in x.get("supportedGenerationMethods", [])]
    ver = lambda n: float((re.findall(r"gemini-(\d+(?:\.\d+)?)", n) or [0])[0]); ml = sorted([n for n in ml if n.startswith("gemini") and "flash" in n and not re.search("tts|image|embed|live|audio|exp|thinking|customtools|omni", n)], key=lambda n: ("lite" not in n, ver(n)), reverse=True)[:6]
    S = collections.defaultdict(list); ids = sorted(W)
    for rd in range(rounds):
        random.Random(rd + 5).shuffle(ids)
        for q in range(0, len(ids), size):
            g = ids[q:q + size]; pt = [{"text": prompt % len(g)}]
            for i, k in enumerate(g):
                a = subprocess.run(["ffmpeg", "-v", "error", "-i", W[k], "-b:a", "96k", "-f", "mp3", "-"], capture_output=True).stdout; pt += [{"text": f"Clip {i + 1}:"}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(a).decode()}}]
            for a in range(8):
                m = ml[a % len(ml)]
                try:
                    r = urllib.request.Request(f"{API}/{m}:generateContent", data=json.dumps({"contents": [{"parts": pt}], "generationConfig": {"temperature": .2, "response_mime_type": "application/json"}}).encode(), headers=H)
                    j = json.loads(json.load(urllib.request.urlopen(r, timeout=120))["candidates"][0]["content"]["parts"][0]["text"]); j = j if isinstance(j, dict) else {"clips": j}
                    for c in j["clips"]: S[g[int(c["clip"]) - 1]].append([c["real"], c.get("why", ""), m])
                    break
                except Exception as e: print("GEM", m, str(e)[:60], flush=True); time.sleep(8)
    return S
