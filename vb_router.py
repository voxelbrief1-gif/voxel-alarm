"""VoxelBrief free-model router (stdlib only, cloud APIs only, nothing local).

Sends each TEXT job to the cheapest free cloud model that does it well, falls back when one
is over its limit, remembers which ones are used up for the day, and logs who did what.

Keys come from environment variables or a keys.env file (KEY=value lines):
  GROQ_API_KEY, GEMINI_API_KEY, OPENROUTER_API_KEY   (free)   ANTHROPIC_API_KEY (paid credit, last resort, only where a route lists it)
  keys.env path: $VB_KEYS, else ./keys.env, else ../tools/keys.env.  Keys are never printed or logged.

CLI
  python vb_router.py probe [--md router_probe.md]   which keys work + which models exist today (1 tiny call each)
  python vb_router.py run <job> <prompt.txt> [out.txt]   jobs: draft titles describe tags score qc brief
  python vb_router.py all <prompt.txt> [out.txt]         council: same question to 3 different free models
  python vb_router.py transcribe <audio.mp3> [out.json]  free Groq Whisper, word timestamps (QC transcript)
Python
  from vb_router import ask, ask_all;  text = ask("titles", prompt)
Claude stays for build-code fixes, final QC and decisions; this router only takes the cheap text jobs.
"""
import json, os, sys, time, csv, re, io, uuid, urllib.request, urllib.error
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.environ.get("VB_ROUTER_STATE", os.path.join(HERE, "router_state.json"))
LOG = os.environ.get("VB_ROUTER_LOG", os.path.join(HERE, "router_log.csv"))

# job -> providers in order (cheapest good first). "auto-*" = picked from the provider's live model list.
ROUTES = {
    "draft":    ["gemini:auto-flash", "groq:auto-reason", "groq:auto-big", "openrouter:auto-free"],
    "titles":   ["groq:auto-big", "gemini:auto-flash", "github:auto-gh", "openrouter:auto-free"],
    "describe": ["groq:auto-big", "gemini:auto-flash", "github:auto-gh", "openrouter:auto-free"],
    "tags":     ["groq:auto-small", "gemini:auto-flash-lite", "groq:auto-big", "github:auto-gh"],
    "score":    ["groq:auto-small", "gemini:auto-flash-lite", "github:auto-gh", "openrouter:auto-free"],
    "qc":       ["gemini:auto-flash", "groq:auto-reason", "openrouter:auto-free"],
    "brief":    ["groq:auto-big", "gemini:auto-flash", "github:auto-gh", "openrouter:auto-free", "anthropic:claude-haiku-5-5"],
    "council":  ["gemini:auto-flash", "groq:auto-reason", "github:auto-gh", "openrouter:auto-free"],
}
GROQ_PREFER = {"auto-big": ["llama-4-maverick", "llama-3.3-70b", "kimi-k2", "qwen3-32b", "gpt-oss-120b"],
               "auto-small": ["llama-3.1-8b", "llama-4-scout", "gpt-oss-20b", "qwen3-32b", "gemma"],
               "auto-reason": ["gpt-oss-120b", "deepseek-r1", "qwen3-32b", "kimi-k2"]}
GH_PREFER = ["gpt-5-mini", "gpt-4.1-mini", "gpt-4o-mini", "llama-3.3-70b", "mistral"]
GROQ_SKIP = r"whisper|guard|tts|playai|compound|allam|orpheus|distil|safeguard"
OR_PREFER = ["deepseek", "llama-3.3-70b", "qwen3", "gpt-oss", "gemma-3", "mistral"]
KEYNAMES = {"groq": "GROQ_API_KEY", "gemini": "GEMINI_API_KEY", "openrouter": "OPENROUTER_API_KEY", "anthropic": "ANTHROPIC_API_KEY", "github": "GITHUB_TOKEN"}


def _keys():
    k = {}
    for p in [os.environ.get("VB_KEYS"), os.path.join(os.getcwd(), "keys.env"), os.path.join(HERE, "keys.env"),
              os.path.join(os.path.dirname(HERE), "tools", "keys.env")]:
        if p and os.path.exists(p):
            for line in io.open(p, encoding="utf-8-sig"):
                if "=" in line and not line.strip().startswith("#"):
                    a, b = line.split("=", 1); k[a.strip()] = b.strip().strip('"').strip("'")
            break
    return {prov: _clean(os.environ.get(name) or k.get(name, ""), name) for prov, name in KEYNAMES.items()}


