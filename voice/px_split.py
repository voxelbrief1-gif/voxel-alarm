"""takes.tar -> three tars (one per take number) under 10 MB for the Drive connector: job {"src","dst"}"""
import sys, json, subprocess, tarfile, re, glob, os
J = json.load(open(sys.argv[1])); subprocess.run(["rclone", "copyto", J["src"], "a.tar", "-q"], check=True); os.makedirs("u", exist_ok=True); tarfile.open("a.tar").extractall("u", filter="data")
for k in "012":
    with tarfile.open(f"takes_{k}.tar", "w") as T:
        for f in sorted(glob.glob("u/*")):
            if re.search(rf"_{k}\.(flac|json)$", f) or (k == "0" and "report" in f): T.add(f, os.path.basename(f))
    subprocess.run(["rclone", "copyto", f"takes_{k}.tar", J["dst"] + f"/takes_{k}.tar", "-q"], check=True); print("SPLIT", k, os.path.getsize(f"takes_{k}.tar"))
