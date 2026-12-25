#!/bin/bash
# Poly Haven (CC0) assets -> orphan branch px-fleas-assets (no private files, no videos)
set -e
python3 - <<'P'
import json,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'px-assets/1.0'}
def raw(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120).read()
g=lambda u: json.loads(raw(u))
M='vintage_electric_kettle vintage_microwave electric_stove croissant food_kiwi_01 wooden_cutting_board wooden_spoon brass_pot_01 tea_set_01 lemon yellow_onion hamburger_buns pot_enamel_01 bananas food_lime_01 wine_bottles_01 wooden_bowl_01 jug_01 food_ginger_01 food_pears_asian_01 lightbulb_01 potted_plant_04 hanging_industrial_lamp food_apple_01 brass_candleholders wooden_lantern_01'.split()
jobs=[]
for m in M:
    f=g(f'https://api.polyhaven.com/files/{m}')['gltf']; r='2k' if '2k' in f else sorted(f)[0]; e=f[r]['gltf']
    jobs.append((e['url'],f'a/models/{m}/{m}.gltf')); jobs+=[(v['url'],f'a/models/{m}/{k}') for k,v in e['include'].items()]
for h in 'kiara_interior warm_restaurant_night blinds cayley_interior studio_country_hall brown_photostudio_02'.split():
    f=g(f'https://api.polyhaven.com/files/{h}'); jobs.append((f['hdri']['2k']['hdr']['url'],f'a/hdri/{h}_2k.hdr')); jobs.append((f['tonemapped']['url'],f'a/hdri/{h}_tm.jpg'))
for t in 'kitchen_wood wood_table_001 wood_table_worn black_walnut_veneer_01 interior_tiles rough_linen gingham_check'.split():
    f=g(f'https://api.polyhaven.com/files/{t}')
    for k in ('Diffuse','nor_gl','Rough'):
        if k in f: jobs.append((f[k]['2k']['jpg']['url'],f'a/tex/{t}_{k}.jpg'))
def d(j):
    os.makedirs(os.path.dirname(j[1]),exist_ok=True); open(j[1],'wb').write(raw(j[0]))
list(ThreadPoolExecutor(12).map(d,jobs)); print('files',len(jobs))
P
du -sh a a/models/* | sort -h | tail -8
cd a; git init -q -b px-fleas-assets; git config user.name px-bot; git config user.email px-bot@users.noreply.github.com
printf 'Poly Haven assets, CC0 (polyhaven.com/license). Used by the Playnox kitchen Short.\n' > README.md
git add -A; git commit -qm "CC0 kitchen assets from Poly Haven"
git push -q -f "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}" px-fleas-assets && echo PUSHED
