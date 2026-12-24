# First-100K study: channels whose FIRST 100K+ video came in the last MONTHS months. Log only, no names of commenters.
import os, json, re, urllib.request, urllib.parse, datetime as dt, statistics as st
KEY = os.environ['YOUTUBE_API_KEY']; MONTHS = int(os.environ.get('MONTHS', '6'))
QUERIES = [q.strip() for q in os.environ.get('QUERIES', '').split('|') if q.strip()]
SEEDS = [s.strip() for s in os.environ.get('SEEDS', '').split(',') if s.strip()]
OWN = [s.strip() for s in os.environ.get('OWN', '').split(',') if s.strip()]
units = 0
def api(ep, **p):
    global units
    units += 100 if ep == 'search' else 1
    p['key'] = KEY; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
def secs(iso):
    m = re.match(r'P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or ''); return sum(int(x or 0)*k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
now = dt.datetime.now(dt.timezone.utc); since = now - dt.timedelta(days=30*MONTHS)
after = since.strftime('%Y-%m-%dT%H:%M:%SZ')
def vstats(ids):
    out = []
    for i in range(0, len(ids), 50):
        out += api('videos', part='snippet,statistics,contentDetails', id=','.join(ids[i:i+50]))['items']
    return out
def uploads(cid, cap=700):
    c = api('channels', part='snippet,statistics,contentDetails', id=cid)['items'][0]
    up = c['contentDetails']['relatedPlaylists']['uploads']; ids = []; tok = None
    while len(ids) < cap:
        p = dict(part='contentDetails', playlistId=up, maxResults=50)
        if tok: p['pageToken'] = tok
        d = api('playlistItems', **p); ids += [x['contentDetails']['videoId'] for x in d.get('items', [])]
        tok = d.get('nextPageToken')
        if not tok: break
    vs = vstats(ids)
    rows = [dict(id=v['id'], t=v['snippet']['title'][:85], d=v['snippet']['publishedAt'][:10], v=int(v['statistics'].get('viewCount', 0)),
                 s=secs(v['contentDetails'].get('duration')), c=int(v['statistics'].get('commentCount', 0))) for v in vs]
    rows.sort(key=lambda r: r['d'])
    return c, rows, (tok is not None)
def row(r): return f"{r['d']} | {r['v']:>10,} v | {r['s']:>4}s | {r['c']:>5} com | {r['t']} | {r['id']}"
# candidates
cand = {}
for q in QUERIES:
    for dur in ('short', 'medium'):
        try:
            d = api('search', part='snippet', q=q, type='video', order='viewCount', publishedAfter=after, maxResults=50, videoDuration=dur, relevanceLanguage='en')
            for it in d.get('items', []): cand.setdefault(it['snippet']['channelId'], f'{q}/{dur}')
        except Exception as e: print('FAIL search', q, str(e)[:120])
for s in SEEDS:
    try:
        v = api('videos', part='snippet', id=s)['items'][0]; cand[v['snippet']['channelId']] = 'SEED ' + s
    except Exception as e: print('FAIL seed', s, str(e)[:80])
print('CANDIDATE CHANNELS', len(cand))
# cheap filter: subs < 300K and 8..1500 videos
info = {}
L = list(cand)
for i in range(0, len(L), 50):
    for c in api('channels', part='snippet,statistics', id=','.join(L[i:i+50]))['items']: info[c['id']] = c
keep = [cid for cid, c in info.items() if int(c['statistics'].get('subscriberCount', 0) or 0) < 300000 and 8 <= int(c['statistics'].get('videoCount', 0)) <= 1500]
keep = sorted(keep, key=lambda x: (not cand[x].startswith('SEED'), int(info[x]['statistics'].get('subscriberCount', 0) or 0)))[:90]
print('AFTER SUB/VIDEO FILTER', len(keep))
found = []
for cid in keep:
    try: c, rows, trunc = uploads(cid)
    except Exception as e: print('FAIL up', cid, str(e)[:80]); continue
    if trunc: continue
    hits = [i for i, r in enumerate(rows) if r['v'] >= 100000]
    if not hits: continue
    h = hits[0]; r = rows[h]
    if r['d'] < since.strftime('%Y-%m-%d') or h < 3: continue
    prior = rows[max(0, h-10):h]; med = st.median([x['v'] for x in prior])
    if med > 5000: continue
    sec = rows[hits[1]] if len(hits) > 1 else None
    gap = (dt.date.fromisoformat(sec['d']) - dt.date.fromisoformat(r['d'])).days if sec else None
    found.append((c, rows, h, hits, med, gap))
    sub = int(c['statistics'].get('subscriberCount', 0) or 0)
    print(f"\n==== {c['snippet']['title']} | {cid} | subs now {sub:,} | videos {len(rows)} | src {cand[cid]}")
    print(f"before hit: {h} videos, median of last 10 before = {med:,.0f}, max before = {max(x['v'] for x in rows[:h]):,}")
    print(f"hits >=100K: {len(hits)} of {len(rows)} ({100*len(hits)/len(rows):.1f}%), after-hit share: {100*(len(hits)-1)/max(1,len(rows)-h-1):.1f}% of {len(rows)-h-1} later videos")
    print(f"second hit after {gap} days" if sec else "no second hit yet")
    print('3 BEFORE:'); [print('   ', row(x)) for x in rows[max(0, h-3):h]]
    print('BREAKOUT:', row(r))
    print('NEXT 5 AFTER:'); [print('   ', row(x)) for x in rows[h+1:h+6]]
    print('LATER HITS:'); [print('   ', row(rows[i])) for i in hits[1:7]]
print('\nTOTAL FOUND', len(found))
for o in OWN:
    try:
        if not o.startswith('UC'):
            d = api('search', part='snippet', q=o, type='channel', maxResults=3); o = d['items'][0]['snippet']['channelId']
        c, rows, _ = uploads(o, cap=150)
        sh = [r for r in rows if r['s'] <= 180][-15:]; lg = [r for r in rows if r['s'] > 180][-6:]
        print(f"\n#### OWN {c['snippet']['title']} | {o} | subs {c['statistics'].get('subscriberCount')} | median last 15 Shorts {st.median([x['v'] for x in sh]) if sh else 0:,.0f}")
        print('SHORTS:'); [print('   ', row(x)) for x in sh]
        print('LONGS:'); [print('   ', row(x)) for x in lg]
    except Exception as e: print('FAIL own', o, str(e)[:120])
print('API UNITS ~', units)
