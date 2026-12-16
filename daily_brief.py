"""VoxelBrief daily brief (free, runs in GitHub Actions of voxel-alarm).
Reads digest.md (+ competitors.md, covered.txt if present), measures YouTube
demand/supply per story with the free YouTube Data API, scores /100, optionally
asks ONE cheap LLM call (Haiku via ANTHROPIC_API_KEY, else Gemini via
GEMINI_API_KEY) for search keyword + angle, writes daily_brief.md and posts the
top 3 to Discord (DISCORD_WEBHOOK). Every part is optional: missing keys = skip.
Quota: ~101 units per story searched (search 100 + videos 1); 12 stories ~1.2K of 10K/day."""
import json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

YT = os.environ.get("YOUTUBE_API_KEY", "")
ANT = os.environ.get("ANTHROPIC_API_KEY", "")
GEM = os.environ.get("GEMINI_API_KEY", "")
HOOK = os.environ.get("DISCORD_WEBHOOK", "")
ANT_MODEL = os.environ.get("BRIEF_ANT_MODEL", "claude-haiku-5-5")
GEM_MODEL = os.environ.get("BRIEF_GEM_MODEL", "gemini-2.5-flash")
MAX_STORIES = int(os.environ.get("BRIEF_MAX", "12"))
SKIP = re.compile(r"(nyt|connections hints|wordle|crossword|airpods|harry potter|alien movie|channing tatum|apple )", re.I)
TAG_BONUS = {"REWARD": 6, "SALE": 4, "LEAK": 5, "CONTROVERSY": 5, "PROBLEM->FIX": 4, "TRAILER": 3, "LAUNCH": 3, "AWARDS": 2, "STREAMER": 2}
NOW = datetime.now(timezone.utc)


def http_json(url, data=None, headers=None, timeout=40):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def parse_digest(text):
    stories, free = [], []
    sec = ""
    for line in text.splitlines():
        if line.startswith("## "):
            sec = line[3:].lower()
            continue
        m = re.match(r"- \[(\d+)\] (.+?) \| (.+?) \| (.*)$", line)
        if m and "stories" in sec:
            title = m.group(2).strip()
            if SKIP.search(title):
                continue
            tags = [t for t in m.group(4).split(",") if t.strip() not in ("", "-")]
            stories.append({"sites": int(m.group(1)), "title": title, "src": m.group(3).strip(), "tags": tags})
        elif line.startswith("- ") and ("free" in sec or "steam" in sec):
            free.append(f"{sec.title()}: {line[2:].strip()}")
    stories.sort(key=lambda s: (-s["sites"], -len(s["tags"])))
    return stories, free


def default_kw(title):
    t = re.sub(r"\s[-|:]\s.*$", "", title)
    t = re.sub(r"[^\w\s']", " ", t)
    words = [w for w in t.split() if w.lower() not in {"the", "a", "an", "is", "are", "to", "of", "for", "in", "on", "and", "says", "its", "it's"}]
    return " ".join(words[:5]).lower()


def llm(stories):
    """One call: keyword + 1-line angle + US fit 0-15 per story. Returns list or None."""
    if not (ANT or GEM or os.environ.get("GROQ_API_KEY") or os.environ.get("OPENROUTER_API_KEY")):
        return None
    lines = "\n".join(f"{i}. {s['title']} [{','.join(s['tags'])}]" for i, s in enumerate(stories))
    prompt = ("You help a faceless US gaming-news YouTube channel. For each headline give: kw = the 2-5 word phrase US gamers "
              "would type in YouTube search; angle = one plain-English line on what the viewer gets (fix, free item, buy-or-wait, "
              "what it means for THEIR game), no hype words; us = US-gamer interest 0-15; gaming = true if it is about games/gaming "
              "hardware/deals (not movies/TV/other). Reply ONLY a JSON list of objects {i,kw,angle,us,gaming}.\n" + lines)
    try:
        try:  # free models first (Groq/Gemini/OpenRouter), Anthropic only as last resort
            import vb_router
            txt, who = vb_router.ask("brief", prompt, max_tokens=2500)
            print("LLM:", who, file=sys.stderr)
            m = re.search(r"\[.*\]", txt, re.S)
            if m:
                return json.loads(m.group(0))
        except Exception as e:
            print("router skipped:", str(e)[:150], file=sys.stderr)
        if ANT:
            r = http_json("https://api.anthropic.com/v1/messages",
                          {"model": ANT_MODEL, "max_tokens": 2000, "messages": [{"role": "user", "content": prompt}]},
                          {"x-api-key": ANT, "anthropic-version": "2023-06-01"})
            txt = "".join(b.get("text", "") for b in r.get("content", []))
        else:
            r = http_json(f"https://generativelanguage.googleapis.com/v1beta/models/{GEM_MODEL}:generateContent?key={GEM}",
                          {"contents": [{"parts": [{"text": prompt}]}]})
            txt = r["candidates"][0]["content"]["parts"][0]["text"]
        m = re.search(r"\[.*\]", txt, re.S)
        return json.loads(m.group(0)) if m else None
    except Exception as e:  # never break the brief
        print("LLM skipped:", type(e).__name__, file=sys.stderr)
        return None


