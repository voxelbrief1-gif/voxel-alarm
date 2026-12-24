# Top comments (relevance order = YouTube's "top") for given videos + comments per 1K views. No author names printed. Log only.
import os, json, urllib.request, urllib.parse
KEY = os.environ['YOUTUBE_API_KEY']; VIDS = [v.strip() for v in os.environ['VIDS'].split(',') if v.strip()]; N = int(os.environ.get('N', '100'))
def api(ep, **p):
    p['key'] = KEY; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
for vid in VIDS:
    v = api('videos', part='statistics,snippet', id=vid)['items'][0]; st = v['statistics']
    views, com = int(st.get('viewCount', 0)), int(st.get('commentCount', 0) or 0)
    print(f"\n######## {vid} | {v['snippet']['title'][:70]} | views {views:,} | comments {com:,} | per 1K views {com*1000/max(views,1):.2f}")
    try:
        d = api('commentThreads', part='snippet', videoId=vid, order='relevance', maxResults=N, textFormat='plainText')
    except Exception as e:
        print('  COMMENTS FAIL', str(e)[:120]); continue
    rows = []
    for it in d.get('items', []):
        s = it['snippet']; c = s['topLevelComment']['snippet']
        rows.append((int(c.get('likeCount', 0)), int(s.get('totalReplyCount', 0)), c['textDisplay'].replace('\n', ' ')[:220]))
    print(f'  read {len(rows)} top-level comments')
    for r in sorted(rows, key=lambda r: -r[0])[:40]: print(f'  L{r[0]:>6} R{r[1]:>4} | {r[2]}')
    print('  -- most replies --')
    for r in sorted(rows, key=lambda r: -r[1])[:8]: print(f'  L{r[0]:>6} R{r[1]:>4} | {r[2]}')
