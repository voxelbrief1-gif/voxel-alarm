import json, os, re, sys, time, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

FEEDS = {
    "IGN": "https://feeds.feedburner.com/ign/all",
    "GameSpot": "https://www.gamespot.com/feeds/news/",
    "Kotaku": "https://kotaku.com/rss",
    "PC Gamer": "https://www.pcgamer.com/rss/",
    "VGC": "https://www.videogameschronicle.com/feed/",
    "Eurogamer": "https://www.eurogamer.net/feed",
    "Insider Gaming": "https://insider-gaming.com/feed/",
    "Dexerto": "https://www.dexerto.com/feed/",
    "GamesRadar": "https://www.gamesradar.com/rss/",
    "Push Square": "https://www.pushsquare.com/feeds/latest",
    "Pure Xbox": "https://www.purexbox.com/feeds/latest",
    "Nintendo Life": "https://www.nintendolife.com/feeds/latest",
    "Google News": "https://news.google.com/rss/search?q=video+games+when:4h&hl=en-US&gl=US&ceid=US:en",
}
TRENDS = "https://trends.google.com/trending/rss?geo=US"
GAME_TERMS = ["gta", "fortnite", "nintendo", "switch 2", "xbox", "playstation", "ps5", "ps6", "steam", "zelda",
              "pokemon", "minecraft", "roblox", "call of duty", "valve", "elden ring", "game awards", "mario",
              "battlefield", "rockstar", "sony", "bethesda", "witcher", "cyberpunk", "hollow knight", "valorant"]
URGENT = ["confirmed", "leak", "leaked", "delayed", "cancel", "shut down", "shutting down", "officially",
          "breaking", "revealed", "release date", "banned", "layoffs"]
STOP = set("the a an and or of to in on for with is are was be as at by from this that it its new how why what when "
           "will can has have after before into over more about out up you your all not but says say just now game games "
           "gaming report reportedly rumor rumour".split())
WINDOW = 4 * 3600
COOLDOWN = 24 * 3600
MAX_ALERTS = 3
UA = {"User-Agent": "Mozilla/5.0 (VoxelBriefAlarm)"}


def fetch(url):
    try:
        req = urllib.request.Request(url, headers=UA)
        return urllib.request.urlopen(req, timeout=25).read()
    except Exception as e:
        print("feed fail", url, e)
        return None


def tokens(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP and len(w) > 2}


def items():
    now = time.time()
    out = []
    for site, url in FEEDS.items():
        raw = fetch(url)
        if not raw:
            continue
        try:
            root = ET.fromstring(raw)
        except Exception:
            continue
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            pd = it.findtext("pubDate")
            try:
                ts = parsedate_to_datetime(pd).timestamp() if pd else now
            except Exception:
                ts = now
            if title and now - ts <= WINDOW:
                out.append((site, title, tokens(title)))
    return out


def cluster(its):
    parent = list(range(len(its)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(its)):
        for j in range(i + 1, len(its)):
            if its[i][0] == its[j][0]:
                continue
            a, b = its[i][2], its[j][2]
            shared = a & b
            if len(shared) >= 3 or (len(shared) >= 2 and len(shared) / max(1, len(a | b)) >= 0.3):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(its)):
        groups.setdefault(find(i), []).append(its[i])
    return list(groups.values())


def post(msg):
    hook = os.environ.get("DISCORD_WEBHOOK")
    if not hook:
        print("no webhook; would send:", msg)
        return
    data = json.dumps({"content": msg}).encode()
    req = urllib.request.Request(hook, data=data, headers={"Content-Type": "application/json", **UA})
    urllib.request.urlopen(req, timeout=25).read()


def main():
    try:
        seen = json.load(open("seen.json"))
    except Exception:
        seen = {}
    now = time.time()
    seen = {k: v for k, v in seen.items() if now - v < COOLDOWN}
    alerts = []

    for g in cluster(items()):
        sites = {s for s, _, _ in g if s != "Google News"}
        text = " ".join(t for _, t, _ in g).lower()
        urgent = any(u in text for u in URGENT)
        if len(sites) >= 3 or (len(sites) >= 2 and urgent):
            common = set.intersection(*[x[2] for x in g]) if len(g) > 1 else set()
            key = " ".join(sorted(common))[:60] or min(g, key=lambda x: len(x[1]))[1][:60].lower()
            title = min(g, key=lambda x: len(x[1]))[1]
            alerts.append((key, f"HOT: {title} ({len(sites)} sites: {', '.join(sorted(sites))})", title))

    raw = fetch(TRENDS)
    if raw:
        try:
            for it in ET.fromstring(raw).iter("item"):
                t = (it.findtext("title") or "").strip()
                if any(term in t.lower() for term in GAME_TERMS):
                    alerts.append(("trend " + t.lower(), f"TRENDING in US: {t}", t))
        except Exception as e:
            print("trends parse fail", e)

    sent = 0
    for key, msg, topic in alerts:
        if key in seen or sent >= MAX_ALERTS:
            continue
        post(f"{msg}\ncheck karo: {topic}")
        seen[key] = now
        sent += 1
    json.dump(seen, open("seen.json", "w"))
    print("alerts sent:", sent, "of", len(alerts))


