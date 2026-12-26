"""See switch.sh. Changes: heavy saves -> vbpool:, finals/previews -> vbsafe:, gd:PX_build, gd:PX_clips, gd:<path from a job file> -> gdsafe:,
and px/drive.sh sets these remotes up, so steps that never called drive2/setup.sh have them too."""
import re, subprocess, sys
YT = {"YT_CLIENT_ID": "${{ secrets.YT_CLIENT_ID }}", "YT_CLIENT_SECRET": "${{ secrets.YT_CLIENT_SECRET }}"}
TAIL = """
# drive2: every connected Drive + the joined remotes vbpool, vbsafe, gdsafe (added by drive2/switch.sh)
R="$(cd "$(dirname "$0")/.." && pwd)"; C=~/.config/rclone/rclone.conf
[ -n "${YT_CLIENT_ID:-}" ] && { bash "$R/drive2/setup.sh" || echo "VB: extra Drives not ready"; }
grep -q '^\\[gdsafe\\]' $C || printf '\\n[gdsafe]\\ntype = alias\\nremote = gd:\\n' >> $C
"""


def text(s, f):
    out = []
    for l in s.split("\n"):
        l = re.sub(r"vb3drive:(?=BUILDS/)", "vb2drive:", l) if "drive2/" not in f else l      # from the first version of switch.sh
        if "root-folder-id" not in l: l = re.sub(r"\bgd:(?=PX_(?:build|clips)\b|[\"'{]|\$\{?[A-Za-z])", "gdsafe:", l)
        if f.endswith("vb_3d.yml"):
            l = re.sub(r'rclone copy out "vb2drive:(BUILDS/VB_build[^"]*)" -q', r'bash "$GITHUB_WORKSPACE/drive2/save.sh" out "\1"', l)
            l = re.sub(r"vb2drive:(?=BUILDS/VB_build)", "vbpool:", l)
        if f.endswith("px_cc.yml"): l = l.replace('b="vb2drive:BUILDS/', 'b="vbpool:BUILDS/')
        if "board_*" not in l: l = re.sub(r"vb2drive:(?=BUILDS/PX_\$JOB/out)", "vbpool:", l)
        out.append(re.sub(r"vb2drive:(?=BUILDS\b)", "vbsafe:", l))
    return "\n".join(out)


def env(s):
    """YT_CLIENT_ID/SECRET next to every TOK that has none"""
    m = re.search(r"(?m)^env:.*(?:\n[ \t]+.*)*", s)
    if m and "YT_CLIENT_ID" in m.group(0): return s
    out = []; ls = s.split("\n")
    for i, l in enumerate(ls):
        k = re.search(r"\bTOK:\s*\"?\$\{\{ *secrets\.RCLONE_DRIVE_TOKEN", l)
        if k and "YT_CLIENT_ID" not in l:
            if re.search(r"\{\s*[A-Z_a-z\"]*.*TOK:", l) and "}" in l and l.strip()[:3] != "TOK":
                l = l[:k.start()] + "".join(f'{a}: "{b}", ' for a, b in YT.items()) + l[k.start():]
            elif not any("YT_CLIENT_ID" in x for x in ls[max(0, i - 8):i + 9]):
                out += [" " * (len(l) - len(l.lstrip())) + f'{a}: "{b}"' for a, b in YT.items()]
        out.append(l)
    return "\n".join(out)


def main():
    fs = subprocess.run(["git", "ls-files", ".github/workflows", "px", "voice", "vs", "vb3d"], capture_output=True, text=True).stdout.split()
    done = []
    for f in fs:
        if not re.search(r"\.(yml|yaml|sh|py)$", f): continue
        s = open(f, encoding="utf-8").read(); wf = f.startswith(".github/")
        if wf and "px/drive.sh" not in s: continue
        if f == "px/drive.sh": n = s if "drive2/switch.sh" in s else s.rstrip("\n") + "\n" + TAIL.lstrip("\n")
        else: n = text(s, f); n = env(n) if wf else n
        if n != s: open(f, "w", encoding="utf-8").write(n); done.append(f)
    if not any(f == "px/drive.sh" for f in fs): sys.exit("STOP: this branch has no px/drive.sh, ask the Drive thread")
    print(f"switched, {len(done)} files:", " ".join(done))


if __name__ == "__main__":
    main()
