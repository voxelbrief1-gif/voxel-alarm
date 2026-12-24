# Find CC BY / CC0 console models that are in the public Objaverse dataset, download them and render a small check sheet. Usage: find_models.py "query1|query2" out
import sys, json, gzip, urllib.request, urllib.parse, os, math
qs, out = sys.argv[1].split('|'), sys.argv[2]; os.makedirs(out, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 render-check'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
found = {}
for q in qs:
    u = 'https://api.sketchfab.com/v3/search?type=models&downloadable=true&count=24&q=' + urllib.parse.quote(q)
    for page in range(6):
        try: d = json.loads(get(u))
        except Exception as e: print('search fail', q, page, e); break
        for m in d.get('results', []): found[m['uid']] = m
        u = d.get('next')
        if not u: break
print('sketchfab hits', len(found))
paths = json.loads(gzip.decompress(get('https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz')))
rows = []
for uid, m in found.items():
    lic = (m.get('license') or {}).get('label', '?')
    rows.append((uid in paths, m['likeCount'], uid, m['name'][:50], lic, m['faceCount'], m['publishedAt'][:10], m['user']['username']))
rows.sort(reverse=True)
for r in rows[:70]: print(*r, sep=' | ')
keep = []
for r in rows:
    if r[0] and r[4] in ('CC Attribution', 'CC0 Public Domain', 'CC Attribution-ShareAlike') and len(keep) < 14:
        p = f'{out}/{r[2]}.glb'
        try: open(p, 'wb').write(get('https://huggingface.co/datasets/allenai/objaverse/resolve/main/' + paths[r[2]])); keep.append(r)
        except Exception as e: print('dl fail', r[2], e)
json.dump(keep, open(f'{out}/models.json', 'w'), indent=1)