if __name__ == "__main__":
    main()
import json, os, re, sys, time, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

FEEDS = {
    "IGN": "https://feeds.feedburner.com/ign/all",
    "GameSpot": "https://www.gamespot.com/feeds/news/",
    "Kotaku": "https://kotaku.com/rss",
    "PC Gamer": "https://www.pcgamer.com/rss/",
    "VGC": "https://www.videogameschronicle.com/feed/",
    "Eurogamer": "https://www.eurogamer.net/feed",
    "Insider Gaming": "https://insider-gaming.com/feed/",
    "Dexerto": "https://www.dexerto.com/feed/",
    "GamesRadar": "https://www.gamesradar.com/rss/",
    "Push Square": "https://www.pushsquare.com/feeds/latest",
    "Pure Xbox": "https://www.purexbox.com/feeds/latest",
    "Nintendo Life": "https://www.nintendolife.com/feeds/latest",
    "Google News": "https://news.google.com/rss/search?q=video+games+when:4h&hl=en-US&gl=US&ceid=US:en",
}
TRENDS = "https://trends.google.com/trending/rss?geo=US"
GAME_TERMS = ["gta", "fortnite", "nintendo", "switch 2", "xbox", "playstation", "ps5", "ps6", "steam", "zelda",
              "pokemon", "minecraft", "roblox", "call of duty", "valve", "elden ring", "game awards", "mario",
              "battlefield", "rockstar", "sony", "bethesda", "witcher", "cyberpunk", "hollow knight", "valorant"]
URGENT = ["confirmed", "leak", "leaked", "delayed", "cancel", "shut down", "shutting down", "officially",
          "breaking", "revealed", "announced", "release date", "banned", "layoffs", "price"]
STOP = set("the a an and or of to in on for with is are was be as at by from this that it its new how why what when "
           "will can has have after before into over more about out up you your all not but says say just now game games "
           "gaming report reportedly rumor rumour".split())
WINDOW = 4 * 3600
COOLDOWN = 24 * 3600
MAX_ALERTS = 3
UA = {"User-Agent": "Mozilla/5.0 (VoxelBriefAlarm)"}


def fetch(url):
    try:
        req = urllib.request.Request(url, headers=UA)
        return urllib.request.urlopen(req, timeout=25).read()
    except Exception as e:
        print("feed fail", url, e)
        return None


def tokens(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP and len(w) > 2}


def items():
    now = time.time()
    out = []
    for site, url in FEEDS.items():
        raw = fetch(url)
        if not raw:
            continue
        try:
            root = ET.fromstring(raw)
        except Exception:
            continue
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            pd = it.findtext("pubDate")
            try:
                ts = parsedate_to_datetime(pd).timestamp() if pd else now
            except Exception:
                ts = now
            if title and now - ts <= WINDOW:
                out.append((site, title, tokens(title)))
    return out


def cluster(its):
    parent = list(range(len(its)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(its)):
        for j in range(i + 1, len(its)):
            if its[i][0] == its[j][0]:
                continue
            a, b = its[i][2], its[j][2]
            shared = a & b
            if len(shared) >= 3 or (len(shared) >= 2 and len(shared) / max(1, len(a | b)) >= 0.3):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(its)):
        groups.setdefault(find(i), []).append(its[i])
    return list(groups.values())


def post(msg):
    hook = os.environ.get("DISCORD_WEBHOOK")
    if not hook:
        print("no webhook; would send:", msg)
        return
    data = json.dumps({"content": msg}).encode()
    req = urllib.request.Request(hook, data=data, headers={"Content-Type": "application/json", **UA})
    urllib.request.urlopen(req, timeout=25).read()


def main():
    try:
        seen = json.load(open("seen.json"))
    except Exception:
        seen = {}
    now = time.time()
    seen = {k: v for k, v in seen.items() if now - v < COOLDOWN}
    alerts = []

    for g in cluster(items()):
        sites = {s for s, _, _ in g}
        text = " ".join(t for _, t, _ in g).lower()
        urgent = any(u in text for u in URGENT)
        if len(sites) >= 3 or (len(sites) >= 2 and urgent):
            common = set.intersection(*[x[2] for x in g]) if len(g) > 1 else set()
            key = " ".join(sorted(common))[:60] or min(g, key=lambda x: len(x[1]))[1][:60].lower()
            title = min(g, key=lambda x: len(x[1]))[1]
            alerts.append((key, f"HOT: {title} ({len(sites)} sites: {', '.join(sorted(sites))})", title))

    raw = fetch(TRENDS)
    if raw:
        try:
            for it in ET.fromstring(raw).iter("item"):
                t = (it.findtext("title") or "").strip()
                if any(term in t.lower() for term in GAME_TERMS):
                    alerts.append(("trend " + t.lower(), f"TRENDING in US: {t}", t))
        except Exception as e:
            print("trends parse fail", e)

    sent = 0
    for key, msg, topic in alerts:
        if key in seen or sent >= MAX_ALERTS:
            continue
        post(f"{msg}\ncheck karo: {topic}")
        seen[key] = now
        sent += 1
    json.dump(seen, open("seen.json", "w"))
    print("alerts sent:", sent, "of", len(alerts))


if __name__ == "__main__":
    main()
