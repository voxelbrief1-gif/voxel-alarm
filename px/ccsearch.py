# Creative Commons video search (licence read from each video's own status). Log only.
import os, json, re, urllib.request, urllib.parse
KEY = os.environ['YOUTUBE_API_KEY']; QUERIES = [q.strip() for q in os.environ['QUERIES'].split('|') if q.strip()]
def api(ep, **p):
    p['key'] = KEY; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
def secs(iso):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or ''); return sum(int(x or 0)*k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
for q in QUERIES:
    try: d = api('search', part='id', q=q, type='video', videoLicense='creativeCommon', videoDefinition='high', maxResults=15, order='relevance')
    except Exception as e: print('FAIL', q, str(e)[:100]); continue
    ids = [i['id']['videoId'] for i in d.get('items', [])]
    if not ids: print(f'\n## {q}: none'); continue
    vs = api('videos', part='snippet,status,contentDetails,statistics', id=','.join(ids))['items']
    print(f'\n## {q}')
    for v in vs:
        desc = v['snippet'].get('description', '')
        chap = ' ; '.join(re.findall(r'(?m)^\s*(\d{1,2}:\d{2}(?::\d{2})?\s+.{0,40})', desc)[:12])
        print(f"  {v['status'].get('license')} | {v['contentDetails'].get('definition')} | {secs(v['contentDetails']['duration']):>5}s | {int(v['statistics'].get('viewCount',0)):>9,} v | {v['snippet']['channelTitle'][:24]} | {v['snippet']['title'][:80]} | {v['id']}")
        if chap: print(f"      chapters: {chap[:600]}")
        m = re.search(r'(?i).{0,80}(creative commons|cc by|copyright free|no copyright|free to use).{0,120}', desc)
        if m: print(f"      desc licence text: {m.group(0).replace(chr(10),' ')[:220]}")