KEY_NOTES = {}
def _clean(v, name):
    """Tidy a pasted key: spaces/newlines, quotes, a 'NAME=' prefix. Never prints the key."""
    raw = v or ""
    v = raw.strip().strip('"').strip("'").strip()
    if "=" in v and v.split("=", 1)[0].strip().upper().endswith("KEY"):
        v = v.split("=", 1)[1].strip().strip('"').strip("'").strip()
    toks = v.split()
    if len(toks) > 1:
        v = max(toks, key=len)
    if v != raw:
        KEY_NOTES[name] = "cleaned (had extra spaces/quotes/name)"
    if any(ord(c) < 33 or ord(c) > 126 for c in v):
        KEY_NOTES[name] = "has odd characters, please paste again"
        v = "".join(c for c in v if 33 <= ord(c) <= 126)
    return v
KEYS = _keys()


def _load_state():
    try:
        s = json.load(open(STATE))
    except Exception:
        s = {}
    s.setdefault("blocked", {}); s.setdefault("models", {})
    return s
def _save_state(s):
    try: json.dump(s, open(STATE, "w"), indent=1)
    except Exception: pass

def _log(job, target, ok, secs, n_in, n_out, note=""):
    new = not os.path.exists(LOG)
    try:
        with open(LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new: w.writerow(["utc", "job", "provider:model", "ok", "secs", "chars_in", "chars_out", "note"])
            w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), job, target, int(ok), round(secs, 1), n_in, n_out, note[:120]])
    except Exception:
        pass


class Limit(Exception): pass          # rate/day limit: try next, remember
class Skip(Exception): pass           # key/model problem: try next


def _http(url, body=None, headers=None, timeout=120, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    h = {"User-Agent": "vb-router/1.0"}
    if data is not None: h["Content-Type"] = ctype
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if data is not None else "GET")
    try:
        for hv in h.values(): str(hv).encode("latin-1")
        if any(c in str(hv) for hv in h.values() for c in "\r\n"): raise ValueError
    except (ValueError, UnicodeEncodeError):
        raise Skip("key format looks wrong (paste just the key)")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            txt = r.read().decode("utf-8", "replace")
        try:
            return json.loads(txt)
        except ValueError:
            if not txt.strip(): raise Skip("empty reply")
            return {"_raw": txt}
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")[:400]
        if e.code == 429:
            raise Limit(("day " if re.search(r"per.?day|daily|RPD|PerDay|free-models-per-day|quota", msg, re.I) else "min ") + msg[:160])
        if e.code in (401, 403): raise Skip("key not accepted (%d)" % e.code)
        if e.code in (400, 404) and re.search(r"model|not found|decommission|does not exist", msg, re.I): raise Skip("model missing: " + msg[:120])
        if e.code >= 500: raise Skip("server %d" % e.code)
        raise Skip("http %d: %s" % (e.code, msg[:120]))
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Skip("network: %s" % type(e).__name__)


