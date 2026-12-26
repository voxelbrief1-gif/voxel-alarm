"""One-time: swap the VoxelBrief Drive sign-in code for a refresh token (scope drive.file only).
The code is read from the workflow event file, never from env or the command line. Writes vb_drive_token.json
only if the sign-in is the VoxelBrief account. Prints no secrets and no address (this repo is public)."""
import os, json, sys, urllib.request, urllib.parse, urllib.error
REDIRECT = "https://voxelbrief1-gif.github.io/voxel-alarm/oauth.html"
SCOPE = "https://www.googleapis.com/auth/drive.file"
OUT = "vb_drive_token.json"


def clean_code(raw):
    raw = (raw or "").strip()
    return urllib.parse.unquote(raw.split("code=")[-1].split("&")[0]) if "code=" in raw else raw


def account_ok(about):
    return (about.get("user", {}).get("emailAddress", "").split("@")[0].lower()).startswith("voxelbrief")


def stop(msg):
    print("VB STOP: " + msg); sys.exit(1)


def exchange(code=None):
    """code (given, or from the event file) -> (refresh_token, about)"""
    if code is None:
        ev = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
        code = clean_code((ev.get("inputs") or {}).get("code"))
    if not code: stop("no code given")
    print("::add-mask::" + code)
    g = lambda k: os.environ[k].strip().strip('"').strip("'").strip()
    data = urllib.parse.urlencode({"code": code, "client_id": g("YT_CLIENT_ID"), "client_secret": g("YT_CLIENT_SECRET"),
                                   "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).encode()
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data, timeout=30) as r: t = json.load(r)
    except urllib.error.HTTPError as e:
        try: err = json.loads(e.read()); msg = f"{err.get('error')}: {err.get('error_description', '')}"
        except Exception: msg = str(e.code)
        stop("code exchange failed (" + msg + ")")
    rt, at = t.get("refresh_token", ""), t.get("access_token", "")
    for v in (rt, at):
        if v: print("::add-mask::" + v)
    if not rt: stop("no refresh token (open the sign-in link again)")
    if SCOPE not in t.get("scope", "").split(): stop("Drive permission was not given")
    req = urllib.request.Request("https://www.googleapis.com/drive/v3/about?fields=user(emailAddress,permissionId),storageQuota(limit,usage)",
                                 headers={"Authorization": "Bearer " + at})
    try:
        about = json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e: stop(f"Drive check failed ({e.code})")
    return rt, about


def main():
    rt, about = exchange()
    if not account_ok(about): stop("this sign-in is not the VoxelBrief account, token NOT saved")
    q = about.get("storageQuota", {})
    if q.get("limit"): print("VB: account OK, free %.2f GiB" % ((int(q["limit"]) - int(q.get("usage", 0))) / 2**30))
    fd = os.open(OUT, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f: json.dump({"refresh_token": rt, "scope": SCOPE}, f)
    print("VB: token ready to store")


if __name__ == "__main__":
    main()
