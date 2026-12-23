# Hit rate per query: winners (order=viewCount) + a sample of recent uploads (order=date), small channels only. Log only.
import os, json, re, urllib.request, urllib.parse, datetime as dt, statistics as st
KEY = os.environ['YOUTUBE_API_KEY']; DAYS = float(os.environ.get('DAYS', '3')); MAXSUBS = int(os.environ.get('MAXSUBS', '50000'))
QUERIES = [q.strip() for q in os.environ['QUERIES'].split('|') if q.strip()]
def api(ep, **p):
    p['key'] = KEY
    return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
now = dt.datetime.now(dt.timezone.utc); after = (now - dt.timedelta(days=DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ')
def secs(iso):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or ''); return sum(int(x or 0)*k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
for q in QUERIES:
    dur = 'short' if q.startswith('S:') else ('medium' if q.startswith('L:') else 'any'); qq = q[2:] if q[:2] in ('S:', 'L:') else q
    ids = {}
    for order in ('viewCount', 'date'):
        try:
            d = api('search', part='id', q=qq, type='video', order=order, publishedAfter=after, maxResults=50, videoDuration=dur, relevanceLanguage='en')
            for it in d.get('items', []): ids.setdefault(it['id']['videoId'], order)
        except Exception as e: print('SEARCH FAIL', q, order, str(e)[:100])
    if not ids: continue
    vids = []
    L = list(ids)
    for i in range(0, len(L), 50):
        for v in api('videos', part='snippet,statistics,contentDetails', id=','.join(L[i:i+50]))['items']: vids.append(v)
    cids = list({v['snippet']['channelId'] for v in vids}); chs = {}
    for i in range(0, len(cids), 50):
        for c in api('channels', part='statistics', id=','.join(cids[i:i+50]))['items']: chs[c['id']] = int(c['statistics'].get('subscriberCount', 0) or 0)
    rows = []
    for v in vids:
        subs = chs.get(v['snippet']['channelId'], 0)
        if subs > MAXSUBS: continue
        views = int(v['statistics'].get('viewCount', 0) or 0)
        hrs = max((now - dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00'))).total_seconds()/3600, 1)
        rows.append((views, views/hrs, subs, secs(v['contentDetails'].get('duration')), hrs, v['snippet']['channelTitle'][:22], v['snippet']['title'][:80], v['id'], ids[v['id']]))
    sample = [r for r in rows if r[8] == 'date']
    def rate(rs, t): return f"{sum(1 for r in rs if r[0] >= t)}/{len(rs)}"
    med = int(st.median([r[0] for r in sample])) if sample else 0
    old = [r for r in sample if r[4] >= 24]
    print(f"   aged 24h+ in recent sample: n={len(old)} >=10K {rate(old,10000)} >=100K {rate(old,100000)}")
    print(f"\n## {q} | small-ch videos {len(rows)} | recent-sample n={len(sample)} median {med:,} | >=10K {rate(sample,10000)} | >=100K {rate(sample,100000)} | all >=100K {rate(rows,100000)} | channels >=50K views {len({r[5] for r in rows if r[0]>=50000})}")
    for r in sorted(rows, key=lambda r: -r[1])[:6]:
        print(f"   {r[0]:>10,} v | {r[1]:>7,.0f} v/h | subs {r[2]:>7,} | {r[3]:>4}s | {r[4]:>5.0f} h | {r[5]} | {r[6]} | {r[7]}")
