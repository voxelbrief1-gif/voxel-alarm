# Watch public YouTube videos with Gemini (file_data = public YouTube URL) and print a second-by-second breakdown. Log only.
import os, json, sys, time, urllib.request
KEY = os.environ['GEMINI_API_KEY']; VIDS = [v.strip() for v in os.environ['VIDS'].split(',') if v.strip()]
H = {'x-goog-api-key': KEY, 'Content-Type': 'application/json'}
def req(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=H)
    return json.load(urllib.request.urlopen(r, timeout=600))
names = [m['name'] for m in req('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200').get('models', [])
         if 'generateContent' in m.get('supportedGenerationMethods', [])]
pref = [os.environ.get('GEM_MODEL', '')] + sorted([n for n in names if 'flash' in n and 'lite' not in n and 'image' not in n and 'tts' not in n and 'live' not in n], reverse=True)
models = [p for p in pref if p and p in names] or names[:1]
print('MODELS TRY:', models[:4])
PROMPT = open(os.environ.get('PROMPT_FILE') or 'px/gem_prompt.txt').read()
for vid in VIDS:
    vid, _, note = vid.partition(':')
    body = {'contents': [{'parts': [{'file_data': {'file_uri': f'https://www.youtube.com/watch?v={vid}'}}, {'text': PROMPT + ('\nThis video is: ' + note if note else '')}]}],
            'generationConfig': {'temperature': 0.2, 'mediaResolution': 'MEDIA_RESOLUTION_LOW' if os.environ.get('LOWRES') else 'MEDIA_RESOLUTION_MEDIUM'}}
    out = None
    for m in models[:3]:
        try:
            d = req(f'https://generativelanguage.googleapis.com/v1beta/{m}:generateContent', body)
            out = ''.join(p.get('text', '') for p in d['candidates'][0]['content']['parts']); used = m; break
        except Exception as e:
            msg = e.read().decode()[:300] if hasattr(e, 'read') else str(e)[:300]
            print(f'FAIL {vid} {m}: {msg}'); time.sleep(5)
    print(f'\n\n######## VIDEO {vid} ({used if out else "none"}) ########\n{out or "NO OUTPUT"}\n######## END {vid} ########', flush=True)
    time.sleep(8)
