"""Joins the recorded lines of several specs (one voice each) and has free Gemini rank them blind, all in one call.
usage: vjudge.py WORK a.json b.json ...   prints scores only, never script text (public log)"""
import base64, hashlib, json, os, random, re, subprocess, sys, time, urllib.request
W = sys.argv[1]; K = os.environ.get('GEMINI_API_KEY', '').strip(); names = sys.argv[2:]
def vkey(S, ln): return 'v_' + hashlib.md5(json.dumps([ln.get('say', ln['text']), ln.get('ex', .6), ln.get('cfg', .4), ln.get('temp', .8), ln.get('tempo', S.get('tempo', 1.0)), ln.get('gain', 0), ln.get('seed', S.get('seed', 7)), S.get('voice', '')]).encode()).hexdigest()
def find(S, ln):
    k = vkey(S, ln)
    for n in os.listdir(f'{W}/vo'):
        if n.endswith('.wav') and k.startswith(n[:-4]): return f'{W}/vo/{n}'
import numpy as np, soundfile as sf, librosa
clips = {}
for n in names:
    S = json.load(open(f'{W}/{n}')); parts = []; miss = 0; st = []
    for ln in S['lines']:
        p = find(S, ln)
        if not p: miss += 1; continue
        x, sr = sf.read(p); parts += [x, np.zeros(int(sr * ln.get('pause', .25)))]
        y = librosa.resample(x.astype('float32'), orig_sr=sr, target_sr=16000); f, v, _ = librosa.pyin(y, fmin=60, fmax=350, sr=16000); f = f[~np.isnan(f)]
        if len(f) > 5: st.append((np.median(f), 12 * np.std(np.log2(f / np.median(f))), len(ln['text'].split()) / (len(x) / sr)))
    print('CLIP', n, 'missing', miss, 'pitch %.0f Hz  movement %.1f semitones  pace %.2f words/s' % tuple(np.mean(st, 0)) if st else '', flush=True)
    if parts:
        sf.write(f'{W}/j.wav', np.concatenate(parts), sr); q = f'{W}/out/vtest_{n[:-5]}.mp3'; os.makedirs(f'{W}/out', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/j.wav', '-b:a', '96k', q], check=True); clips[n] = q
H = {'x-goog-api-key': K, 'Content-Type': 'application/json'}; API = 'https://generativelanguage.googleapis.com/v1beta/models'
ml = [m['name'].split('/')[-1] for m in json.load(urllib.request.urlopen(urllib.request.Request(API + '?pageSize=200', headers=H), timeout=60)).get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
def ver(n): v = re.findall(r'gemini-(\d+(?:\.\d+)?)', n); return float(v[0]) if v else 0
ml = sorted([n for n in ml if n.startswith('gemini') and 'flash' in n and not re.search('tts|image|embed|live|audio|exp|thinking|nano', n)], key=lambda n: ('preview' not in n, 'lite' not in n, ver(n)), reverse=True)[:6]; print('MODELS', ml)
P = ('You hire voice actors. You hear %d takes of the same script by different male narrators for a YouTube gaming story channel. Judge the voice only. '
     'Would a normal viewer believe a real person recorded it? Listen for flat or repeating melody, buzz, slurred or cut words, wrong emphasis, wrong emotion, odd pauses. '
     'Answer ONLY JSON: {"takes":[{"take":1,"human":1-10,"emotion":1-10,"energy":1-10,"glitches":"short"}],"best":take number,"why":"short"}')
tot = {n: [] for n in clips}
for seed in (1, 2, 3):
    o = list(clips); random.Random(seed).shuffle(o); pt = [{'text': P % len(o)}]
    for i, n in enumerate(o): pt += [{'text': f'Take {i + 1}:'}, {'inline_data': {'mime_type': 'audio/mp3', 'data': base64.b64encode(open(clips[n], 'rb').read()).decode()}}]
    for m in ml:
        try:
            r = urllib.request.Request(f'{API}/{m}:generateContent', data=json.dumps({'contents': [{'parts': pt}], 'generationConfig': {'temperature': .2, 'response_mime_type': 'application/json'}}).encode(), headers=H)
            j = json.loads(json.load(urllib.request.urlopen(r, timeout=90))['candidates'][0]['content']['parts'][0]['text'])
            for t in j['takes']: n = o[int(t['take']) - 1]; tot[n].append((t['human'], t['emotion'], t['energy'])); print(m, n, t['human'], t['emotion'], t['energy'], str(t.get('glitches'))[:120])
            print('BEST', o[int(j['best']) - 1], str(j.get('why'))[:160], flush=True); break
        except Exception as e: print('ERR', m, str(e)[:90], flush=True); time.sleep(3)
for n, t in tot.items(): print('TOTAL', n, np.round(np.mean(t, 0), 1) if t else 'none')
