# For each listed video's channel: its best long upload beside two normal ones (closest to the channel's median), as contact sheets for our private study. Public data; no picture is committed.
import os, io, json, re, statistics as st, urllib.request, urllib.parse, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
try: from PIL import Image, ImageDraw
except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pillow'], check=True); from PIL import Image, ImageDraw
KEY = os.environ['YOUTUBE_API_KEY']; O = '/tmp/fr'; os.makedirs(O, exist_ok=True); IDS = open('jobs/types/tp.txt').read().split()
def api(ep, **p):
    p['key'] = KEY; return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?' + urllib.parse.urlencode(p), timeout=60))
def sec(d):
    m = re.match(r'P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d or ''); return sum(int(x or 0) * k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0
V = []
for i in range(0, len(IDS), 50): V += api('videos', part='snippet', id=','.join(IDS[i:i+50]))['items']
ch = list({v['snippet']['channelId']: v['snippet']['channelTitle'] for v in V}.items())
S = {}
for i in range(0, len(ch), 50):
    for c in api('channels', part='statistics', id=','.join(x[0] for x in ch[i:i+50]))['items']: S[c['id']] = int(c['statistics'].get('subscriberCount', 0))
def one(c):
    try:
        ids = [x['contentDetails']['videoId'] for x in api('playlistItems', part='contentDetails', playlistId='UU' + c[0][2:], maxResults=50)['items']]
        L = [(x['id'], int(x['statistics'].get('viewCount', 0)), x['snippet']['publishedAt'][:10], x['snippet']['title']) for x in api('videos', part='snippet,statistics,contentDetails', id=','.join(ids))['items'] if sec(x['contentDetails']['duration']) > 200 and x['snippet']['publishedAt'][:10] < '2026-12-21']
        if len(L) < 4: return None
        m = st.median(x[1] for x in L); L.sort(key=lambda x: -x[1]); w = L[0]; n = sorted(L[1:], key=lambda x: abs(x[1] - m))[:2]
        return dict(ch=c[1], subs=S.get(c[0]), median=m, n=len(L), win=w, normal=n)
    except Exception as e: return None
with ThreadPoolExecutor(8) as ex: R = [r for r in ex.map(one, ch) if r]
json.dump(R, open(O + '/tp.json', 'w'), indent=1, ensure_ascii=False); print(len(R))
def get(i):
    for n in ('maxresdefault', 'hq720', 'hqdefault'):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(f'https://i.ytimg.com/vi/{i}/{n}.jpg', timeout=20).read())).convert('RGB')
        except Exception: pass
w, h = 400, 225
for p in range(0, len(R), 7):
    W = Image.new('RGB', (3 * (w + 8), 7 * (h + 20)), '#111'); d = ImageDraw.Draw(W)
    for k, r in enumerate(R[p:p+7]):
        for q, v in enumerate([r['win']] + r['normal']):
            x, y = q * (w + 8), k * (h + 20); m = get(v[0])
            if m:
                s = max(w / m.width, h / m.height); m = m.resize((round(m.width * s), round(m.height * s))); W.paste(m.crop(((m.width - w) // 2, (m.height - h) // 2, (m.width + w) // 2, (m.height + h) // 2)), (x, y + 16))
            t = f"{p + k + 1}{'ABC'[q]} {v[1]:,} ({v[1] / max(r['median'], 1):.1f}x) {r['ch'][:14]} {r['subs']} | {v[3]}".encode('ascii', 'ignore').decode()[:66]
            d.text((x + 2, y + 2), t, fill='#7f7' if q == 0 else '#f99')
    W.save(f'{O}/TP_{p // 7 + 1}.jpg', quality=88)
print(os.listdir(O))
