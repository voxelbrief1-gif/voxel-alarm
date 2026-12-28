#!/usr/bin/env python3
"""VoxelBrief free research helper (Dec 17 2026) - replaces vidIQ/TubeAlfred for daily topic checks.
Only Python's standard library is needed (transcripts optionally need: pip install youtube-transcript-api, MIT).

    python free_research.py "gta 6 trailer 3" "witcher 4"          # demand + top videos for each topic
    python free_research.py --trending                               # what the US is searching right now (Google Trends RSS)
    python free_research.py "gta 6 trailer 3" --transcripts 3        # + transcripts of the top 3 videos (reference blueprint)

What each part uses (all free):
  - YouTube search suggestions (suggestqueries.google.com, unofficial, 1 call/sec) -> what people type; many long suggestions = demand
  - Google Trends "trending now" RSS (trends.google.com/trending/rss?geo=US) -> safe to poll, no browser (pytrends is dead)
  - YouTube Data API v3 (env YOUTUBE_API_KEY, 10,000 units/day free; one search = 100 units) -> top videos, views/day, top comments
  - youtube-transcript-api -> works from a home IP (laptop); YouTube blocks cloud IPs (GitHub Actions, Colab) -> skipped there
vidIQ only for exact search-volume numbers on a big topic (user rule, Dec 17).
Output: prints a short report and writes research_<date>.json next to this file.
NOT yet run on a real network (the cloud sandbox that wrote it cannot reach these hosts) - first real run = next research step.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

YT = os.environ.get("YOUTUBE_API_KEY", "")
UA = {"User-Agent": "Mozilla/5.0 (research script)"}


def get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read()


def suggestions(q):
    url = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode({"client": "firefox", "ds": "yt", "q": q, "hl": "en", "gl": "us"})
    try:
        data = json.loads(get(url).decode("utf-8", "ignore"))
        return data[1] if len(data) > 1 else []
    except Exception as e:
        return ["(suggest failed: %s)" % str(e)[:80]]
    finally:
        time.sleep(1.0)


def trending_us():
    try:
        root = ET.fromstring(get("https://trends.google.com/trending/rss?geo=US"))
    except Exception as e:
        return [("(trends failed: %s)" % str(e)[:80], "")]
    ns = {"ht": "https://trends.google.com/trending/rss"}
    out = []
    for it in root.iter("item"):
        t = (it.findtext("title") or "").strip()
        tr = it.findtext("ht:approx_traffic", default="", namespaces=ns)
        out.append((t, tr))
    return out


GAME_WORDS = re.compile(r"game|gta|xbox|playstation|ps5|ps6|nintendo|switch|steam|trailer|zelda|mario|pokemon|witcher|elden|"
                        r"call of duty|cod|fortnite|minecraft|roblox|valorant|battlefield|starfield|halo|ea|ubisoft|rockstar|bethesda", re.I)


def yt_top(q, n=5):
    if not YT:
        return [], "no YOUTUBE_API_KEY"
    try:
        s = json.loads(get("https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(
            {"part": "snippet", "q": q, "type": "video", "order": "relevance", "maxResults": n, "regionCode": "US", "key": YT})))
        ids = [it["id"]["videoId"] for it in s.get("items", [])]
        if not ids:
            return [], ""
        v = json.loads(get("https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode(
            {"part": "snippet,statistics", "id": ",".join(ids), "key": YT})))
        now = datetime.now(timezone.utc); rows = []
        for it in v.get("items", []):
            pub = datetime.fromisoformat(it["snippet"]["publishedAt"].replace("Z", "+00:00"))
            days = max(0.25, (now - pub).total_seconds() / 86400)
            views = int(it["statistics"].get("viewCount", 0))
            rows.append({"id": it["id"], "title": it["snippet"]["title"], "channel": it["snippet"]["channelTitle"],
                         "views": views, "days": round(days, 1), "views_per_day": int(views / days)})
        return sorted(rows, key=lambda r: -r["views_per_day"]), ""
    except Exception as e:
        return [], str(e)[:120]


def top_comments(vid, n=5):
    if not YT:
        return []
    try:
        j = json.loads(get("https://www.googleapis.com/youtube/v3/commentThreads?" + urllib.parse.urlencode(
            {"part": "snippet", "videoId": vid, "order": "relevance", "maxResults": n, "textFormat": "plainText", "key": YT})))
        return [it["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:200] for it in j.get("items", [])]
    except Exception:
        return []


def transcript(vid):
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except ImportError:
        return "(pip install youtube-transcript-api on the laptop)"
    if os.environ.get("GITHUB_ACTIONS") or os.environ.get("COLAB_RELEASE_TAG"):
        return "(skipped: YouTube blocks cloud IPs - run on the laptop)"
    try:
        fx = YouTubeTranscriptApi().fetch(vid, languages=["en", "en-US"])
        return " ".join(s.text for s in fx)
    except Exception as e:
        return "(no transcript: %s)" % str(e)[:100]


def main():
    args = sys.argv[1:]
    ntr = 0
    if "--transcripts" in args:
        k = args.index("--transcripts")
        ntr = int(args[k + 1]) if k + 1 < len(args) and args[k + 1].isdigit() else 2
        args = args[:k] + args[k + 2 if k + 1 < len(args) and args[k + 1].isdigit() else k + 1:]
    report = {"date": datetime.now(timezone.utc).isoformat(), "topics": {}}
    if "--trending" in args or not [a for a in args if not a.startswith("--")]:
        tr = trending_us(); report["trending_us"] = tr
        games = [t for t in tr if GAME_WORDS.search(t[0])]
        print("US trending now (%d), gaming-looking: %s" % (len(tr), ", ".join("%s %s" % t for t in games[:10]) or "none"))
    for q in [a for a in args if not a.startswith("--")]:
        only = q.startswith("S:"); q = q[2:] if only else q   # S: = suggestions only, no API quota
        sug = suggestions(q)
        top, err = ([], "") if only else yt_top(q)
        t = {"suggestions": sug, "top": top, "error": err}
        print("\n== %s" % q)
        print("  suggestions (%d): %s" % (len(sug), "; ".join(sug[:14])))
        for r in top[:5]:
            print("  %7d/day  %s  [%s, %.0fd]" % (r["views_per_day"], r["title"][:70], r["channel"][:20], r["days"]))
        if err:
            print("  YouTube API:", err)
        if top:
            t["comments"] = top_comments(top[0]["id"])
            for c in t["comments"][:3]:
                print("  comment:", c[:120])
        if ntr:
            t["transcripts"] = {r["id"]: transcript(r["id"]) for r in top[:ntr]}
            for vid, tx in t["transcripts"].items():
                print("  transcript %s: %d words" % (vid, len(tx.split())))
        report["topics"][q] = t
    outp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "research_%s.json" % datetime.now().strftime("%Y-%m-%d"))
    json.dump(report, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nsaved:", outp)


if __name__ == "__main__":
    main()
