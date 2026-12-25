"""Pack chosen takes (wav -> flac + json) into one small file on the private Drive.  python pack.py job.json out 0   job: {"src":"reads3","take":["a1_00",..],"to":"takes_pack.tgz"}"""
import sys, json, os, subprocess
J = json.load(open(sys.argv[1])); D = "gd:PX_build/" + os.environ["JOB"] + "/"; os.makedirs("k", exist_ok=True)
subprocess.run(["rclone", "copy", D + J["src"], "k", "-q"] + sum([["--include", t + ".*"] for t in J["take"]], []), check=True)
for f in [f for f in os.listdir("k") if f.endswith(".wav")]: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "k/" + f, "k/" + f[:-4] + ".flac"], check=True); os.remove("k/" + f)
subprocess.run(["tar", "czf", "p.tgz", "-C", "k", "."], check=True); subprocess.run(["rclone", "copyto", "p.tgz", D + J["to"], "-q"], check=True); print("PACK", len(os.listdir("k")), os.path.getsize("p.tgz"))