def _resolve(prov, model, st):
    """auto-flash / auto-flash-lite / auto-free -> a real model name from today's live list (cached per day)."""
    if not model.startswith("auto-"): return model
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d"); ck = prov + ":" + model
    if st["models"].get(ck, {}).get("day") == day: return st["models"][ck]["name"]
    name = None
    if prov == "gemini":
        r = _http("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", headers={"x-goog-api-key": KEYS["gemini"]})
        names = [m["name"].split("/")[-1] for m in r.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
        want_lite = model == "auto-flash-lite"
        c = [n for n in names if "flash" in n and (("lite" in n) == want_lite)
             and not re.search(r"image|tts|live|audio|thinking|exp|preview|latest|\d{3}$", n)]
        if not c:  # allow preview if nothing stable
            c = [n for n in names if "flash" in n and (("lite" in n) == want_lite) and not re.search(r"image|tts|live|audio", n)]
        ver = lambda n: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", n)[:1]] or [0]
        name = sorted(c, key=ver)[-1] if c else None
    elif prov == "groq":
        r = _http("https://api.groq.com/openai/v1/models", headers={"Authorization": "Bearer " + KEYS["groq"]})
        ids = [m["id"] for m in r.get("data", []) if m.get("active", True) and not re.search(GROQ_SKIP, m["id"], re.I)]
        st["groq_ids"] = sorted(ids)
        for p in GROQ_PREFER.get(model, []):
            hit = [i for i in ids if p in i]
            if hit: name = sorted(hit)[-1]; break
        name = name or (sorted(ids)[0] if ids else None)
    elif prov == "github":   # catalog needs extra auth; use a fixed list of small free models, tried in order
        cands = ["openai/" + m for m in GH_PREFER[:3]]
        st["models"][ck + ":cands"] = {"day": day, "names": cands}
        name = cands[0]
    elif prov == "openrouter":
        r = _http("https://openrouter.ai/api/v1/models")
        free = [m["id"] for m in r.get("data", []) if m["id"].endswith(":free") and not re.search(r"tool|vision|-vl|image|audio|embed", m["id"], re.I)
                and (m.get("architecture") or {}).get("output_modalities", ["text"]) == ["text"]]
        ordered = [f for p in OR_PREFER for f in free if p in f] + free
        cands = list(dict.fromkeys(ordered))[:5]
        st["models"][ck + ":cands"] = {"day": day, "names": cands}
        name = cands[0] if cands else None
    if not name: raise Skip("no %s model for %s today" % (prov, model))
    st["models"][ck] = {"day": day, "name": name}; _save_state(st)
    return name


def _call(prov, model, prompt, system, max_tokens):
    if prov in ("groq", "openrouter", "github"):
        url = {"groq": "https://api.groq.com/openai/v1/chat/completions",
               "openrouter": "https://openrouter.ai/api/v1/chat/completions",
               "github": "https://models.github.ai/inference/chat/completions"}[prov]
        msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        body = {"model": model, "messages": msgs, "max_tokens": max_tokens, "temperature": 0.7}
        if re.search(r"gpt-oss|r1|qwen3|reason", model):   # thinking models spend tokens before answering
            body["max_tokens"] = max(max_tokens, 1500)
            if prov == "groq" and "gpt-oss" in model: body["reasoning_effort"] = "low"
        r = _http(url, body, {"Authorization": "Bearer " + KEYS[prov]})
        if "_raw" in r:   # some endpoints answer as a stream or plain text
            parts = []
            for line in r["_raw"].splitlines():
                if line.startswith("data:") and "{" in line:
                    try: parts.append(json.loads(line[5:])["choices"][0].get("delta", {}).get("content") or "")
                    except Exception: pass
            out = ("".join(parts) or r["_raw"]).strip()
            if out.startswith("<"): raise Skip("reply was a web page")
            if not out: raise Skip("empty answer")
            return out
        out = (r["choices"][0]["message"].get("content") or "").strip()
        if not out: raise Skip("empty answer")
        return out
    if prov == "gemini":
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": {"maxOutputTokens": max_tokens}}
        if system: body["systemInstruction"] = {"parts": [{"text": system}]}
        r = _http("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model, body,
                  {"x-goog-api-key": KEYS["gemini"]})
        return "".join(p.get("text", "") for p in r["candidates"][0]["content"].get("parts", []))
    if prov == "anthropic":
        body = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]}
        if system: body["system"] = system
        r = _http("https://api.anthropic.com/v1/messages", body, {"x-api-key": KEYS["anthropic"], "anthropic-version": "2023-06-01"})
        return "".join(b.get("text", "") for b in r.get("content", []))
    raise Skip("unknown provider " + prov)


def _call_any(prov, model, st, prompt, system, max_tokens):
    """Call one target; for OpenRouter auto-free try up to 5 free models (some return nothing). Returns (text, real_model)."""
    real = _resolve(prov, model, st)
    names = [real]
    if prov in ("openrouter", "github") and model.startswith("auto-"):
        names = st["models"].get("%s:%s:cands" % (prov, model), {}).get("names") or [real]
    last = None
    for n in names:
        try:
            out = _call(prov, n, prompt, system, max_tokens)
            if n != real:
                st["models"]["%s:%s" % (prov, model)]["name"] = n; _save_state(st)
            return out, n
        except Skip as e:
            last = e
    raise last or Skip("no model answered")


def _blocked(st, prov):
    b = st["blocked"].get(prov)
    return b and time.time() < b

def _next_reset(kind):
    if kind == "min": return time.time() + 120
    return time.time() + 6 * 3600   # day limits reset at different hours per provider; retry after 6 h


