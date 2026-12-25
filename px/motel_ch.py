# List a channel's uploads (cheap API calls): licence, length, views, chapters. Log only.
import os, json, re, urllib.request, urllib.parse
K = os.environ['YOUTUBE_API_KEY']; H = [h for h in os.environ['HANDLES'].split(',') if h]; RX = re.compile(os.environ.get('RX') or '.', re.I)
def api(ep, **p):
    p['key'] = K; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
for h in H:
    if h.startswith('v:'): h = api('videos', part='snippet', id=h[2:])['items'][0]['snippet']['channelId']
    c = api('channels', part='snippet,statistics,contentDetails', **({'id': h} if h.startswith('UC') else {'forHandle': h})).get('items')
    if not c: print('NO CHANNEL', h); continue
    c = c[0]; up = c['contentDetails']['relatedPlaylists']['uploads']; tok = None; ids = []
    for _ in range(6):
        try: d = api('playlistItems', part='contentDetails', playlistId=up, maxResults=50, **({'pageToken': tok} if tok else {}))
        except Exception as e: print('LIST FAIL', h, e); break
        ids += [x['contentDetails']['videoId'] for x in d['items']]; tok = d.get('nextPageToken')
        if not tok: break
    print(f"\n## {c['snippet']['title']} | {c['statistics'].get('subscriberCount')} subs | {len(ids)} uploads read")
    for i in range(0, len(ids), 50):
        for v in api('videos', part='snippet,status,contentDetails,statistics', id=','.join(ids[i:i+50]))['items']:
            s = v['snippet']; txt = s['title'] + '\n' + s.get('description', '')
            if not RX.search(txt): continue
            print(f"  {v['status']['license'][:8]} | {v['contentDetails']['definition']} | {v['contentDetails']['duration'][2:]} | {int(v['statistics'].get('viewCount',0)):,} v | {s['publishedAt'][:10]} | {s['title'][:100]} | {v['id']}")
            ch = re.findall(r'(?m)^\W*(\d{1,2}:\d{2}(?::\d{2})?\W+.{0,60})', s.get('description', ''))
            if ch and v['status']['license'] == 'creativeCommon': print('      ' + ' ; '.join(x.strip() for x in ch)[:1800])
