# Playnox Short builder (runs in GitHub Actions). No script text is printed to the log (public repo).
# usage: build_short.py sheet  WORK   -> clip contact sheet WORK/out/clips_sheet.jpg
#        build_short.py build  WORK   -> voice per line (Chatterbox Turbo + Kokoro-made ref), render, QC files in WORK/out
# WORK holds spec.json and clips/ ; spec.json: {"voice": "am_puck", "lines": [{"text", "clips": [{"f","ss"}], "show", "key"}], render keys...}
import json, os, subprocess, sys, glob, shutil

MODE, WORK = sys.argv[1], os.path.abspath(sys.argv[2])
OUT = os.path.join(WORK, 'out'); os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))


def sh(*a):
    subprocess.run(list(a), check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout.strip())


if MODE == 'frames':  # full-size stills at given times: FRAMES="clipname:t,clipname:t" or "t,t" (first clip)
    clips = sorted(glob.glob(os.path.join(WORK, 'clips', '*.mp4')))
    for item in os.environ.get('FRAMES', '').split(','):
        item = item.strip()
        if not item:
            continue
        name, t = (item.split(':') if ':' in item else (os.path.basename(clips[0])[:-4], item))
        c = os.path.join(WORK, 'clips', name + '.mp4')
        sh('ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', c, '-frames:v', '1', '-vf', 'scale=1280:-2', '-q:v', '3',
           os.path.join(OUT, f'frame_{name}_{float(t):06.1f}.jpg'))
    print('FRAMES OK')
    sys.exit(0)

