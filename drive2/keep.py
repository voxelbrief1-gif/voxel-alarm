"""Keeps the VoxelBrief Drive refresh token in the private properties of an empty folder VB_keys/vb_drive_token on the
old Drive. A folder takes no space, so this works while that Drive is full. appProperties are visible only to our own
Google app. Usage: keep.py put <file> [n] | get [n] | probe. n = 2 (VoxelBrief, default) or 3 to 9 (extra accounts). Needs rclone + old remote. `get` prints the token: pipe it only."""
import json, re, subprocess, sys, urllib.parse, urllib.request
API = "https://www.googleapis.com/drive/v3/files"
NAME = "vb_drive_token"
CHUNK = 90   # Google's limit is 124 bytes for key + value


def run(*a): return subprocess.run(a, capture_output=True, text=True)


def split(s): return {f"p{i // CHUNK}": s[i:i + CHUNK] for i in range(0, len(s), CHUNK)}


def join(p): return "".join(p[k] for k in sorted((k for k in p if re.fullmatch(r"p\d+", k)), key=lambda k: int(k[1:])))


def auth():
    names = [n for n in json.loads(run("rclone", "config", "dump").stdout) if n in ("gd", "vbdrive")]
    if not names: sys.exit("VB STOP: old Drive remote missing")
    n = names[0]
    if run("rclone", "lsf", f"{n}:VB_keys").returncode: sys.exit("VB STOP: old Drive not readable")   # also refreshes the access token
    tok = json.loads(json.loads(run("rclone", "config", "dump").stdout)[n]["token"])["access_token"]
    ks = find(tok, "root", "VB_keys")
    if len(ks) != 1: sys.exit(f"VB STOP: {len(ks)} VB_keys folders found, need exactly 1")
    return tok, ks[0]["id"]


def call(tok, method, url, body=None):
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=30) as f: t = f.read()
    return json.loads(t) if t else {}


def find(tok, parent, name):
    q = f"name='{name}' and '{parent}' in parents and trashed=false and mimeType='application/vnd.google-apps.folder'"
    return call(tok, "GET", API + "?" + urllib.parse.urlencode({"q": q, "fields": "files(id,appProperties)", "orderBy": "createdTime"}))["files"]


def put(tok, parent, name, secret):
    f = call(tok, "POST", API + "?fields=id", {"name": name, "parents": [parent], "mimeType": "application/vnd.google-apps.folder",
                                               "appProperties": split(secret)})
    back = call(tok, "GET", f"{API}/{f['id']}?fields=appProperties").get("appProperties", {})
    if join(back) != secret: sys.exit("VB STOP: stored value does not read back")
    return f["id"]


def slot(n): return NAME if str(n) == "2" else f"{NAME}_{int(n)}"


def main():
    mode = sys.argv[1]; tok, keys = auth()
    n = (sys.argv[3:4] if mode == "put" else sys.argv[2:3]) or ["2"]
    if mode == "probe":
        i = put(tok, keys, "_probe_drive2", "probe-" + "x" * 110); call(tok, "DELETE", f"{API}/{i}")
        print("VB: token can be stored")
    elif mode == "put":
        put(tok, keys, slot(n[0]), json.load(open(sys.argv[2]))["refresh_token"]); print("VB: token stored")
    elif mode == "slots":     # numbers of the extra accounts already connected
        q = f"'{keys}' in parents and trashed=false and name contains '{NAME}_' and mimeType='application/vnd.google-apps.folder'"
        fs = call(tok, "GET", API + "?" + urllib.parse.urlencode({"q": q, "fields": "files(name)", "pageSize": 100}))["files"]
        print(" ".join(sorted({f["name"][len(NAME) + 1:] for f in fs if re.fullmatch(NAME + r"_[3-9]", f["name"])})))
    elif mode == "get":
        fs = find(tok, keys, slot(n[0]))
        if fs: sys.stdout.write(join(fs[-1].get("appProperties", {})))   # newest one


if __name__ == "__main__":
    main()
