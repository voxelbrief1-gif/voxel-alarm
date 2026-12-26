"""Official store art of a game (capsule, hero, logo) + a small contact sheet. steam_art.py OUT appid,appid"""
import sys, os, json, subprocess, urllib.request as U
O = sys.argv[1]; os.makedirs(O, exist_ok=True)
def get(u):
    try: return U.urlopen(U.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
    except Exception as e: return None
for a in sys.argv[2].split(','):
    d = (json.loads(get(f'https://store.steampowered.com/api/appdetails?appids={a}&l=english&cc=us') or b'{}').get(a) or {}).get('data') or {}; print('APP', a, d.get('name'), flush=True)
    B = f'https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{a}/'; L = {n.split('.')[0]: B + n for n in ('library_600x900_2x.jpg', 'library_hero_2x.jpg', 'library_hero.jpg', 'logo_2x.png', 'logo.png', 'capsule_616x353.jpg')}
    for k in ('header_image', 'background_raw'): L[k] = d.get(k)
    for i, s in enumerate(d.get('screenshots', [])): L[f'shot{i:02d}'] = s['path_full'].split('?')[0]
    for n, u in L.items():
        b = get(u) if u else None
        if b: open(f'{O}/{a}_{n}.' + ('png' if 'logo' in n else 'jpg'), 'wb').write(b); print(' ', n, len(b), flush=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', O + '/*.jpg', '-vf', 'scale=300:200:force_original_aspect_ratio=decrease,pad=300:200:(ow-iw)/2:(oh-ih)/2,tile=8x12', '-frames:v', '1', '-q:v', '5', O + '/00_sheet.jpg'])
open(O + '/00_list.txt', 'w').write('\n'.join(sorted(x for x in os.listdir(O) if x.endswith('.jpg') and x[0] != '0')))
