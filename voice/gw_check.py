"""Waits for the two-step reads of both shards, checks every take (voice detector + names by sound), packs all to the connector-visible folder.
python gw_check.py job.json out 0    env JOB, OUTROOT"""
import sys, os, json, glob, subprocess, time
J = os.environ["JOB"]; R = os.environ["OUTROOT"] + J + "/"; os.makedirs("t", exist_ok=True); need = 12; t0 = time.time(); last = (0, t0)
while True:
    for k in (0, 1): subprocess.run(["rclone", "copy", R + "reads_%d" % k, "t", "-q"])
    n = len(glob.glob("t/*__*.json")); print("have", n, round(time.time() - t0), flush=True)
    if n != last[0]: last = (n, time.time())
    if n >= need or time.time() - t0 > 4200 or (n >= 4 and len({os.path.basename(q)[4:6] if 0 else os.path.basename(q)[:3] for q in glob.glob('t/*__*.json')}) > 1 and time.time() - last[1] > 420): break
    time.sleep(60)
src = open("voice/px_takes_check.py").read(); a = src.index('for f in sorted(glob.glob("t/'); head, body = src[:a], src[a:]
head = head.replace('R = os.environ["OUTROOT"] + os.environ["JOB"] + "/"; subprocess.run(["rclone", "copy", R + J["src"], "t", "-q"])', 'R = "gdsafe:PX_build/" + os.environ["JOB"] + "/"')
body = body.replace('for f in glob.glob("t/*"): T.add', 'for f in [q for q in glob.glob("t/*") if not q.endswith(".wav")] + glob.glob("t/*.flac"): T.add')
import glob as g
for w in g.glob("t/*.wav"): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, w[:-4] + ".flac"], check=True); os.remove(w)
sys.argv[0] = "voice/px_takes_check.py"; exec(compile((head + body).replace("os.path.abspath(__file__)", "os.path.abspath('voice/x.py')"), "chk", "exec"))
