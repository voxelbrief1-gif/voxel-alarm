"""Connects one more Google account of the user as the next Drive (vb3drive, vb4drive, ...), scope drive.file only.
The account must be a new one: not the old Drive's and not one already connected (then only its token is renewed).
Prints the slot and the free space, never an address, code or token. Writes GITHUB_OUTPUT slot=<n>."""
import json, os, re, subprocess, sys
import connect, keep


def owner(remote):
    subprocess.run(["rclone", "lsf", remote + ":", "--max-depth", "1"], capture_output=True)
    c = json.loads(keep.run("rclone", "config", "dump").stdout)[remote]
    tok = json.loads(c["token"])["access_token"]
    return keep.call(tok, "GET", "https://www.googleapis.com/drive/v3/about?fields=user(permissionId)")["user"]["permissionId"]


def choose(new_id, owners):
    """owners: {remote: permissionId}. Returns (slot, message) or (None, why)."""
    for r, i in owners.items():
        if i == new_id:
            m = re.fullmatch(r"vb([3-9])drive", r)
            if m: return int(m.group(1)), "this account was connected before, renewed"
            return None, ("this is the VoxelBrief account" if r == "vb2drive" else "this is the Playnox account") + ", pick another one"
    used = {int(m.group(1)) for m in (re.fullmatch(r"vb([3-9])drive", r) for r in owners) if m}
    free = [n for n in range(3, 10) if n not in used]
    return (free[0], "new account") if free else (None, "all places are used")


def main():
    names = [n for n in json.loads(keep.run("rclone", "config", "dump").stdout) if re.fullmatch(r"gd|vbdrive|vb[2-9]drive", n)]
    owners = {n: owner(n) for n in names}
    rt, about = connect.exchange()
    q = about["storageQuota"]; free = (int(q.get("limit", 15 * 2**30)) - int(q.get("usage", 0))) / 2**30
    n, msg = choose(about["user"]["permissionId"], owners)
    if n is None: connect.stop(msg + ". Nothing was saved")
    print(f"VB: {msg}, place vb{n}drive, free {free:.2f} GiB")
    if free < 1: connect.stop("this account has under 1 GiB free, pick another one. Nothing was saved")
    fd = os.open(connect.OUT, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f: json.dump({"refresh_token": rt}, f)
    with open(os.environ["GITHUB_OUTPUT"], "a") as f: f.write(f"slot={n}\n")


if __name__ == "__main__":
    main()
