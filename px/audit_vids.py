# A-to-Z public audit of given videos + their channels (title, desc, tags, hashtags, upload times, cadence, lengths, settings). Log + thumbs dir.
import os, json, re, urllib.request, urllib.parse, collections, datetime as dt
KEY = os.environ['YOUTUBE_API_KEY']
def api(ep, **p):
    p['key'] = KEY
    return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
def secs(iso):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
ids = [x.strip() for x in os.environ['VIDS'].split('|') if x.strip()]
os.makedirs('thumbs', exist_ok=True)
vs = api('videos', part='snippet,statistics,contentDetails,status', id=','.join(ids))['items']
for v in vs:
    s, st = v['snippet'], v['statistics']
    for kind in ('oardefault', 'maxresdefault', 'hqdefault'):
        try:
            urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{v['id']}/{kind}.jpg", f"thumbs/{v['id']}_{kind}.jpg"); break
        except Exception: pass
    c = api('channels', part='snippet,statistics,contentDetails,brandingSettings', id=s['channelId'])['items'][0]
    bs = c.get('brandingSettings', {}).get('channel', {})
    up = c['contentDetails']['relatedPlaylists']['uploads']
    pl = api('playlistItems', part='contentDetails', playlistId=up, maxResults=30)['items']
    rec = api('videos', part='snippet,contentDetails,statistics', id=','.join(i['contentDetails']['videoId'] for i in pl))['items']
    pubs = sorted(dt.datetime.fromisoformat(r['snippet']['publishedAt'].replace('Z', '+00:00')) for r in rec)
    span = max((pubs[-1] - pubs[0]).days, 1) if len(pubs) > 1 else 1
    hours = collections.Counter(p.hour for p in pubs).most_common(3)
    lens = [secs(r['contentDetails']['duration']) for r in rec]
    rviews = sorted(int(r['statistics'].get('viewCount', 0)) for r in rec)
    try: npl = api('playlists', part='id', channelId=c['id'], maxResults=50).get('pageInfo', {}).get('totalResults')
    except Exception: npl = '?'
    views = int(st.get('viewCount', 0)); likes = int(st.get('likeCount', 0) or 0); com = int(st.get('commentCount', 0) or 0)
    d = s.get('description', '')
    print(f"\n### {v['id']} | {s['title']}")
    print(f"  views {views:,} | likes {likes:,} ({likes/max(views,1)*100:.1f}%) | comments {com:,} | {secs(v['contentDetails']['duration'])} s | pub {s['publishedAt']} UTC | cat {s.get('categoryId')} | audio {s.get('defaultAudioLanguage')} | mfk {v['status'].get('madeForKids')}")
    print(f"  tags ({len(s.get('tags', []))}): {', '.join(s.get('tags', [])[:15])}")
    print(f"  hashtags in desc: {re.findall(r'#\\w+', d)[:10]} | desc len {len(d)} | desc: {d[:1600].replace(chr(10), ' / ')}")
    print(f"  CHANNEL {c['snippet']['title']} | subs {c['statistics'].get('subscriberCount')} | vids {c['statistics'].get('videoCount')} | created {c['snippet']['publishedAt'][:10]} | country {c['snippet'].get('country')} | playlists {npl}")
    print(f"  ch keywords: {(bs.get('keywords') or '')[:150]} | about: {(c['snippet'].get('description') or '')[:160].replace(chr(10), ' / ')}")
    print(f"  last {len(rec)} uploads over {span} d = {len(rec)/span:.1f}/day | top UTC hours {hours} | shorts {sum(1 for l in lens if l <= 180)} longs {sum(1 for l in lens if l > 180)} | median len {sorted(lens)[len(lens)//2]} s | median views {rviews[len(rviews)//2]:,} | max {rviews[-1]:,}")
    print('  recent titles: ' + ' || '.join(r['snippet']['title'][:60] for r in rec[:8]))
