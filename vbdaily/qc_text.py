#!/usr/bin/env python3
"""Daily runner, QC text check on the FREE router (Dec 22, moved off Claude): every final video's sound is transcribed
with free Groq Whisper and compared with the script. Writes QC_TEXT.txt next to the finals (Drive OUT folder).
  python qc_text.py <kit dir> <deliv dir>
Per video: how much of the script was heard, script lines the voice did not say clearly, numbers/dates heard that the
script does not have. Nothing here stops the set; a router failure writes 'QC TEXT SKIPPED' with the reason."""
import sys, os, json, glob, re, subprocess, difflib
KIT, DV = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
of = os.environ.get('VB_OUT_FOLDER') or 'VB_daily_OUT'; D = os.path.join(DV, 'drive', of)
jf = (glob.glob(KIT + '/work/json/vo_jobs_*.json') + glob.glob(KIT + '/voice/vo_jobs_*.json'))
lines = json.load(open(jf[0]))['lines'] if jf else []
by = {}
for l in lines: by.setdefault(l['od'], []).append(re.sub(r'\|\|.*$|\[[^\]]*\]', ' ', l['text']))
norm = lambda t: re.findall(r"[a-z0-9$.,%']+", t.lower().replace('a.i.', 'ai'))
nums = lambda t: set(re.findall(r'\$?\d[\d,.]*\s*(?:billion|million|k|%)?', t.lower()))
out = ['QC TEXT (free Groq Whisper vs script), runner step, no Claude']
vids = sorted(v for v in glob.glob(D + '/**/*.mp4', recursive=True) if '/x/' not in v)
try:
    import vb_router
    for v in vids:
        a = '/tmp/qc_%d.mp3' % abs(hash(v))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vn', '-ac', '1', '-ar', '16000', '-b:a', '48k', a], check=True)
        tx = vb_router.transcribe(a).get('text', '')
        hw = norm(tx)
        best = max(by, key=lambda od: difflib.SequenceMatcher(None, norm(' '.join(by[od])), hw).ratio()) if by else None
        if not best: out.append('%s: no script found' % os.path.basename(v)); continue
        sw = norm(' '.join(by[best])); r = difflib.SequenceMatcher(None, sw, hw).ratio()
        miss = []
        for i, t in enumerate(by[best]):
            tw = norm(t); m = difflib.SequenceMatcher(None, tw, hw).find_longest_match(0, len(tw), 0, len(hw))
            if tw and m.size / len(tw) < 0.6: miss.append('  line %d not clear: %s' % (i, ' '.join(tw[:8])))
        extra = sorted(nums(tx) - nums(' '.join(by[best])))
        out.append('%s (%s): script heard %.0f%%%s' % (os.path.basename(v), best, r * 100, '' if r > 0.85 else '  <- LISTEN'))
        out += miss[:12]
        if extra: out.append('  numbers heard but not in script: ' + ', '.join(extra[:10]))
except Exception as e:
    out.append('QC TEXT SKIPPED: %s' % str(e)[:200])
if vids or by:
    os.makedirs(D, exist_ok=True); open(D + '/QC_TEXT.txt', 'w').write('\n'.join(out) + '\n')
print(out[-1][:120])