def yt_demand(kw):
    """Same-topic videos in last 48 h: count (supply) + best views/hour (demand)."""
    if not YT:
        return None
    after = (NOW - timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
    q = urllib.parse.urlencode({"part": "id", "q": kw, "type": "video", "maxResults": 25, "order": "viewCount",
                                "publishedAfter": after, "regionCode": "US", "relevanceLanguage": "en", "key": YT})
    try:
        ids = [it["id"]["videoId"] for it in http_json("https://www.googleapis.com/youtube/v3/search?" + q).get("items", [])]
        if not ids:
            return {"count": 0, "vph": 0, "top": ""}
        q2 = urllib.parse.urlencode({"part": "statistics,snippet", "id": ",".join(ids), "key": YT})
        best, top = 0.0, ""
        for it in http_json("https://www.googleapis.com/youtube/v3/videos?" + q2).get("items", []):
            pub = datetime.fromisoformat(it["snippet"]["publishedAt"].replace("Z", "+00:00"))
            hrs = max((NOW - pub).total_seconds() / 3600, 1)
            vph = int(it["statistics"].get("viewCount", 0)) / hrs
            if vph > best:
                best, top = vph, it["snippet"]["title"][:70]
        return {"count": len(ids), "vph": int(best), "top": top}
    except Exception as e:
        print("YT skipped for", kw, type(e).__name__, file=sys.stderr)
        return None


def score(s):
    fresh = min(20, 6 + s["sites"] * 3)                       # freshness/hotness 20
    tag = min(10, sum(TAG_BONUS.get(t.strip(), 0) for t in s["tags"]))
    d = s.get("yt")
    if d:
        demand = min(30, int(d["vph"] ** 0.5 / 2))            # 900 v/h ~ 15, 3600 v/h = 30
        gap = 25 if d["count"] < 5 else 18 if d["count"] < 12 else 10 if d["count"] < 25 else 5
    else:
        demand, gap = 10, 12                                   # unknown = neutral
    us = s.get("us", 8)
    return min(100, fresh + tag + demand + gap + us)


def main():
    digest = open("digest.md", encoding="utf-8").read() if os.path.exists("digest.md") else ""
    covered = open("covered.txt", encoding="utf-8").read().lower() if os.path.exists("covered.txt") else ""
    stories, free = parse_digest(digest)
    stories = stories[:MAX_STORIES]
    extra = llm(stories) or []
    for e in extra:
        try:
            s = stories[int(e["i"])]
        except Exception:
            continue
        s["kw"], s["angle"], s["us"], s["gaming"] = e.get("kw"), e.get("angle", ""), int(e.get("us", 8)), e.get("gaming", True)
    stories = [s for s in stories if s.get("gaming", True)]
    for s in stories:
        s["kw"] = s.get("kw") or default_kw(s["title"])
        s["yt"] = yt_demand(s["kw"])
        s["repeat"] = bool(covered) and s["kw"].split()[0] in covered and s["kw"] in covered
        s["score"] = score(s)
    stories.sort(key=lambda s: -s["score"])

    ist = NOW + timedelta(hours=5, minutes=30)
    out = [f"# VoxelBrief daily brief ({ist:%Y-%m-%d %H:%M} IST)", "",
           "Score /100 = hotness 20 + tags 10 + YouTube demand 30 + gap 25 + US fit 15. 80+ make, 60-79 Short/new angle, <60 skip.",
           "Demand = best views/hour of same-topic videos in last 48 h; supply = how many such videos.", "",
           "| # | Score | Story | Search keyword | Same-topic videos 48h | Best views/h | Tags |", "|---|---|---|---|---|---|---|"]
    for i, s in enumerate(stories, 1):
        d = s["yt"] or {}
        rep = " (COVERED?)" if s["repeat"] else ""
        out.append(f"| {i} | {s['score']} | {s['title'][:80]}{rep} | {s['kw']} | {d.get('count','?')} | {d.get('vph','?')} | {','.join(s['tags']) or '-'} |")
    out += ["", "## Top 3 angles"]
    for s in stories[:3]:
        out.append(f"- **{s['title'][:90]}** ({s['score']}): {s.get('angle') or 'angle: Claude decides'}"
                   + (f" | top rival now: {s['yt']['top']}" if s.get("yt") and s["yt"].get("top") else ""))
    out += ["", "## Free right now (from digest)"] + [f"- {f}" for f in free] if free else []
    out += ["", "Competitors: see competitors.md. Sources per story: digest.md."]
    open("daily_brief.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out[:12]))
    if HOOK and stories:
        msg = "**Daily brief**\n" + "\n".join(f"{s['score']} - {s['title'][:90]}" for s in stories[:3]) + "\ncheck karo: daily_brief.md"
        try:
            http_json(HOOK, {"content": msg[:1900]})
        except Exception as e:
            print("Discord skipped:", type(e).__name__, file=sys.stderr)


if __name__ == "__main__":
    main()
