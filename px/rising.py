# Finds small/new channels that went viral fast in the last N days (any niche). Output to job log only.
import os, json, urllib.request, urllib.parse, datetime as dt
KEY = os.environ['YOUTUBE_API_KEY']
DAYS = int(os.environ.get('DAYS', '40'))
MINV = int(os.environ.get('MINV', '') or '300000')
QUERIES = [q.strip() for q in os.environ['QUERIES'].split('|') if q.strip()]
def api(ep, **p):
    p['key'] = KEY
    return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
now = dt.datetime.now(dt.timezone.utc)
after = (now - dt.timedelta(days=DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ')
vid_q = {}
for q in QUERIES:
    dur = 'short' if q.startswith('S:') else ('medium' if q.startswith('L:') else 'any')
    qq = q[2:] if q[:2] in ('S:', 'L:') else q
    try:
        d = api('search', part='id', q=qq, type='video', order='viewCount', publishedAfter=after, maxResults=50,
                videoDuration=dur, relevanceLanguage='en')
    except Exception as e:
        print('SEARCH FAIL', q, str(e)[:120]); continue
    for it in d.get('items', []):
        vid_q.setdefault(it['id']['videoId'], q)
ids = list(vid_q)
vids = {}
for i in range(0, len(ids), 50):
    d = api('videos', part='snippet,statistics,contentDetails', id=','.join(ids[i:i+50]))
    for v in d['items']: vids[v['id']] = v
chs = {}
cids = list({v['snippet']['channelId'] for v in vids.values()})
for i in range(0, len(cids), 50):
    d = api('channels', part='snippet,statistics', id=','.join(cids[i:i+50]))
    for c in d['items']: chs[c['id']] = c
import re
def secs(iso):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
agg = {}
for vid, v in vids.items():
    c = chs.get(v['snippet']['channelId'])
    if not c: continue
    subs = int(c['statistics'].get('subscriberCount', 0) or 0)
    views = int(v['statistics'].get('viewCount', 0) or 0)
    created = c['snippet']['publishedAt'][:10]
    age_days = (now - dt.datetime.fromisoformat(c['snippet']['publishedAt'].replace('Z', '+00:00'))).days
    nvid = int(c['statistics'].get('videoCount', 0) or 0)
    a = agg.setdefault(c['id'], dict(name=c['snippet']['title'], subs=subs, created=created, age=age_days, nvid=nvid,
                                    chviews=int(c['statistics'].get('viewCount', 0) or 0), vids=[], q=vid_q[vid]))
    a['vids'].append((views, secs(v['contentDetails'].get('duration')), v['snippet']['publishedAt'][:10], v['snippet']['title'][:90], vid))
rows = []
for cid, a in agg.items():
    a['vids'].sort(reverse=True)
    top = a['vids'][0][0]
    if a['subs'] > 300000 and a['age'] > 365 and not os.environ.get('ALL'): continue      # skip big old channels
    if top < MINV: continue
    score = top / max(a['subs'], 1000)
    rows.append((a['age'] <= 365, score, a))
rows.sort(key=lambda r: (-(r[2]['vids'][0][0]) * (2 if r[0] else 1)))
print(f'SEARCHED {len(QUERIES)} queries, {len(vids)} videos, {len(chs)} channels, last {DAYS} days')
for new, score, a in rows[:120]:
    print(f"\n## {a['name']} | subs {a['subs']:,} | created {a['created']} ({a['age']} d) | {a['nvid']} vids | ch views {a['chviews']:,} | q={a['q']}")
    for views, s, pub, title, vid in a['vids'][:3]:
        print(f"   {views:>11,} views | {s:>4}s | {pub} | {title} | {vid}")
