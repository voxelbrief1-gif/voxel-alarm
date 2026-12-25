# First 3 seconds of public Shorts: Gemini watches 0-5 s at 10 frames a second (JSON to Drive, marks to log), and YouTube's own public first-frame + cover pictures go on a private sheet.
import os, json, re, time, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
K = os.environ['GEMINI_API_KEY'].strip(); H = {'x-goog-api-key': K, 'Content-Type': 'application/json'}; API = 'https://generativelanguage.googleapis.com/v1beta/models'
ids = [x.strip() for x in os.environ['FID'].split(',') if x.strip()]; O = '/tmp/fr'; os.makedirs(O + '/img', exist_ok=True)
def pic(i):
    for n in ('frame0', 'oardefault', 'oar1', 'oar2', 'oar3', 'maxresdefault', 'hq720'):
        try:
            b = urllib.request.urlopen(f'https://i.ytimg.com/vi/{i}/{n}.jpg', timeout=20).read()
            if len(b) > 2000: open(f'{O}/img/{i}_{n}.jpg', 'wb').write(b)
        except Exception: pass
with ThreadPoolExecutor(8) as ex: list(ex.map(pic, ids))
print('PICS', len(os.listdir(O + '/img')), flush=True)
if os.environ.get('TIMES') == 'pics': sys.exit()
import shutil; shutil.rmtree(O + '/img')  # Drive is full: numbers only
P = '''You see only the first 5 seconds of a YouTube Short, 10 frames a second, with sound. Report only what is really there; write null when unsure. Do not judge if it is good. Answer ONLY JSON:
{"t0":{"picture":"what fills the screen at 0.0 s, one sentence","subject":"the one main thing","subject_share_of_frame_percent":n,"full_screen_9_16":true/false,"is":"gameplay|3d animation|2d animation|real photo|real video|graphic card|face cam|split screen","moving_already":true/false,"brightness":"bright|mid|dark","text":"exact words on screen or none","text_words":n},
"t05":{"picture":"what changed since 0.0","text":"..."},"t1":{"picture":"...","text":"..."},"t2":{"picture":"...","text":"..."},
"cut_times":[seconds of every hard cut in 0-5],"first_cut_or_big_change_s":n,
"voice_starts_s":n or null,"spoken_by_1s":"exact words","spoken_by_2s":"exact words","spoken_first_sentence":"exact words","first_sentence_ends_s":n,
"sound_at_0":"voice|music|sound effect|game sound|silence, list all","hard_sound_hit_s":n or null,
"viewer_knows_subject_at_s":n,"question_or_conflict_opened_at_s":n or null,"what_question":"...","payoff_or_answer_shown_at_s":n or null,"about_viewer_you":true/false,"number_of_separate_objects_at_0":n}'''
ml = [m['name'].split('/')[-1] for m in json.load(urllib.request.urlopen(urllib.request.Request(API + '?pageSize=200', headers=H), timeout=60)).get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
ver = lambda n: float((re.findall(r'gemini-(\d+(?:\.\d+)?)', n) or [0])[0])
ml = sorted([n for n in ml if n.startswith('gemini') and 'flash' in n and not re.search('tts|image|embed|live|audio|exp|omni|nano', n)], key=lambda n: ('lite' not in n, ver(n), 'preview' not in n), reverse=True)[:7]
print('MODELS', ml, flush=True); R = {}; T0 = time.time()
for i in ids:
    if time.time() - T0 > 1500: break
    for m in ml:
        try:
            body = {'contents': [{'parts': [{'file_data': {'file_uri': f'https://www.youtube.com/watch?v={i}'}, 'video_metadata': {'start_offset': '0s', 'end_offset': '5s', 'fps': 10}}, {'text': P}]}], 'generationConfig': {'temperature': .1, 'response_mime_type': 'application/json'}}
            j = json.loads(json.load(urllib.request.urlopen(urllib.request.Request(f'{API}/{m}:generateContent', data=json.dumps(body).encode(), headers=H), timeout=150))['candidates'][0]['content']['parts'][0]['text']); j = j[0] if isinstance(j, list) else j
            j['model'] = m; R[i] = j; print('OK', i, m, json.dumps({k: j.get(k) for k in ('cut_times','first_cut_or_big_change_s','voice_starts_s','first_sentence_ends_s','sound_at_0','hard_sound_hit_s','viewer_knows_subject_at_s','question_or_conflict_opened_at_s','payoff_or_answer_shown_at_s','about_viewer_you','number_of_separate_objects_at_0')}), json.dumps({k: (j.get('t0') or {}).get(k) for k in ('subject','subject_share_of_frame_percent','full_screen_9_16','is')}), flush=True); break
        except Exception as e: print('ERR', i, m, str(e)[:80], (re.findall(r'"quotaId": "([^"]+)"', e.read().decode()) if hasattr(e, 'read') else ''), flush=True); time.sleep(3)
    json.dump(R, open(O + '/open3.json', 'w'), indent=1, ensure_ascii=False); time.sleep(4)
