# Counts video types: winners (viewCount, last DAYS) + an unbiased sample (every upload matching, 5-8 days old), channel normal. Public data, log only.
import os, json, re, urllib.request, urllib.parse, datetime as dt, statistics as st, time
from concurrent.futures import ThreadPoolExecutor
_t = dt.datetime.now(dt.timezone.utc); _w = _t.replace(hour=8, minute=1, second=0) - _t
if os.environ.get('QFILE', '').endswith('all.txt') and 0 < _w.total_seconds() < 1500: time.sleep(_w.total_seconds())  # daily search limit resets 08:00 UTC
KEY = os.environ['YOUTUBE_API_KEY']; DAYS = int(os.environ.get('DAYS') or 30); IDS = os.environ.get('IDS', ''); CHART = os.environ.get('CHART', '')
QF = os.environ.get('QFILE', ''); Q = [l.strip() for l in open(QF) if l.strip() and not l.startswith('#')] if QF else []
used = [0]
def api(ep, cost=1, **p):
    p['key'] = KEY; used[0] += cost
    for k in range(2):
        try: return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
        except urllib.error.HTTPError as e:
            m = e.read().decode()[:300].replace('\n', ' ')
            if e.code in (403, 429, 400, 404): raise RuntimeError(f'{e.code} {m}')
            time.sleep(3)
    raise RuntimeError('fail')
now = dt.datetime.now(dt.timezone.utc); iso = lambda d: (now - dt.timedelta(days=d)).strftime('%Y-%m-%dT%H:%M:%SZ')
def secs(s):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or ''); return sum(int(x or 0)*k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0
src = {}
for line in Q:   # code|S or L|query
    code, f, q = line.split('|')[:3]; q = q.replace('~', '|')
    for tag, kw in (('W', dict(order='viewCount', publishedAfter=iso(DAYS))), ('R', dict(order='date', publishedAfter=iso(9), publishedBefore=iso(4)))):
        try:
            d = api('search', 100, part='id', q=q, type='video', maxResults=50, videoDuration='short' if f == 'S' else 'medium', relevanceLanguage='en', regionCode='US', **kw)
            for it in d.get('items', []): src.setdefault(it['id']['videoId'], []).append(f'{code}{f}{tag}')
        except Exception as e: print('SEARCHFAIL', code, f, tag, str(e)[:200], flush=True)
for i in IDS.replace('\n', ',').split(','):
    if i.strip(): src.setdefault(i.strip(), []).append('ID')
if CHART:
    for cat in CHART.split(','):
        tok = ''
        for _ in range(4):
            try: d = api('videos', part='id', chart='mostPopular', regionCode='US', videoCategoryId=cat, maxResults=50, **({'pageToken': tok} if tok else {}))
            except Exception as e: print('CHARTFAIL', cat, str(e)[:150]); break
            for it in d['items']: src.setdefault(it['id'], []).append('C' + cat)
            tok = d.get('nextPageToken', '')
            if not tok: break
L = list(src); V = {}; C = {}
for i in range(0, len(L), 50):
    for v in api('videos', part='snippet,statistics,contentDetails,status,player', maxHeight=720, id=','.join(L[i:i+50]))['items']: V[v['id']] = v
cid = list({v['snippet']['channelId'] for v in V.values()})
for i in range(0, len(cid), 50):
    for c in api('channels', part='snippet,statistics', id=','.join(cid[i:i+50]))['items']: C[c['id']] = c
subs = lambda c: int(C.get(c, {}).get('statistics', {}).get('subscriberCount', 0) or 0)
hot = {v['snippet']['channelId'] for v in V.values() if int(v['statistics'].get('viewCount', 0) or 0) >= 20000}
small = [c for c in cid if subs(c) < 100000 and c in hot]
def normal(c):
    try:
        it = api('playlistItems', part='contentDetails', playlistId='UU' + c[2:], maxResults=30)['items']
        ids = [x['contentDetails']['videoId'] for x in it]
        o = []
        for v in api('videos', part='statistics,contentDetails,snippet', id=','.join(ids))['items']:
            age = (now - dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00'))).total_seconds()/3600
            if age > 48: o.append((v['id'], int(v['statistics'].get('viewCount', 0) or 0), secs(v['contentDetails']['duration'])))
        return c, o
    except Exception as e: return c, None
N = {}
if not os.environ.get('NONORMAL'):
    with ThreadPoolExecutor(8) as ex:
        for c, o in ex.map(normal, small): N[c] = o
print('ROWS'); print('\t'.join('src id views hours subs secs vert kids synth cat likes comments normal n_norm chvids chage lang channel title'.split()))
for i, v in V.items():
    s = v['snippet']; c = s['channelId']; h = (now - dt.datetime.fromisoformat(s['publishedAt'].replace('Z', '+00:00'))).total_seconds()/3600
    d = secs(v['contentDetails'].get('duration')); p = v.get('player', {}); w, hh = float(p.get('embedWidth', 0) or 0), float(p.get('embedHeight', 0) or 0)
    same = [x[1] for x in (N.get(c) or []) if x[0] != i and ((x[2] <= 180) == (d <= 180))]
    g = lambda k: v['statistics'].get(k, '')
    ch = C.get(c, {})
    print('\t'.join(map(str, [','.join(src[i]), i, g('viewCount'), round(h), subs(c), d, 1 if w and w < hh else 0, int(bool(v['status'].get('madeForKids'))), v['status'].get('containsSyntheticMedia', ''), s.get('categoryId'), g('likeCount'), g('commentCount'),
        round(st.median(same)) if same else '', len(same), ch.get('statistics', {}).get('videoCount', ''), (now - dt.datetime.fromisoformat(ch['snippet']['publishedAt'].replace('Z', '+00:00'))).days if ch else '', s.get('defaultAudioLanguage', ''), s['channelTitle'].replace('\t', ' '), s['title'].replace('\t', ' ')])), flush=True)
print('ENDROWS units', used[0])
