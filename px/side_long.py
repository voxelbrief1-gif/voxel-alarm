"""side_long.py ours.mp4 "ID:seconds,ID:seconds" out.json : blind side by side of a long with its models, three windows (first 30 s, middle, last 30 s). Log = marks only."""
import base64, json, os, random, re, subprocess, sys, time, urllib.request
V, R, OUT = sys.argv[1:4]; K = os.environ['GEMINI_API_KEY'].strip(); H = {'x-goog-api-key': K, 'Content-Type': 'application/json'}; API = 'https://generativelanguage.googleapis.com/v1beta/models'
D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', V], capture_output=True, text=True).stdout); refs = [(a.split(':')[0], int(a.split(':')[1])) for a in R.split(',')]
win = lambda n: {'first': (0, 30), 'middle': (int(n / 2) - 15, int(n / 2) + 15), 'end': (int(n) - 30, int(n))}
Q = ('You are a normal American gamer on YouTube. You see the same part (%s) of %d long videos about GTA 6 from different channels. GTA 6 came out on November 19, 2026, after your training; the footage is real. Judge each by the SAME harsh scale (7 good, 9 rare). Watch with sound. Answer ONLY JSON: '
     '{"clips":[{"n":1,"what_happens":"one sentence","marks":{"holds_me":1-10,"clarity":1-10,"pace":1-10,"picture":1-10,"voice":1-10},"weakest_second":number,"why":"..."}],"ranking":[best to worst n],"what_the_best_does_better":"...","fix_for_each":{"1":"...","2":"..."}}')
out = {}
for w in os.environ.get('WINDOWS', 'first middle end').split():
    a, b = win(D)[w]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', '30', '-i', V, '-vf', 'scale=960:-2', '-r', '24', '-c:v', 'libx264', '-crf', '25', '-c:a', 'aac', '-b:a', '96k', '/tmp/w.mp4'], check=True); B = base64.b64encode(open('/tmp/w.mp4', 'rb').read()).decode(); out[w] = []
    for seed in (1, 2):
        o = ['OURS'] + refs; random.Random(seed).shuffle(o); pt = []
        for i, n in enumerate(o):
            pt.append({'text': f'CLIP {i + 1}:'})
            if n == 'OURS': pt.append({'inline_data': {'mime_type': 'video/mp4', 'data': B}})
            else: s, e = win(n[1])[w]; pt.append({'file_data': {'file_uri': f'https://www.youtube.com/watch?v={n[0]}'}, 'video_metadata': {'start_offset': f'{s}s', 'end_offset': f'{e}s'}})
        nm = [x if x == 'OURS' else x[0] for x in o]
        for m in ('gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite', 'gemini-3.5-flash-lite', 'gemini-3.5-flash-lite'):
            try:
                r = urllib.request.Request(f'{API}/{m}:generateContent', data=json.dumps({'contents': [{'parts': pt + [{'text': Q % (w + ' 30 seconds', len(o))}]}], 'generationConfig': {'temperature': .3, 'seed': seed, 'response_mime_type': 'application/json'}}).encode(), headers=H)
                j = json.loads(json.load(urllib.request.urlopen(r, timeout=150))['candidates'][0]['content']['parts'][0]['text']); j = j[0] if isinstance(j, list) else j; j.update(order=nm, model=m); out[w].append(j)
                for x in j['clips']: print('LONG', w, seed, m, nm[int(x['n']) - 1], json.dumps(x['marks']), flush=True)
                print('RANK', w, [nm[int(k) - 1] for k in j['ranking']], flush=True); break
            except Exception as e: print('ERR', m, str(e)[:90], flush=True); time.sleep(20)
json.dump(out, open(OUT, 'w'), indent=1, ensure_ascii=False)
