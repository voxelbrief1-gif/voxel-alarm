#!/usr/bin/env python3
"""Backup A.I. video check for when Gemini is out of quota.
Usage: view_backup.py video.mp4 out.json
Takes 14 frames + Groq Whisper transcript, asks a free vision model
(Groq -> OpenRouter free -> GitHub Models) for a 0-10 score and faults.
Prints only scores and fault lines (the repo is public)."""
import base64, glob, json, os, subprocess, sys, tempfile, time, urllib.request

V, OUT = sys.argv[1], sys.argv[2]
N = 14
K = {k: os.environ.get(k, "").strip() for k in ("GROQ_API_KEY", "OPENROUTER_API_KEY", "GITHUB_TOKEN")}


def http(url, body=None, headers=None, raw=None, ctype="application/json", timeout=180):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    h = {"User-Agent": "vb-check/1.0"}
    if data is not None:
        h["Content-Type"] = ctype
    h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
        return json.loads(r.read())


def dur(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True).stdout
    return float(o.strip() or 0)


tmp = tempfile.mkdtemp()
d = dur(V)
frames = []
for i in range(N):
    t = d * (i + 0.5) / N
    f = f"{tmp}/f{i:02d}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", V, "-frames:v", "1",
                    "-vf", "scale=360:-2", "-q:v", "5", f, "-y"], check=True)
    frames.append((t, f))
subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "48k",
                f"{tmp}/a.mp3", "-y"], check=True)

# transcript with word-level gaps (Groq Whisper, free)
text, gaps = "", []
if K["GROQ_API_KEY"]:
    b = "----vbcheck"
    audio = open(f"{tmp}/a.mp3", "rb").read()
    parts = []
    for k, v in (("model", "whisper-large-v3-turbo"), ("response_format", "verbose_json"),
                 ("timestamp_granularities[]", "word")):
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode() + audio + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    try:
        tr = http("https://api.groq.com/openai/v1/audio/transcriptions", raw=b"".join(parts),
                  headers={"Authorization": "Bearer " + K["GROQ_API_KEY"]}, ctype=f"multipart/form-data; boundary={b}")
        text = tr.get("text", "").strip()
        w = tr.get("words") or []
        gaps = [round(w[i + 1]["start"] - w[i]["end"], 2) for i in range(len(w) - 1) if w[i + 1]["start"] - w[i]["end"] > 0.7]
    except Exception as e:
        print("transcript failed:", type(e).__name__)

PROMPT = (f"You review a vertical YouTube Short ({d:.1f} s) for a PS5/PC fix channel made in realistic 3D. "
          f"You get {N} frames in time order (timestamps given) and the voice-over text.\n"
          f"Voice-over: {text[:2500]}\nSilences over 0.7 s in the voice: {gaps[:12]}\n"
          "Judge like a viewer: hook in the first 2 s, does each frame show what is said, realism (no cartoon look, "
          "no broken hands/faces, no floating objects), text readable and not cut off, frozen or repeated frames, "
          "does the last frame loop into the first. Reply ONLY JSON: "
          '{"score": 0-10 number, "hook": 0-10, "visual_match": 0-10, "realism": 0-10, '
          '"faults": ["at X s: problem -> fix", ...max 8]}')


def content(fmt):
    c = [{"type": "text", "text": PROMPT}]
    for t, f in frames:
        c.append({"type": "text", "text": f"frame at {t:.1f} s"})
        c.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(open(f, "rb").read()).decode()}})
    return c


def groq():
    ms = [m["id"] for m in http("https://api.groq.com/openai/v1/models", headers={"Authorization": "Bearer " + K["GROQ_API_KEY"]})["data"]]
    vis = [m for m in ms if "scout" in m or "maverick" in m or "vision" in m]
    if not vis:
        raise RuntimeError("no groq vision model")
    # Groq allows max 5 images per request: send 5 evenly spread frames
    sel = [frames[i] for i in (0, 3, 7, 10, 13)]
    c = [{"type": "text", "text": PROMPT.replace(f"{N} frames", "5 frames")}]
    for t, f in sel:
        c.append({"type": "text", "text": f"frame at {t:.1f} s"})
        c.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(open(f, "rb").read()).decode()}})
    r = http("https://api.groq.com/openai/v1/chat/completions", {"model": vis[0], "messages": [{"role": "user", "content": c}],
             "temperature": 0.2}, {"Authorization": "Bearer " + K["GROQ_API_KEY"]})
    return vis[0], r["choices"][0]["message"]["content"]


def openrouter():
    ms = http("https://openrouter.ai/api/v1/models")["data"]
    vis = [m["id"] for m in ms if m["id"].endswith(":free") and "image" in (m.get("architecture", {}).get("input_modalities") or [])]
    if not vis:
        raise RuntimeError("no free vision model")
    pref = sorted(vis, key=lambda x: (0 if ("qwen" in x and "vl" in x) or "gemma-3" in x or "llama-4" in x else 1))
    last = None
    for m in pref[:4]:
        try:
            r = http("https://openrouter.ai/api/v1/chat/completions", {"model": m, "messages": [{"role": "user", "content": content(1)}],
                     "temperature": 0.2}, {"Authorization": "Bearer " + K["OPENROUTER_API_KEY"]})
            return m, r["choices"][0]["message"]["content"]
        except Exception as e:
            last = e
    raise last


def ghmodels():
    r = http("https://models.github.ai/inference/chat/completions", {"model": "openai/gpt-4.1-mini",
             "messages": [{"role": "user", "content": content(1)}], "temperature": 0.2},
             {"Authorization": "Bearer " + K["GITHUB_TOKEN"]})
    return "github:gpt-4.1-mini", r["choices"][0]["message"]["content"]


def parse(s):
    s = s[s.find("{"): s.rfind("}") + 1]
    return json.loads(s)


res = {"duration": round(d, 1), "voice_gaps": gaps, "tries": []}
order = [("groq", groq, "GROQ_API_KEY"), ("openrouter", openrouter, "OPENROUTER_API_KEY"), ("github", ghmodels, "GITHUB_TOKEN")]
only = os.environ.get("ONLY", "")
for name, fn, key in order:
    if only and name not in only.split(","):
        continue
    if not K[key]:
        res["tries"].append({"p": name, "err": "no key"}); continue
    t0 = time.time()
    try:
        m, txt = fn()
        j = parse(txt)
        res["tries"].append({"p": name, "model": m, "secs": round(time.time() - t0, 1), **j})
        if not only:
            break
    except Exception as e:
        res["tries"].append({"p": name, "err": f"{type(e).__name__}: {str(e)[:120]}", "secs": round(time.time() - t0, 1)})
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1))
