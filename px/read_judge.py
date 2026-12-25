"""Blind ranking of whole-script reads (free Gemini hears shuffled, renamed clips). read_judge.py <reads dir> out.json [rounds] [per call]
Marks: real person, American, under 30, emotion, clean. Log = ids and marks only; reasons go to out.json (Drive)."""
import sys, json, glob, os, random, base64, subprocess, time, re, urllib.request, collections
D, OUT = sys.argv[1:3]; RN = int(sys.argv[3]) if len(sys.argv) > 3 else 3; PER = int(sys.argv[4]) if len(sys.argv) > 4 else 7
K = os.environ['GEMINI_API_KEY'].strip(); H = {'x-goog-api-key': K, 'Content-Type': 'application/json'}; API = 'https://generativelanguage.googleapis.com/v1beta/models'
ml = [x['name'].split('/')[-1] for x in json.load(urllib.request.urlopen(urllib.request.Request(API + '?pageSize=200', headers=H), timeout=60)).get('models', []) if 'generateContent' in x.get('supportedGenerationMethods', [])]
ver = lambda n: float((re.findall(r'gemini-(\d+(?:\.\d+)?)', n) or [0])[0])
ml = sorted([n for n in ml if n.startswith('gemini') and 'flash' in n and not re.search('tts|image|embed|live|audio|exp|thinking|customtools|omni|nano', n)], key=lambda n: ('lite' not in n, ver(n)), reverse=True)[:6]; print('MODELS', ml, flush=True)
fs = []
for f in sorted(glob.glob(D + '/*.wav')):
    j = f[:-4] + '.json'; q = json.load(open(j)) if os.path.exists(j) else {}
    if q and (q.get('match', 1) < .9 or not 16 < q['dur'] < 50): print('SKIP', os.path.basename(f), round(q['match'], 2), round(q['dur'], 1)); continue
    m = f'/tmp/{os.path.basename(f)[:-4]}.mp3'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '128k', m], check=True); fs.append(m)
P = ('You hear %d recordings of the same short gaming story, each by a different voice. Some may be real people, some may be computer voices. You are a picky young American listener with good headphones. '
     'For each: "real" = how sure you are it is a real human being and not a computer voice (10 = surely human), "american" = native American accent, "age" = your guess of his age in years, "emotion" = does the feeling change with the story and pull you in, '
     '"clean" = no buzz, slur, cut, wrong word or odd stress. Use the whole 1-10 scale, no two recordings with the same total. Name the exact words that sound fake or flat. '
     'Answer ONLY JSON: {"takes":[{"n":1,"real":1-10,"american":1-10,"male":true,"age":number,"emotion":1-10,"clean":1-10,"fake_or_flat_words":["..."],"why":"max 15 words"}],"best_n":n}')
S = collections.defaultdict(list); T0 = time.time()
for rd in range(RN):
    o = fs[:]; random.Random(rd * 11 + 3).shuffle(o)
    for g in range(0, len(o), PER):
        c = o[g:g + PER]
        if len(c) < 3: c = o[-PER:]
        pt = [{'text': P % len(c)}]
        for i, m in enumerate(c): pt += [{'text': f'Recording {i + 1}:'}, {'inline_data': {'mime_type': 'audio/mp3', 'data': base64.b64encode(open(m, 'rb').read()).decode()}}]
        for a in range(8):
            mm = ml[(a + rd) % len(ml)]
            if time.time() - T0 > 1500: break
            try:
                r = urllib.request.Request(f'{API}/{mm}:generateContent', data=json.dumps({'contents': [{'parts': pt}], 'generationConfig': {'temperature': .2, 'response_mime_type': 'application/json'}}).encode(), headers=H)
                j = json.loads(json.load(urllib.request.urlopen(r, timeout=150))['candidates'][0]['content']['parts'][0]['text']); j = j if isinstance(j, dict) else {'takes': j}
                for t in j['takes']: S[os.path.basename(c[int(t['n']) - 1])[:-4]].append(dict(t, model=mm))
                break
            except Exception as e: print('ERR', mm, str(e)[:80], flush=True); time.sleep(6)
tot = lambda v: sum(t['real'] * 2 + t['american'] + t['emotion'] * 1.5 + t['clean'] - (3 if t['age'] > 32 else 0) for t in v) / len(v) / 5.5
for n in sorted(S, key=lambda n: -tot(S[n])): print('%-16s %.2f ' % (n, tot(S[n])), ' | '.join('%s/%s/%s/%s age%s' % (t['real'], t['american'], t['emotion'], t['clean'], t['age']) for t in S[n]), flush=True)
json.dump({n: {'total': tot(v), 'marks': v} for n, v in S.items()}, open(OUT, 'w'), indent=1, ensure_ascii=False)
