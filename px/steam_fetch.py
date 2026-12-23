# Fetch official Steam trailers + screenshots for a list of app ids, list news embeds. Usage: steam_fetch.py OUTDIR appid[,appid]
import json, os, re, subprocess, sys, urllib.request
OUT = sys.argv[1]; APPS = sys.argv[2].split(',')
UA = {'User-Agent': 'Mozilla/5.0'}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
def slug(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:40]
man = []
for a in APPS:
    d = json.loads(get(f'https://store.steampowered.com/api/appdetails?appids={a}&l=english&cc=us'))[a]['data']
    print('APP', a, d['name'], 'movies', len(d.get('movies', [])), 'shots', len(d.get('screenshots', [])))
    os.makedirs(f'{OUT}/{a}', exist_ok=True)
    for m in d.get('movies', []):
        src = (m.get('mp4') or {}).get('max') or m.get('hls_h264') or m.get('dash_h264')
        print('MOVIE', m['id'], m['name'], 'highlight', m.get('highlight'), list(m.keys()))
        p = f'{OUT}/{a}/{slug(m["name"])}_{m["id"]}.mp4'
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c', 'copy', p], capture_output=True, text=True)
        if r.returncode or not os.path.exists(p): print('  FAIL', r.stderr[:200]); continue
        info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.split()
        print('  OK', p, info); man.append({'app': a, 'file': os.path.basename(p), 'name': m['name'], 'info': info})
    for i, s in enumerate(d.get('screenshots', [])):
        open(f'{OUT}/{a}/shot_{i:02d}.jpg', 'wb').write(get(s['path_full'].split('?')[0]))
    n = json.loads(get(f'https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid={a}&count=12&maxlength=0&feeds=steam_community_announcements'))
    for it in n['appnews']['newsitems']:
        c = it['contents']
        emb = re.findall(r'\{STEAM_CLAN_IMAGE\}[^\s"\]\[]+|https?://[^\s"\]\[]+', c)
        print('NEWS', it['date'], it['title'], '|', emb[:14])
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1)