if MODE == 'sheet':
    clips = sorted(glob.glob(os.path.join(WORK, 'clips', '*.mp4')))
    rows = []
    for c in clips:
        d = dur(c); name = os.path.basename(c)[:-4]
        tiles = []
        for i in range(4):
            t = d * (i + 0.5) / 4; f = os.path.join(OUT, f'tile_{name}_{i}.jpg')
            sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', c, '-frames:v', '1', '-vf',
               f"scale=480:-2,drawtext=text='{name} {t:.1f}s':x=8:y=8:fontsize=26:fontcolor=yellow:box=1:boxcolor=black", f)
            tiles.append(f)
        row = os.path.join(OUT, f'tile_{name}_row.jpg')
        sh('ffmpeg', '-v', 'error', '-y', *sum([['-i', t] for t in tiles], []), '-filter_complex', 'hstack=4', row)
        rows.append(row)
    if len(rows) > 1:
        sh('ffmpeg', '-v', 'error', '-y', *sum([['-i', r] for r in rows], []), '-filter_complex', f'vstack={len(rows)}',
           '-q:v', '4', os.path.join(OUT, 'clips_sheet.jpg'))
    else:
        shutil.copy(rows[0], os.path.join(OUT, 'clips_sheet.jpg'))
    step = float(os.environ.get('SHEET_STEP', '0') or 0)
    if step > 0:  # dense per-clip sheets, one tile every `step` seconds, 6 per row
        for c in clips:
            d = dur(c); name = os.path.basename(c)[:-4]
            n = int(d / step)
            for k in range(n):
                t = k * step + 0.1
                sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', c, '-frames:v', '1', '-vf',
                   f"scale=320:-2,drawtext=text='{name} {t:.1f}s':x=4:y=4:fontsize=20:fontcolor=yellow:box=1:boxcolor=black",
                   os.path.join(OUT, f'tile_d_{k:03d}.jpg'))
            sh('ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'tile_d_%03d.jpg'), '-vf', f'tile=6x{(n + 5) // 6}',
               '-frames:v', '1', '-q:v', '4', os.path.join(OUT, f'dense_{name}.jpg'))
            for f in glob.glob(os.path.join(OUT, 'tile_d_*.jpg')):
                os.remove(f)
    for f in glob.glob(os.path.join(OUT, 'tile_*.jpg')):
        os.remove(f)
    print('SHEET OK', len(clips), 'clips')
    sys.exit(0)

# ---------------- build ----------------
import torch, torchaudio, re
from huggingface_hub import snapshot_download
from chatterbox.tts_turbo import ChatterboxTurboTTS

spec = json.load(open(os.path.join(WORK, 'spec.json')))
# Dec 24 voice roster: voice/roster.json picks the day's voice ("auto", or the old Kokoro 'am_puck' unless keep_voice);
# a roster voice = human-sounding made-up reference in voice/refs/<name>.wav on Chatterbox's emotion model (ex/cfg per line).
_RD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voice')
try: _ROS = json.load(open(os.path.join(_RD, 'roster.json')))
except Exception: _ROS = {}
voice = spec.get('voice', 'auto')
if (voice in ('auto', 'am_puck') and not spec.get('keep_voice')) and _ROS.get('playnox_today'): voice = _ROS['playnox_today']
ORPH = voice.startswith('orpheus_')   # Orpheus 3B built-in made-up voice (leo/dan/zac), no reference needed
lib = os.path.join(_RD, 'refs', voice + '.wav')
ref = lib if os.path.exists(lib) else os.path.join(WORK, f'ref_{voice}.wav')
if not ORPH and not os.path.exists(ref):
    import numpy as np, soundfile as sf
    from kokoro import KPipeline
    TXT = ("You know what's crazy? Most people never even notice this. I spent hours testing it, and honestly, "
           "the result surprised me. So here's the thing: it works every single time, and it takes ten seconds.")
    a = np.concatenate([au for _, _, au in KPipeline(lang_code='a')(TXT, voice=voice, speed=1.0)])
    sf.write(ref, a, 24000)
EXPR = (not ORPH) and spec.get('engine', 'expr' if os.path.exists(lib) else 'turbo') == 'expr'
print('VOICE', voice, '| engine', 'orpheus' if ORPH else 'chatterbox-expressive' if EXPR else 'chatterbox-turbo', flush=True)
open(os.path.join(OUT, 'voice_used.txt'), 'w').write(voice + ('|orpheus' if ORPH else '|expr' if EXPR else '|turbo') + '\n')
if ORPH:
    sys.path.insert(0, _RD); import orpheus_lines as _OL, soundfile as _sf
    m = _OL.Orph(voice.split('_', 1)[1]); m.sr = 24000
elif EXPR:
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_local(snapshot_download('ResembleAI/chatterbox', token=False), device='cpu')
else:
    m = ChatterboxTurboTTS.from_local(snapshot_download('ResembleAI/chatterbox-turbo', token=False), device='cpu')
GAP = spec.get('gap', 0.12)
parts, t, lines_out = [], 0.0, []
for i, ln in enumerate(spec['lines']):
    torch.manual_seed(spec.get('seed', 1234) + i)
    _t = ln['say'] if 'say' in ln else ln['text']
    if ORPH:   # best of up to 3 takes by whisper word match
        sc, a, heard = _OL.best_take(m, _t, seeds=(spec.get('seed', 1234) + i, 23 + i, 37 + i))
        if a is None: raise RuntimeError('orpheus failed on line %d' % i)
        print('  orpheus words=%.2f' % sc, flush=True); w = torch.from_numpy(a).unsqueeze(0)
    elif EXPR:   # emotion per line: ex (0.25 calm .. 0.9 shock/laugh) + cfg (lower = faster, more dramatic); [tags] are Turbo-only
        _t = ' '.join(re.sub(r'\[[^\]]*\]', ' ', _t).split())
        w = m.generate(_t, audio_prompt_path=ref, exaggeration=float(ln.get('ex', spec.get('ex', 0.6))),
                       cfg_weight=float(ln.get('cfg', spec.get('cfg', 0.4))), temperature=spec.get('temperature', 0.8))
    else:
        w = m.generate(_t, audio_prompt_path=ref, norm_loudness=False, temperature=spec.get('temperature', 0.8))
    p = os.path.join(OUT, f'vo_{i:02d}.wav'); torchaudio.save(p, w.cpu(), m.sr)
    # trim leading/trailing silence so lines butt up tightly (Shorts pace)
    q = os.path.join(OUT, f'vo_{i:02d}_t.wav')
    sh('ffmpeg', '-v', 'error', '-y', '-i', p, '-af',
       'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', q)
    tp = float(ln.get('tempo', spec.get('tempo', 1.0)))
    if abs(tp - 1.0) > 0.005:  # slow/speed the line without pitch change
        q2 = os.path.join(OUT, f'vo_{i:02d}_s.wav')
        sh('ffmpeg', '-v', 'error', '-y', '-i', q, '-af', f'atempo={tp}', q2); q = q2
    d = dur(q)
    lines_out.append(dict(ln, t0=round(t, 3), t1=round(t + d, 3)))
    parts.append(q); t += d + GAP
    print(f'VO line {i}: {d:.2f}s', flush=True)

# join with gaps, one loudnorm on the joined VO
lst = os.path.join(OUT, 'vo.txt'); sil = os.path.join(OUT, 'gap.wav')
sh('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r={m.sr}:cl=mono', '-t', str(GAP), sil)
with open(lst, 'w') as fh:
    for q in parts:
        fh.write(f"file '{q}'\nfile '{sil}'\n")
vo = os.path.join(OUT, 'vo_joined.wav')
sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', vo)

# background: each line's time split across its clips
bg = []
for ln in lines_out:
    span = (ln['t1'] - ln['t0']) + GAP
    cl = ln.get('clips') or []
    # a clip may fix its own 'dur'; clips without one share what is left (at least 0.3 s each)
    fixed = sum(c['dur'] for c in cl if 'dur' in c)
    free = [c for c in cl if 'dur' not in c]
    each = max(0.3, (span - fixed) / len(free)) if free else 0
    for c in cl:
        bg.append({'src': os.path.join(WORK, 'clips', c['f'] + '.mp4'), 'ss': c.get('ss', 0), 'dur': round(c.get('dur', each), 3)})
rspec = {k: v for k, v in spec.items() if k not in ('lines',)}
rspec.update(lines=lines_out, bg=bg, audio=vo)
if 'payoff' in rspec and rspec['payoff'].get('t1') == 'line1':
    rspec['payoff']['t1'] = lines_out[0]['t1']
json.dump(rspec, open(os.path.join(OUT, 'render.json'), 'w'), indent=1)
final = os.path.join(OUT, spec.get('name', 'short') + '.mp4')
sh(sys.executable, os.path.join(HERE, 'px_render.py'), os.path.join(OUT, 'render.json'), final)

# QC helpers: frame per line + Whisper transcript (saved to Drive, not printed)
qc = os.path.join(OUT, 'qc'); os.makedirs(qc, exist_ok=True)
for i, ln in enumerate(lines_out):
    tm = (ln['t0'] + ln['t1']) / 2
    sh('ffmpeg', '-v', 'error', '-y', '-ss', f'{tm:.2f}', '-i', final, '-frames:v', '1', '-vf', 'scale=360:-2', os.path.join(qc, f'f{i:02d}.jpg'))
fr = sorted(glob.glob(os.path.join(qc, 'f*.jpg')))
sh('ffmpeg', '-v', 'error', '-y', *sum([['-i', f] for f in fr], []), '-filter_complex', f'hstack={len(fr)}', '-q:v', '4',
   os.path.join(OUT, 'qc_frames.jpg'))
sh('ffmpeg', '-v', 'error', '-y', *sum([['-ss', '0.1', '-i', final], ['-ss', '1.0', '-i', final], ['-ss', '2.0', '-i', final]], []),
   '-filter_complex', '[0:v]scale=360:-2[a];[1:v]scale=360:-2[b];[2:v]scale=360:-2[c];[a][b][c]hstack=3', '-frames:v', '1',
   '-q:v', '4', os.path.join(OUT, 'qc_first2s.jpg'))
try:
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(vo, word_timestamps=False)
    segs = list(segs)
    open(os.path.join(OUT, 'qc_transcript.txt'), 'w').write('\n'.join(f'{s.start:.1f}-{s.end:.1f} {s.text.strip()}' for s in segs))
    if spec.get('srt'):  # long videos keep an .srt made from the script lines (exact words) timed by the VO
        def ts(x):
            h, r = divmod(x, 3600); m_, s_ = divmod(r, 60)
            return f'{int(h):02d}:{int(m_):02d}:{int(s_):02d},{int(round((s_ - int(s_)) * 1000)):03d}'
        with open(os.path.join(OUT, spec.get('name', 'video') + '.srt'), 'w') as fh:
            for k, ln in enumerate(lines_out):
                fh.write(f"{k + 1}\n{ts(ln['t0'])} --> {ts(ln['t1'])}\n{ln['text']}\n\n")
except Exception as e:
    print('whisper skipped', type(e).__name__)
if spec.get('thumbs'):
    try:
        subprocess.run([sys.executable, os.path.join(HERE, 'thumbs.py'), WORK], check=True)
    except Exception as e:
        print('thumbs failed', type(e).__name__)
print('BUILD OK', f'{dur(final):.1f}s')
