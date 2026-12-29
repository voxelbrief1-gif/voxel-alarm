# Runs on a private Kaggle GPU: open models that hear voice + music together answer yes/no questions about short windows; score = probability of "yes" (0-1).
# Models: OpenMOSS MOSS-Audio (Apache-2.0, code in moss_src, read before use), Qwen2.5-Omni-7B (Apache-2.0). Input: *.opus + job.json {"models":[..],"win":8,"hop":4,"describe":true}
import os, sys, glob, json, shutil, subprocess, time, traceback
src = os.path.dirname((glob.glob('/kaggle/input/**/job.json', recursive=True) or ['./job.json'])[0]); O = '/kaggle/working'; J = json.load(open(src + '/job.json')); T0 = time.time()
subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'transformers==4.57.1', 'accelerate', 'einops', 'tiktoken'], check=False)
os.makedirs('/tmp/m', exist_ok=True); tars = glob.glob('/kaggle/input/**/moss_src.tar', recursive=True)
if tars and os.path.isfile(tars[0]): subprocess.run(['tar', 'xf', tars[0], '-C', '/tmp/m'])
ms = [f for f in glob.glob('/tmp/m/**/modeling_moss_audio.py', recursive=True) + glob.glob('/kaggle/input/**/modeling_moss_audio.py', recursive=True)]  # Kaggle may unpack the tar into a folder of its own
shutil.copytree(os.path.dirname(ms[0]), '/tmp/m/src', dirs_exist_ok=True); sys.path.insert(0, '/tmp/m')
import numpy as np, torch
SR = 16000; say = lambda *a: print('[%4d]' % (time.time() - T0), *a, flush=True); say(torch.__version__, torch.cuda.device_count(), [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())])
rd = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').copy()
C = {os.path.basename(f).rsplit('.', 1)[0]: rd(f) for f in sorted(glob.glob(src + '/**/*.opus', recursive=True) + glob.glob('/kaggle/input/**/*.opus', recursive=True))}
Q = J.get('questions') or {
 'voice_change': "Listen to the man who speaks. Does his voice suddenly change inside this clip, so that one part sounds clearly higher, lower, or like another person than the rest? Answer only yes or no.",
 'music_over': "Is the background music or another sound so loud that it disturbs the spoken words? Answer only yes or no.",
 'hole': "Is there an unnatural pause where the speaker stops in the middle of a sentence for too long? Answer only yes or no.",
 'quiet': "Does one part of the speech suddenly become much quieter than the rest? Answer only yes or no.",
 'robot': "Does the speaking voice sound like a computer-generated voice instead of a real person? Answer only yes or no.",
 'fit': "Does the background music fit the mood of what the speaker says? Answer only yes or no.",
 'pleasant': "Would a normal viewer find this sound mix pleasant and easy to follow? Answer only yes or no."}
D = "You are a sound editor. Listen to this short video's sound: a narrator, soft music and sound effects. Name only faults a normal viewer would notice, each with its second: voice suddenly higher, lower or like another person; music too loud over the words; odd pause; a line too quiet; unclear words. If there are none, say NONE. Then one line: how does the narrator sound and does the music fit."
def yesno(tok):
    f = lambda ws: sorted({i for w in ws for i in [tok.encode(w, add_special_tokens=False)[0]]}); return f(['Yes', 'yes', ' Yes', ' yes']), f(['No', 'no', ' No', ' no'])
class Moss:
    def __init__(s, name):
        from src.modeling_moss_audio import MossAudioModel; from src.processing_moss_audio import MossAudioProcessor
        s.m = MossAudioModel.from_pretrained(name, dtype=torch.float16, device_map='auto' if '8B' in name else 'cuda:0').eval(); s.p = MossAudioProcessor.from_pretrained(name, enable_time_marker=True); s.tok = s.p.tokenizer
    def inp(s, x, q):
        i = s.p(text=q, audios=[x], return_tensors='pt').to('cuda:0'); i['audio_data'] = i['audio_data'].to(torch.float16); i['audio_input_mask'] = i['input_ids'] == s.p.audio_token_id; return i
class Omni:
    def __init__(s, name):
        from transformers import Qwen2_5OmniThinkerForConditionalGeneration as M, Qwen2_5OmniProcessor as P
        s.m = M.from_pretrained(name, dtype=torch.float16, device_map='auto').eval(); s.p = P.from_pretrained(name); s.tok = s.p.tokenizer
    def inp(s, x, q):
        t = s.p.apply_chat_template([{'role': 'system', 'content': [{'type': 'text', 'text': 'You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech.'}]}, {'role': 'user', 'content': [{'type': 'audio', 'audio': 'x'}, {'type': 'text', 'text': q}]}], add_generation_prompt=True, tokenize=False)
        i = s.p(text=t, audio=[x], sampling_rate=SR, return_tensors='pt', padding=True).to('cuda:0'); return {k: (v.to(torch.float16) if v.is_floating_point() else v) for k, v in i.items()}
R = {}
for name in J['models']:
    try:
        A = (Moss if 'MOSS' in name else Omni)(name); Y, N = yesno(A.tok); say('loaded', name); r = R.setdefault(name, {}); n = 0
        for c, x in C.items():
            L = len(x) / SR; w, h = J.get('win', 8), J.get('hop', 4); W = [('all', 0, min(L, 60))] + [(round(t, 1), t, min(L, t + w)) for t in np.arange(0, max(.1, L - w / 2), h)]; r[c] = {'win': {}}
            for tag, a, b in W:
                y = x[int(a * SR):int(b * SR)]; o = {}
                for k, q in Q.items():
                    with torch.no_grad(): g = A.m(**A.inp(y, q)).logits[0, -1].float().cpu()
                    o[k] = round(float(torch.sigmoid(torch.logsumexp(g[Y], 0) - torch.logsumexp(g[N], 0))), 3); n += 1
                r[c]['win'][str(tag)] = o
            if J.get('describe'):
                with torch.no_grad(): i = A.inp(x[:60 * SR], D); g = A.m.generate(**i, max_new_tokens=220, do_sample=False)
                r[c]['says'] = A.tok.decode(g[0, i['input_ids'].shape[1]:], skip_special_tokens=True)
            json.dump(R, open(O + '/ears.json', 'w'), indent=1)
        say(name, 'questions', n)
    except Exception: say(name, 'FAILED', traceback.format_exc()[-1500:]); R.setdefault('_failed', {})[name] = traceback.format_exc()[-1500:]
    A = None; import gc; gc.collect(); torch.cuda.empty_cache()
json.dump(R, open(O + '/ears.json', 'w'), indent=1); say('done')
