"""Free Gemini watches the finished video cold (no plan given) and marks it. usage: viewer_score.py video.mp4 title [cover.jpg] out.json
Public log gets marks only; the reasons go to out.json (Drive)."""
import base64, json, os, re, subprocess, sys, time, urllib.request
V, TITLE, OUT = sys.argv[1], sys.argv[2], sys.argv[-1]; COVER = sys.argv[3] if len(sys.argv) > 4 and os.path.exists(sys.argv[3]) else None
K = os.environ['GEMINI_API_KEY'].strip(); H = {'x-goog-api-key': K, 'Content-Type': 'application/json'}; API = 'https://generativelanguage.googleapis.com/v1beta/models'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', "scale='if(gt(iw,ih),1280,720)':-2", '-r', '24', '-c:v', 'libx264', '-crf', '23', '-c:a', 'aac', '-b:a', '96k', '/tmp/v.mp4'], check=True)
b = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
P = ('You are a normal American gamer scrolling your phone. You were not told anything about this video and nobody told you what it tries to do. Be a harsh, honest critic; 7 means good, 9 is rare. '
     f'Its title is: "{TITLE}". ' + ('The picture before the video is its cover. ' if COVER else '') + 'Watch with sound. Answer ONLY JSON: {"swipe_second": number or null, "story_in_one_sentence": "...", '
     '"marks": {"title_cover":1-10,"opening":1-10,"clarity":1-10,"pace":1-10,"visual_quality":1-10,"voice":1-10,"ending":1-10,"overall":1-10}, '
     '"confusing_moments":[{"t":seconds,"why":"..."}], "text_problems":[{"t":seconds,"why":"overlap, unreadable, cut off"}], "voice_problems":[{"t":seconds,"why":"..."}], "best_moment":"...", "top_3_fixes":["..."], "would_comment":"what you would write, or nothing"}')
pt = ([{'text': 'COVER:'}, {'inline_data': {'mime_type': 'image/jpeg', 'data': b(COVER)}}] if COVER else []) + [{'inline_data': {'mime_type': 'video/mp4', 'data': b('/tmp/v.mp4')}, 'video_metadata': {'fps': 4 if os.path.getsize('/tmp/v.mp4') < 9e6 else 1}}, {'text': P}]
ml = [m['name'].split('/')[-1] for m in json.load(urllib.request.urlopen(urllib.request.Request(API + '?pageSize=200', headers=H), timeout=60)).get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
ver = lambda n: float((re.findall(r'gemini-(\d+(?:\.\d+)?)', n) or [0])[0])
ml = sorted([n for n in ml if n.startswith('gemini') and 'flash' in n and not re.search('tts|image|embed|live|audio|exp|omni|nano', n)], key=lambda n: ('lite' not in n, ver(n), 'preview' not in n), reverse=True)[:6]
print('MODELS', ml, os.path.getsize('/tmp/v.mp4') // 1000, 'KB', flush=True); res = []; T0 = time.time()
for seed in (1, 2):
    for m in ml:
        if time.time() - T0 > 420: break
        try:
            r = urllib.request.Request(f'{API}/{m}:generateContent', data=json.dumps({'contents': [{'parts': pt}], 'generationConfig': {'temperature': .4, 'seed': seed, 'response_mime_type': 'application/json'}}).encode(), headers=H)
            j = json.loads(json.load(urllib.request.urlopen(r, timeout=110))['candidates'][0]['content']['parts'][0]['text']); j = j[0] if isinstance(j, list) else j
            res.append(dict(j, model=m)); print('VIEWER', seed, m, json.dumps(j['marks']), 'swipe', j.get('swipe_second'), flush=True); break
        except Exception as e: print('ERR', m, str(e)[:100], (e.read().decode()[:160].replace(chr(10), ' ') if hasattr(e, 'read') else ''), flush=True); time.sleep(4)
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
