# Topic test + Creative Commons clip search, slow on purpose (search API has a per-minute limit). Log only.
import os, json, re, time, urllib.request, urllib.parse, datetime as dt
K = os.environ['YOUTUBE_API_KEY']; Q = [q.strip() for q in os.environ['QUERIES'].split('|') if q.strip()]
DAYS = int(os.environ.get('DAYS') or 21); GAP = int(os.environ.get('GAP') or 20)
def api(ep, **p):
    p['key'] = K; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
def secs(iso):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or ''); return sum(int(x or 0)*k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
now = dt.datetime.now(dt.timezone.utc); seen = set()
for q in Q:
    kind, _, qq = q.partition(':'); p = dict(part='id', q=qq, type='video', maxResults=50)
    if kind == 'CC': p.update(videoLicense='creativeCommon', videoDefinition='high', order='relevance', maxResults=25)
    else: p.update(order='viewCount', relevanceLanguage='en', publishedAfter=(now-dt.timedelta(days=DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ'), videoDuration={'S':'short','L':'medium','X':'long'}[kind])
    d = None
    for t in range(3):
        try: d = api('search', **p); break
        except Exception as e:
            body = e.read().decode()[:400] if hasattr(e, 'read') else str(e); print('FAIL', q, body.replace('\n', ' ')[:260], flush=True)
            if 'quotaExceeded' in body or 'per day' in body: raise SystemExit('DAY QUOTA')
            time.sleep(65)
    if not d: continue
    ids = [i['id']['videoId'] for i in d.get('items', [])]
    vs = api('videos', part='snippet,status,contentDetails,statistics', id=','.join(ids))['items'] if ids else []
    ch = {}
    if kind != 'CC' and vs:
        ch = {c['id']: c['statistics'] for c in api('channels', part='statistics', id=','.join({v['snippet']['channelId'] for v in vs}))['items']}
    print(f'\n## {q} ({len(vs)})', flush=True); n = 0
    for v in sorted(vs, key=lambda v: -int(v['statistics'].get('viewCount', 0))) if kind != 'CC' else vs:
        views = int(v['statistics'].get('viewCount', 0)); s = v['snippet']; age = (now - dt.datetime.fromisoformat(s['publishedAt'].replace('Z', '+00:00'))).total_seconds()/86400
        if v['id'] in seen or (kind != 'CC' and (views < 40000 or n >= 14)): continue
        seen.add(v['id']); n += 1; subs = int(ch.get(s['channelId'], {}).get('subscriberCount', 0) or 0)
        print(f"  {views:>10,} v | {age:>4.0f} d | {subs:>9,} subs | {secs(v['contentDetails']['duration']):>5}s | {v['statistics'].get('commentCount','-')} com | {s['channelTitle'][:22]} | {s['title'][:95]} | {v['id']}" + (' | '+v['status'].get('license','') if kind == 'CC' else ''))
        if kind == 'CC':
            c = ' ; '.join(re.findall(r'(?m)^\W*(\d{1,2}:\d{2}(?::\d{2})?\s+.{0,45})', s.get('description', ''))[:40])
            if c: print('      ch:', c[:900])
    time.sleep(GAP)
