"""Packs the finished line takes of a job into a few .tar files (one download instead of hundreds). pack_reads.py job.json out <shard> ; waits up to 25 min for the last takes."""
import json, os, subprocess, sys, tarfile, time, glob
J = json.load(open(sys.argv[1])); want = J["want"]; R = os.environ.get("OUTROOT", "gdsafe:PX_build/") + os.environ["JOB"] + "/"; os.makedirs("r", exist_ok=True); os.makedirs("pk", exist_ok=True)
for i in range(50):
    subprocess.run(["rclone", "copy", R + J["src"], "r", "-q", "--transfers", "8"]); n = len(glob.glob("r/*.json")); print(i, n, "of", want, flush=True)
    if n >= want: break
    time.sleep(30)
F = sorted(glob.glob("r/*")); k = 0; s = 0; t = tarfile.open("pk/reads_0.tar", "w")
for f in F:
    z = os.path.getsize(f)
    if s + z > 8e6: t.close(); k += 1; s = 0; t = tarfile.open(f"pk/reads_{k}.tar", "w")
    t.add(f, os.path.basename(f)); s += z
t.close(); subprocess.run(["rclone", "copy", "pk", "vb2drive:BUILDS/VB_build/" + os.environ["JOB"] + "/" + J["dest"], "-q"], check=True); print("packs", k + 1)
