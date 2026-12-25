"""Shares ONLY the BUILDS folder of vb2drive with the owner of the old Drive (the user's own second account) as viewer.
The address is read live from the old Drive, never written or printed. No link sharing, no notification mail."""
import json, subprocess, sys, urllib.error, urllib.parse, urllib.request
API = "https://www.googleapis.com/drive/v3"


def run(*a): return subprocess.run(a, capture_output=True, text=True)


def tok(names):
    n = next((x for x in json.loads(run("rclone", "config", "dump").stdout) if x in names), None)
    if not n or run("rclone", "lsf", f"{n}:", "--max-depth", "1").returncode: sys.exit("VB STOP: a Drive remote is not readable")
    return json.loads(json.loads(run("rclone", "config", "dump").stdout)[n]["token"])["access_token"]


def call(t, method, path, body=None, **q):
    r = urllib.request.Request(f"{API}/{path}?{urllib.parse.urlencode(q)}", method=method,
                               data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": "Bearer " + t, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=30) as f: return json.load(f)
    except urllib.error.HTTPError as e:
        why = json.loads(e.read() or b"{}").get("error", {}).get("errors", [{}])[0].get("reason", "")
        sys.exit(f"VB STOP: Google refused {method} ({e.code} {why})")   # reason only, the full text can hold an address


def verdict(perms, mail):
    """True only for: the owner + one viewer who is `mail`, nothing else."""
    others = [p for p in perms if p.get("role") != "owner"]
    return (len(perms) == 2 and len(others) == 1 and others[0].get("type") == "user" and others[0].get("role") == "reader"
            and others[0].get("emailAddress", "").lower() == mail.lower())


def main():
    old, new = tok(("gd", "vbdrive")), tok(("vb2drive",))
    mail = call(old, "GET", "about", fields="user(emailAddress)")["user"]["emailAddress"]
    q = "name='BUILDS' and 'root' in parents and trashed=false and mimeType='application/vnd.google-apps.folder'"
    fs = call(new, "GET", "files", q=q, fields="files(id)")["files"]
    if not fs:
        fs = [call(new, "POST", "files", {"name": "BUILDS", "mimeType": "application/vnd.google-apps.folder"}, fields="id")]
        print("VB: BUILDS folder made")
    if len(fs) != 1: sys.exit(f"VB STOP: {len(fs)} BUILDS folders, nothing shared")
    fid = fs[0]["id"]
    get = lambda: call(new, "GET", f"files/{fid}/permissions", fields="permissions(type,role,emailAddress)")["permissions"]
    if not verdict(get(), mail):
        if len(get()) != 1: sys.exit("VB STOP: BUILDS already has other sharing, nothing changed")
        call(new, "POST", f"files/{fid}/permissions", {"type": "user", "role": "reader", "emailAddress": mail},
             sendNotificationEmail="false", fields="id")
    p = get()
    print("VB: BUILDS access now:", sorted(f"{x['type']}/{x['role']}" for x in p))
    if not verdict(p, mail): sys.exit("VB STOP: access is not as expected")
    seen = call(old, "GET", f"files/{fid}", fields="name,capabilities(canEdit)")
    print("VB: old Drive account can open", seen["name"], "| can edit:", seen["capabilities"]["canEdit"])


if __name__ == "__main__":
    main()
