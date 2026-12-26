"""packs the full reads of takes.tar as small tars the Drive connector can open.  env JOB"""
import os, subprocess as sp, glob
P = "gdsafe:PX_build/" + os.environ["JOB"] + "/takes_ok/"; sp.run(["rclone", "copyto", P + "takes.tar", "t.tar", "-q"], check=True); os.makedirs("x", exist_ok=True); sp.run(["tar", "xf", "t.tar", "-C", "x"], check=True)
A = [p for p in glob.glob("x/**/*", recursive=True) if os.path.isfile(p)]; [print(os.path.getsize(p), p) for p in A]
for v in ("boulder", "omaha"):
    os.makedirs("o/" + v, exist_ok=True)
    for p in A:
        b = os.path.basename(p)
        if v in b and "ref_" not in b:
            if b.endswith((".flac", ".wav")): sp.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-sample_fmt", "s16", "-compression_level", "12", f"o/{v}/" + b.rsplit(".", 1)[0] + ".flac"], check=True)
            else: sp.run(["cp", p, f"o/{v}/"])
    sp.run(["tar", "cf", f"{v}.tar", "-C", "o", v], check=True); print(v, os.path.getsize(v + ".tar")); sp.run(["rclone", "copyto", v + ".tar", P + v + ".tar", "-q"], check=True)
