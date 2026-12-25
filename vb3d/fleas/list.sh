#!/bin/bash
# List Poly Haven CC0 models/HDRIs/textures that fit a kitchen
python3 - <<'P'
import json,urllib.request
def g(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'px-assets/1.0'}),timeout=60))
m=g('https://api.polyhaven.com/assets?t=models')
print('MODELS',len(m)); print(' '.join(f"{k}" for k,v in m.items() if set(map(str.lower,v['categories']+v['tags']))&{'food','kitchen','fruit','vegetable','cooking','appliances','utensils','cutlery','tableware','drink','cup','mug','bowl','plate','jar','bottle','containers','pot','pan','bread','cake','spice','dishes','decorative','lighting'}))
h=g('https://api.polyhaven.com/assets?t=hdris'); print('HDRI',' '.join(k for k,v in h.items() if 'indoor' in v['categories'] ))
print('KITCHENISH',[(k,v['tags']) for k,v in h.items() if any(w in ' '.join(v['tags']+[k]).lower() for w in ('kitchen','cafe','restaurant','apartment','dining'))])
t=g('https://api.polyhaven.com/assets?t=textures'); print('TEX',' '.join(k for k,v in t.items() if set(v['categories'])&{'wood','marble','tiles','fabric','cardboard','paper'} or 'paper' in k or 'cardboard' in k))
P