def ask(job, prompt, system="", max_tokens=2000, route=None, verbose=True):
    """Returns (text, 'provider:model'). Raises RuntimeError if every provider failed."""
    st = _load_state(); errs = []
    for target in (route or ROUTES[job]):
        prov, model = target.split(":", 1)
        if not KEYS.get(prov): errs.append(prov + ": no key"); continue
        if _blocked(st, prov): errs.append(prov + ": limit, resting"); continue
        t0 = time.time()
        try:
            out, m = _call_any(prov, model, st, prompt, system, max_tokens)
            if not out.strip(): raise Skip("empty answer")
            _log(job, prov + ":" + m, True, time.time() - t0, len(prompt), len(out))
            if verbose: print("[router] %s -> %s:%s" % (job, prov, m), file=sys.stderr)
            return out, prov + ":" + m
        except Limit as e:
            st["blocked"][prov] = _next_reset(str(e)[:3].strip()); _save_state(st)
            _log(job, target, False, time.time() - t0, len(prompt), 0, "limit " + str(e)); errs.append(prov + ": limit")
        except Skip as e:
            _log(job, target, False, time.time() - t0, len(prompt), 0, str(e)); errs.append(prov + ": " + str(e)[:60])
    raise RuntimeError("all providers failed for %s: %s" % (job, "; ".join(errs)))


def ask_all(prompt, system="", max_tokens=2500):
    """Council: same question to each provider in the council route; returns [(provider:model, text)]."""
    res = []
    for target in ROUTES["council"]:
        try: res.append(ask("council", prompt, system, max_tokens, route=[target])[::-1])
        except RuntimeError as e: print("[router] council skip:", e, file=sys.stderr)
    return res


def transcribe(path, model="whisper-large-v3-turbo"):
    """Free Groq Whisper (file must be < 25 MB; use a 64k mp3 of the VO/final). Word timestamps for QC."""
    if not KEYS["groq"]: raise RuntimeError("no GROQ_API_KEY")
    b = uuid.uuid4().hex; parts = []
    for k, v in (("model", model), ("response_format", "verbose_json"), ("timestamp_granularities[]", "word"), ("timestamp_granularities[]", "segment")):
        parts.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode())
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"%s\"\r\nContent-Type: application/octet-stream\r\n\r\n" % (b, os.path.basename(path))).encode())
    parts.append(open(path, "rb").read()); parts.append(("\r\n--%s--\r\n" % b).encode())
    t0 = time.time()
    r = _http("https://api.groq.com/openai/v1/audio/transcriptions", raw=b"".join(parts),
              headers={"Authorization": "Bearer " + KEYS["groq"]}, ctype="multipart/form-data; boundary=" + b, timeout=300)
    _log("transcribe", "groq:" + model, True, time.time() - t0, os.path.getsize(path), len(r.get("text", "")))
    return r


def probe(md=None):
    st = _load_state(); rows = []
    for prov in ("groq", "gemini", "github", "openrouter", "anthropic"):
        if not KEYS.get(prov): rows.append((prov, "no key", "-")); continue
        targets = sorted({t.split(":", 1)[1] for r in ROUTES.values() for t in r if t.startswith(prov + ":")})
        for m in targets:
            try:
                out, real = _call_any(prov, m, st, "Reply with the single word OK.", "", 60)
                rows.append((prov, real, "OK" if "ok" in out.lower() else "answered: " + out[:30].replace("\n", " ")))
            except (Limit, Skip) as e:
                rows.append((prov, m, "FAIL " + str(e)[:80].replace("|", "/")))
            except Exception as e:
                rows.append((prov, m, "FAIL %s" % type(e).__name__))
    if st.get("groq_ids"): rows.append(("groq list", ", ".join(st["groq_ids"])[:300], "-"))
    for name, note in KEY_NOTES.items():
        rows.append((name, "-", note))
    txt = "# Router probe %s UTC\n\n| provider | model | result |\n|---|---|---|\n" % datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    txt += "\n".join("| %s | %s | %s |" % r for r in rows) + "\n"
    print(txt)
    if md: io.open(md, "w", encoding="utf-8").write(txt)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); sys.exit(0)
    if a[0] == "probe": probe(a[2] if len(a) > 2 and a[1] == "--md" else None)
    elif a[0] == "run":
        text, who = ask(a[1], io.open(a[2], encoding="utf-8").read())
        (io.open(a[3], "w", encoding="utf-8").write(text) if len(a) > 3 else print(text))
    elif a[0] == "all":
        out = "\n\n".join("===== %s =====\n%s" % (w, t) for w, t in ask_all(io.open(a[1], encoding="utf-8").read()))
        (io.open(a[2], "w", encoding="utf-8").write(out) if len(a) > 2 else print(out))
    elif a[0] == "transcribe":
        r = transcribe(a[1]); s = json.dumps(r, indent=1)
        (io.open(a[2], "w", encoding="utf-8").write(s) if len(a) > 2 else print(s))
    else: print(__doc__)
