"""Free Gemini watches the finished video cold (no plan given) and marks it. usage: viewer_score.py video.mp4 title [cover.jpg] out.json
Public log gets marks only; the reasons go to out.json (Drive)."""
import base64, json, os, re, subprocess, sys, time, urllib.request
V, TITLE, OUT = sys.argv[1], sys.argv[2], sys.argv[-1]; COVER = sys.argv[3] if len(sys.argv) > 4 and os.path.exists(sys.argv[3]) else None
K = os.environ['GEMINI_API_KEY'].strip(); H = {'x-goog-api-key': K, 'Content-Type': 'application/json'}; API = 'https://generativelanguage.googleapis.com/v1beta/models'
LONG = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', V], capture_output=True, text=True).stdout) > 90
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', "scale='if(gt(iw,ih),%d,%d)':-2" % ((640, 360) if LONG else (1280, 720)), '-r', '10' if LONG else '24', '-c:v', 'libx264', '-crf', '31' if LONG else '23', '-c:a', 'aac', '-b:a', '96k', '/tmp/v.mp4'], check=True)
b = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
P = ('You are a normal American gamer scrolling your phone. You were not told anything about this video and nobody told you what it tries to do. Be a harsh, honest critic; 7 means good, 9 is rare. '
     'Fact: GTA 6 came out on November 19, 2026, after your training, and this footage is really from it, so do not judge which game it is. ' + f'Its title is: "{TITLE}". ' + ('The picture before the video is its cover. ' if COVER else '') + 'Watch with sound. Answer ONLY JSON: {"swipe_second": number or null, "story_in_one_sentence": "...", '
     '"marks": {"title_cover":1-10,"opening":1-10,"clarity":1-10,"pace":1-10,"visual_quality":1-10,"voice":1-10,"ending":1-10,"overall":1-10}, '
     '"confusing_moments":[{"t":seconds,"why":"..."}], "text_problems":[{"t":seconds,"why":"overlap, unreadable, cut off"}], "voice_problems":[{"t":seconds,"why":"..."}], "best_moment":"...", "top_3_fixes":["..."], "would_comment":"what you would write, or nothing"}')
pt = ([{'text': 'COVER:'}, {'inline_data': {'mime_type': 'image/jpeg', 'data': b(COVER)}}] if COVER else []) + [{'inline_data': {'mime_type': 'video/mp4', 'data': b('/tmp/v.mp4')}, 'video_metadata': {'fps': 4 if os.path.getsize('/tmp/v.mp4') < 9e6 else 1}}, {'text': P}]
ml = [m['name'].split('/')[-1] for m in json.load(urllib.request.urlopen(urllib.request.Request(API + '?pageSize=200', headers=H), timeout=60)).get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
ver = lambda n: float((re.findall(r'gemini-(\d+(?:\.\d+)?)', n) or [0])[0])
ml = sorted([n for n in ml if n.startswith('gemini') and 'flash' in n and not re.search('tts|image|embed|live|audio|exp|omni|nano', n)], key=lambda n: ('lite' not in n, ver(n), 'preview' not in n), reverse=True); ml = ['gemini-3.5-flash-lite'] + [m for m in ml if 'lite' not in m][:4]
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
# ---- blind side by side with big creators' Shorts (REFS = "id,id"): same judge, same call, mixed order, no names, no view counts
refs = [r.strip() for r in os.environ.get('REFS', '').split(',') if r.strip()]
if refs:
    import random
    names = ['OURS'] + refs; cmp_ = []
    Q = ('You are a normal American gamer scrolling Shorts. You see %d Shorts one after another, from different channels. Judge each by the SAME harsh scale (7 good, 9 rare). Watch with sound. Answer ONLY JSON: '
         '{"shorts":[{"n":1,"swipe_second":number or null,"story":"one sentence","marks":{"opening":1-10,"clarity":1-10,"pace":1-10,"visual_quality":1-10,"voice":1-10 or null if none,"ending":1-10,"overall":1-10},'
         '"seconds_0_2":"what I see and hear","seconds_2_5":"...","seconds_5_10":"...","rest":"..."}], "ranking":[best to worst n],'
         '"for_each_window_which_short_holds_me_best":{"0-2":n,"2-5":n,"5-10":n,"rest":n}, "what_the_best_does_that_the_others_do_not":"...", "concrete_fixes":{"1":["..."],"2":["..."]}}')
    for seed in (1, 2):
        o = names[:]; random.Random(seed).shuffle(o); pt = []
        for i, n in enumerate(o): pt += [{'text': f'SHORT {i + 1}:'}, {'inline_data': {'mime_type': 'video/mp4', 'data': b('/tmp/v.mp4')}} if n == 'OURS' else {'file_data': {'file_uri': f'https://www.youtube.com/watch?v={n}'}}]
        for m in ml:
            if time.time() - T0 > 900: break
            try:
                r = urllib.request.Request(f'{API}/{m}:generateContent', data=json.dumps({'contents': [{'parts': pt + [{'text': Q % len(o)}]}], 'generationConfig': {'temperature': .3, 'seed': seed, 'response_mime_type': 'application/json'}}).encode(), headers=H)
                j = json.loads(json.load(urllib.request.urlopen(r, timeout=150))['candidates'][0]['content']['parts'][0]['text']); j = j[0] if isinstance(j, list) else j
                j['order'] = o; j['model'] = m; cmp_.append(j)
                for x in j['shorts']: print('SIDE', seed, m, o[int(x['n']) - 1], json.dumps(x['marks']), 'swipe', x.get('swipe_second'), flush=True)
                print('RANK', [o[int(k) - 1] for k in j['ranking']], flush=True); break
            except Exception as e: print('ERR', m, str(e)[:90], (e.read().decode()[:160].replace(chr(10), ' ') if hasattr(e, 'read') else ''), flush=True); time.sleep(5)
    json.dump({'cold': res, 'side_by_side': cmp_}, open(OUT, 'w'), indent=1, ensure_ascii=False)
