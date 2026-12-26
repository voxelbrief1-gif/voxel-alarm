"""Read-only size report of both Drives. Names go only into the report file on vb2drive BUILDS/_space, never into the log."""
import collections, json, subprocess
def run(*a): return subprocess.run(a, capture_output=True, text=True).stdout
G = 2**30
out = []
for r in ("vb2drive", "gd"):
    a = json.loads(run("rclone", "about", r + ":", "--json") or "{}")
    line = r + " " + " ".join(f"{k}={a[k] / G:.2f}GiB" for k in ("total", "used", "free", "trashed", "other") if k in a)
    out.append(line); print("VB:", line)
d = [f for f in json.loads(run("rclone", "lsjson", "vb2drive:", "-R", "--files-only", "--fast-list") or "[]")]
tot = sum(f["Size"] for f in d); print("VB: files", len(d), "total %.2f GiB" % (tot / G)); out.append(f"files {len(d)} total {tot / G:.2f} GiB")
for depth in (1, 2, 3, 4):
    g = collections.defaultdict(lambda: [0, 0, "", "9"])
    for f in d:
        p = f["Path"].split("/")
        if len(p) <= depth: continue
        k = "/".join(p[:depth]); x = g[k]; x[0] += f["Size"]; x[1] += 1; x[2] = max(x[2], f["ModTime"][:16]); x[3] = min(x[3], f["ModTime"][:16])
    out.append(f"--- depth {depth}: MB files first last path")
    for k, (b, n, l, s) in sorted(g.items(), key=lambda x: -x[1][0])[:45]:
        if b > 15e6 or depth < 3: out.append(f"{b / 1e6:7.0f} {n:5d} {s} {l} {k}")
out.append("--- files in *FINAL* and biggest others")
for f in sorted((f for f in d if "FINAL" in f["Path"] and f["Size"] > 5e6), key=lambda f: f["Path"]): out.append(f"{f['Size'] / 1e6:7.0f} {f['ModTime'][:16]} {f['Path']}")
for f in sorted((f for f in d if "FINAL" not in f["Path"]), key=lambda f: -f["Size"])[:15]: out.append(f"{f['Size'] / 1e6:7.0f} {f['ModTime'][:16]} {f['Path']}")
open("/tmp/sizes_report.txt", "w").write("\n".join(out) + "\n")
print("VB: report", subprocess.run(["rclone", "copyto", "/tmp/sizes_report.txt", "vb2drive:BUILDS/_space/report.txt", "-q"]).returncode)
