# Shorts that beat their channel's usual views (median of last 15 uploads) by RATIO x, last DAYS days. Log only.
import os, json, re, urllib.request, urllib.parse, datetime as dt, statistics as st
KEY = os.environ['YOUTUBE_API_KEY']; DAYS = int(os.environ.get('DAYS', '14')); RATIO = float(os.environ.get('RATIO', '10'))
QUERIES = [q.strip() for q in os.environ['QUERIES'].split('|') if q.strip()]
def api(ep, **p):
    p['key'] = KEY; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
def secs(iso):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or ''); return sum(int(x or 0)*k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
now = dt.datetime.now(dt.timezone.utc); after = (now - dt.timedelta(days=DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ')
ids = {}
for q in QUERIES:
    try:
        d = api('search', part='id', q=q, type='video', order='viewCount', publishedAfter=after, maxResults=50, videoDuration='short', relevanceLanguage='en')
        for it in d.get('items', []): ids.setdefault(it['id']['videoId'], q)
    except Exception as e: print('FAIL', q, str(e)[:100])
vids = []
L = list(ids)
for i in range(0, len(L), 50): vids += api('videos', part='snippet,statistics,contentDetails', id=','.join(L[i:i+50]))['items']
vids = [v for v in vids if int(v['statistics'].get('viewCount', 0)) >= 50000]
chs = {}
cids = list({v['snippet']['channelId'] for v in vids})
for i in range(0, len(cids), 50):
    for c in api('channels', part='statistics,contentDetails', id=','.join(cids[i:i+50]))['items']: chs[c['id']] = c
med = {}
for cid, c in chs.items():
    try:
        up = c['contentDetails']['relatedPlaylists']['uploads']
        pl = api('playlistItems', part='contentDetails', playlistId=up, maxResults=15)
        vv = [x['contentDetails']['videoId'] for x in pl.get('items', [])]
        sv = api('videos', part='statistics', id=','.join(vv))['items']
        med[cid] = st.median([int(x['statistics'].get('viewCount', 0)) for x in sv]) if sv else 0
    except Exception as e: med[cid] = 0
rows = []
for v in vids:
    cid = v['snippet']['channelId']; views = int(v['statistics']['viewCount']); m = med.get(cid, 0) or 1
    subs = int(chs.get(cid, {}).get('statistics', {}).get('subscriberCount', 0) or 0)
    age = (now - dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00'))).days
    com = int(v['statistics'].get('commentCount', 0) or 0)
    rows.append((views/m, views, m, subs, age, secs(v['contentDetails']['duration']), com, v['snippet']['channelTitle'][:22], v['snippet']['title'][:85], v['id'], ids[v['id']]))
print(f'SEARCHED {len(QUERIES)} queries, {len(ids)} videos, >=50K: {len(vids)}')
for r in sorted(rows, key=lambda r: -r[0]):
    if r[0] < RATIO and r[1] < 300000: continue
    print(f"{r[0]:>6.1f}x | {r[1]:>10,} v | ch median {int(r[2]):>8,} | subs {r[3]:>8,} | {r[4]:>2} d | {r[5]:>3}s | {r[6]:>5} com | {r[7]} | {r[8]} | {r[9]} | q={r[10]}")
