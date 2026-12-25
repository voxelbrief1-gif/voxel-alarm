# For each video id: its channel's last 50 uploads with views (to pair a winner with that channel's own weak video), plus the metadata fields the uploader filled. Public data, log only.
import os, json, re, urllib.request, urllib.parse, datetime as dt
KEY = os.environ['YOUTUBE_API_KEY']; IDS = [x.strip() for x in os.environ['IDS'].split(',') if x.strip()]; META = os.environ.get('CHART') == 'meta'
def api(ep, **p):
    p['key'] = KEY; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
V = []
for i in range(0, len(IDS), 50): V += api('videos', part='snippet,statistics,contentDetails,status,topicDetails,localizations,paidProductPlacementDetails,recordingDetails', id=','.join(IDS[i:i+50]))['items']
if META:
    for v in V:
        s = v['snippet']; print('META ' + json.dumps(dict(id=v['id'], ch=s['channelTitle'], title=s['title'], views=v['statistics'].get('viewCount'), desc=s['description'][:700], dlen=len(s['description']), tags=s.get('tags', []), cat=s.get('categoryId'), lang=s.get('defaultLanguage'), alang=s.get('defaultAudioLanguage'), cap=v['contentDetails'].get('caption'), dur=v['contentDetails']['duration'], topics=[t.split('/')[-1] for t in v.get('topicDetails', {}).get('topicCategories', [])], loc=len(v.get('localizations', {})), kids=v['status'].get('madeForKids'), rec=v.get('recordingDetails')), ensure_ascii=False))
else:
    done = set()
    for v in V:
        c = v['snippet']['channelId']
        if c in done: continue
        done.add(c)
        try: ids = [x['contentDetails']['videoId'] for x in api('playlistItems', part='contentDetails', playlistId='UU' + c[2:], maxResults=50)['items']]
        except Exception as e: print('FAIL', v['id'], e); continue
        print(f"## {v['snippet']['channelTitle']} (from {v['id']})")
        for x in api('videos', part='snippet,statistics,contentDetails', id=','.join(ids))['items']:
            print('  ', x['id'], x['statistics'].get('viewCount'), x['snippet']['publishedAt'][:10], x['contentDetails']['duration'], x['snippet']['title'][:80])
