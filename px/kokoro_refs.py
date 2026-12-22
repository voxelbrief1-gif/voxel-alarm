# Makes ~15 s reference clips from Kokoro (Apache-2.0) male voices, to clone into Chatterbox Turbo.
import sys, numpy as np, soundfile as sf
from kokoro import KPipeline
out = sys.argv[1]
TXT = ("You know what's crazy? Most people never even notice this. I spent hours testing it, and honestly, "
       "the result surprised me. So here's the thing: it works every single time, and it takes ten seconds.")
p = KPipeline(lang_code='a')
for v in ['am_fenrir', 'am_michael', 'am_puck', 'am_onyx']:
    a = np.concatenate([au for _, _, au in p(TXT, voice=v, speed=1.0)])
    sf.write(f'{out}/ref_{v}.wav', a, 24000); print('REF', v, round(len(a) / 24000, 1), 's')
