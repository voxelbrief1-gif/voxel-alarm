# Counts how many public comments (and their likes) mention each topic, across given videos. Output to job log.
import os, json, re, urllib.request, urllib.parse
KEY = os.environ['YOUTUBE_API_KEY']
vids = [v.strip() for v in os.environ['VIDS'].split('|') if v.strip()]
TOP = json.loads(os.environ['TOPICS'])   # {"name": ["regex", ...]}
rows = []
for vid in vids:
    tok = ''
    for _ in range(10):
        q = {'part': 'snippet', 'videoId': vid, 'order': 'relevance', 'maxResults': 100, 'textFormat': 'plainText', 'key': KEY}
        if tok: q['pageToken'] = tok
        d = json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/commentThreads?' + urllib.parse.urlencode(q)))
        for it in d.get('items', []):
            s = it['snippet']['topLevelComment']['snippet']; rows.append((vid, s['likeCount'], s['textDisplay'].replace('\n', ' ')))
        tok = d.get('nextPageToken')
        if not tok: break
print('COMMENTS READ', len(rows))
for name, pats in TOP.items():
    hits = [r for r in rows if any(re.search(p, r[2], re.I) for p in pats)]
    print(f'TOPIC {name:14s} comments={len(hits):4d} likes={sum(h[1] for h in hits):6d}')
    for h in sorted(hits, key=lambda x: -x[1])[:3]: print(f'   {h[1]:>5} {h[0]} | {h[2][:160]}')
