"""Phone feed test: our covers (*.jpg in DIR) among rivals' (public thumbnails), shuffled, small; free vision models say which they tap first. cover_rank.py DIR id,id,.. OUT.json"""
import sys, glob, os, json, base64, random, re, time, urllib.request, io
from PIL import Image, ImageDraw
D, IDS, OUT = sys.argv[1], [x for x in sys.argv[2].split(',') if x], sys.argv[3]; T = {}
for f in sorted(glob.glob(D + '/thumb_*.jpg')): T['OURS_' + os.path.basename(f)[6:-4]] = Image.open(f).convert('RGB')
for i in IDS:
    try: T['rival_' + i[:4]] = Image.open(io.BytesIO(urllib.request.urlopen(f'https://i.ytimg.com/vi/{i}/hqdefault.jpg', timeout=30).read())).convert('RGB').crop((0, 45, 480, 315))
    except Exception as e: print('no thumb', i[:4], str(e)[:50])
P = 'This is your phone feed with numbered video thumbnails, no titles. The game is out and you play it. Be honest like a normal 20 year old gamer. Answer ONLY JSON: {"order":[numbers, the one you would tap first to the one you would skip],"why_first":"max 12 words","why_last":"max 12 words","understand":{"number":"what the video is about, max 8 words"}}'
def feed(names):
    im = Image.new('RGB', (2 * 340 + 30, ((len(names) + 1) // 2) * 210 + 10), (15, 15, 15)); d = ImageDraw.Draw(im)
    for k, n in enumerate(names): x, y = 10 + (k % 2) * 350, 10 + (k // 2) * 210; im.paste(T[n].resize((168, 94), Image.BOX).resize((336, 189), Image.BILINEAR), (x, y)); d.rectangle((x, y, x + 26, y + 20), fill=(0, 0, 0)); d.text((x + 6, y + 4), str(k + 1), fill=(255, 255, 0))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=90); return base64.b64encode(b.getvalue()).decode()
def oai(url, key, model, img, js=True):
    q = {'model': model, 'temperature': .6, 'max_tokens': 500, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': P}, {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + img}}]}]}
    r = urllib.request.Request(url, data=json.dumps(q).encode(), headers={'Authorization': 'Bearer ' + os.environ[key].strip(), 'Content-Type': 'application/json', 'User-Agent': 'curl/8'}); return json.load(urllib.request.urlopen(r, timeout=90))['choices'][0]['message']['content']
GH, GQ, OR = 'https://models.github.ai/inference/chat/completions', 'https://api.groq.com/openai/v1/chat/completions', 'https://openrouter.ai/api/v1/chat/completions'
M = [(GH, 'GITHUB_TOKEN', m) for m in ('openai/gpt-4.1', 'openai/gpt-4o', 'openai/gpt-4.1-mini', 'meta/Llama-4-Maverick-17B-128E-Instruct-FP8', 'mistral-ai/mistral-medium-2505')]
try: M += [(GQ, 'GROQ_API_KEY', m['id']) for m in json.load(urllib.request.urlopen(urllib.request.Request('https://api.groq.com/openai/v1/models', headers={'Authorization': 'Bearer ' + os.environ['GROQ_API_KEY'].strip(), 'User-Agent': 'curl/8'}), timeout=30))['data'] if re.search('llama-4|vision|vl', m['id'].lower())][:2]
except Exception as e: print('groq', str(e)[:60])
try: M += [(OR, 'OPENROUTER_API_KEY', m['id']) for m in json.load(urllib.request.urlopen('https://openrouter.ai/api/v1/models', timeout=30))['data'] if m['id'].endswith(':free') and 'image' in (m.get('architecture', {}).get('input_modalities') or [])][:4]
except Exception as e: print('or', str(e)[:60])
GM = 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'
try:
    ids = [m['name'].split('/')[-1] for m in json.load(urllib.request.urlopen(urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200', headers={'x-goog-api-key': os.environ['GEMINI_API_KEY'].strip()}), timeout=40))['models']]
    M = [(GM, 'GEMINI_API_KEY', x) for x in [i for i in ids if i.startswith('gemma')][-3:] + [i for i in ids if 'flash-lite' in i and 'preview' not in i][-2:]] + M; print([m[2] for m in M])
except Exception as e: print('gm', str(e)[:60])
R, S = [], {}
for u, k, m in M:
    for rep in range(3):
        n = list(T); random.Random(hash(m) + rep).shuffle(n)
        try:
            j = json.loads(re.search(r'\{.*\}', oai(u, k, m, feed(n)), re.S)[0]); o = [n[int(x) - 1] for x in j['order'] if 0 < int(x) <= len(n)]
            for p, x in enumerate(o): S.setdefault(x, []).append(p + 1)
            R.append(dict(m=m, order=o, first=j.get('why_first'), last=j.get('why_last'), und={n[int(a) - 1]: b for a, b in (j.get('understand') or {}).items() if str(a).isdigit() and 0 < int(a) <= len(n)})); print(m.split('/')[-1], o, '|', j.get('why_first'), '|', j.get('why_last'), flush=True)
        except Exception as e: print('ERR', m.split('/')[-1], str(e)[:70], flush=True); break
        time.sleep(3)
for x, v in sorted(S.items(), key=lambda z: sum(z[1]) / len(z[1])): print('MEAN PLACE', x, round(sum(v) / len(v), 2), 'first', v.count(1), 'of', len(v))
for x in T:
    if x.startswith('OURS'): print(x, 'READ AS', [r['und'].get(x) for r in R if r['und'].get(x)][:5])
json.dump(R, open(OUT, 'w'), indent=1)
