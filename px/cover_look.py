"""Blind look at covers at phone size (free Gemini, no title given). cover_look.py DIR OUT.json"""
import sys, glob, os, json, base64, subprocess as sp, urllib.request, re, time
D, OUT = sys.argv[1:3]; H = {'x-goog-api-key': os.environ['GEMINI_API_KEY'].strip(), 'Content-Type': 'application/json'}; API = 'https://generativelanguage.googleapis.com/v1beta/models'
ml = [x['name'].split('/')[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + '?pageSize=200', headers=H), timeout=60)).get('models', []) if 'generateContent' in x.get('supportedGenerationMethods', [])]
ver = lambda n: float((re.findall(r'gemini-(\d+(?:\.\d+)?)', n) or [0])[0]); ml = sorted([n for n in ml if n.startswith('gemini') and 'flash' in n and not re.search('tts|image|embed|live|audio|exp|thinking|customtools|omni|nano', n)], key=lambda n: ('lite' not in n, ver(n)), reverse=True)[:6]
P = ('You scroll on your phone. This is one small video cover, you do not see the title. Be a blunt 20 year old gamer. Answer ONLY JSON: {"game":"which game is it (or unknown)","happening":"what is going on, one sentence","question":"the question it puts in your head, or none","words_read":"the words you can read","click":1-10,"weak":"the one thing that hurts it most, max 12 words"}')
R = {}
for f in sorted(glob.glob(D + '/*.jpg')):
    q = '/tmp/s.jpg'; W = 168 if 'thumb' in f else 190; sp.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'scale={W}:-2:flags=area,scale=iw*3:-2:flags=bilinear', '-q:v', '3', q], check=True); n = os.path.basename(f); R[n] = []
    for k in range(2):
        for a in range(6):
            try:
                b = json.dumps({'contents': [{'parts': [{'text': P}, {'inline_data': {'mime_type': 'image/jpeg', 'data': base64.b64encode(open(q, 'rb').read()).decode()}}]}], 'generationConfig': {'temperature': .5, 'response_mime_type': 'application/json'}}).encode()
                j = json.loads(json.load(urllib.request.urlopen(urllib.request.Request(f'{API}/{ml[(a + k) % len(ml)]}:generateContent', data=b, headers=H), timeout=60))['candidates'][0]['content']['parts'][0]['text']); R[n].append(j); print(n, json.dumps(j), flush=True); break
            except Exception as e: print('ERR', str(e)[:60], flush=True); time.sleep(4)
json.dump(R, open(OUT, 'w'), indent=1)
