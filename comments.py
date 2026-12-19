# Prints the top comments (relevance order, with like counts) of given YouTube videos, optionally filtered by words.
# Reads only public data with the YouTube Data API key. Output goes to the job log.
import os, json, urllib.request, urllib.parse
KEY = os.environ['YOUTUBE_API_KEY']
vids = [v.strip() for v in os.environ['VIDS'].split('|') if v.strip()]
words = [w.strip().lower() for w in os.environ.get('WORDS', '').split('|') if w.strip()]
for vid in vids:
    rows, tok = [], ''
    for _ in range(int(os.environ.get('PAGES', '5'))):
        q = {'part': 'snippet', 'videoId': vid, 'order': 'relevance', 'maxResults': 100, 'textFormat': 'plainText', 'key': KEY}
        if tok: q['pageToken'] = tok
        d = json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/commentThreads?' + urllib.parse.urlencode(q)))
        for it in d.get('items', []):
            s = it['snippet']['topLevelComment']['snippet']
            rows.append((s['likeCount'], s['textDisplay'].replace('\n', ' ')[:300], s['publishedAt'][:10]))
        tok = d.get('nextPageToken')
        if not tok: break
    print(f'===== {vid}: {len(rows)} comments read')
    top = sorted(rows, reverse=True)
    for lk, t, dt in top[:25]: print(f'TOP {lk:>6} | {dt} | {t}')
    for lk, t, dt in top:
        if words and any(w in t.lower() for w in words): print(f'HIT {lk:>6} | {dt} | {t}')
