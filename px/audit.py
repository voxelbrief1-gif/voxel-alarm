# Channel settings audit for our own channels (public API data only). Output to job log.
import os, json, urllib.request, urllib.parse
KEY = os.environ['YOUTUBE_API_KEY']
def api(ep, **p):
    p['key'] = KEY
    return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
for h in [x.strip() for x in os.environ.get('HANDLES', '').split('|') if x.strip()]:
    d = api('channels', part='snippet,statistics,contentDetails,brandingSettings,status,topicDetails', forHandle=h)
    if not d.get('items'): print('NO CHANNEL', h); continue
    c = d['items'][0]; bs = c.get('brandingSettings', {}).get('channel', {})
    print(f"\n# {h} {c['id']} subs={c['statistics'].get('subscriberCount')} views={c['statistics'].get('viewCount')} vids={c['statistics'].get('videoCount')}")
    print(' country', c['snippet'].get('country'), '| defaultLanguage', c['snippet'].get('defaultLanguage'), '| madeForKids(ch)', c.get('status', {}).get('madeForKids'), '| selfDeclaredMFK', c.get('status', {}).get('selfDeclaredMadeForKids'))
    print(' keywords:', (bs.get('keywords') or '')[:200]); print(' desc:', (c['snippet'].get('description') or '')[:200].replace('\n', ' '))
    print(' topics:', c.get('topicDetails', {}).get('topicCategories'))
    up = c['contentDetails']['relatedPlaylists']['uploads']
    pl = api('playlistItems', part='contentDetails', playlistId=up, maxResults=15)
    ids = [i['contentDetails']['videoId'] for i in pl.get('items', [])]
    if not ids: continue
    vs = api('videos', part='snippet,status,statistics,contentDetails', id=','.join(ids))
    for v in vs['items']:
        s = v['snippet']; st = v['status']
        print(f"  {v['id']} | {s['publishedAt'][:16]} | cat {s.get('categoryId')} | lang {s.get('defaultLanguage')}/{s.get('defaultAudioLanguage')} | mfk {st.get('madeForKids')} | {st.get('privacyStatus')} | tags {len(s.get('tags', []))} | views {v['statistics'].get('viewCount')} | {v['contentDetails']['duration']} | {s['title'][:70]}")
