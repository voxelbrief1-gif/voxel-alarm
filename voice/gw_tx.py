"""transcript of the finished mix (music and effects in it) next to the script: prints only what differs.  env JOB"""
import os, subprocess as sp, re, difflib
from faster_whisper import WhisperModel
sp.run(["rclone", "copyto", "gdsafe:PX_build/" + os.environ["JOB"] + "/judge.mp4", "j.mp4", "-q"], check=True)
import numpy as np
A = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", "j.mp4", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
S = "Why is every other studio terrified of making a GTA 6? It's not just the money. Pour it all on the table, and what you've built is an expensive table. Wall one. The strangers on the street. Rockstar made over 600,000 animations, just for them. Watch each one for three seconds, and you're done in three weeks. No sleep. Wall two. The engine. It's Rockstar's own. And the first game it ever ran was ping pong. 20 years ago. Wall three. This one hurts. Open a restaurant. Hire 4,700 people. And serve your next new dish in eight years. Rockstar could wait, because GTA 5 never stopped selling. And terrified? Not my word. A former Rockstar tech boss said it. He says everybody else gave up. My bet? The only studio that can beat GTA 6 is the one that made it. So next time somebody asks you"
n = lambda s: re.sub(r"[^a-z0-9' ]", "", s.lower().replace(" ,", "").replace("-", " ")).split()
for name in ("small.en", "medium.en"):
    m = WhisperModel(name, device="cpu", compute_type="int8"); g, _ = m.transcribe(A, beam_size=5); t = " ".join(q.text for q in g); a, b = n(S), n(t); print(name, "script words", len(a), "heard", len(b))
    for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if o[0] != "equal": print("  DIFF", a[o[1]:o[2]], "->", b[o[3]:o[4]])
