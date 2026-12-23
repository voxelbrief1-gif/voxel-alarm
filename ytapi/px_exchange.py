"""One-time: swap the Playnox sign-in code for a refresh token. The code is read from the
workflow event file (never from env or the command line, so it is never printed). Writes
px_token.json only if the token belongs to the Playnox channel. Prints no secrets."""
import os, json, sys, urllib.request, urllib.parse, urllib.error
REDIRECT = "https://voxelbrief1-gif.github.io/voxel-alarm/oauth.html"
WANT = os.environ.get("PX_CHANNEL_ID", "UCavG0YJXc25KSWhZY2IG7vw")
ev = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
code = ((ev.get("inputs") or {}).get("code") or "").strip()
code = urllib.parse.unquote(code.split("code=")[-1].split("&")[0]) if "code=" in code else code
if not code: print("VB STOP: no code given"); sys.exit(1)
print("::add-mask::" + code)
g = lambda k: os.environ[k].strip().strip('"').strip("'").strip()
print("VB: client id is the Web client:", g("YT_CLIENT_ID").startswith("904728672789-09ia0k8n"))
data = urllib.parse.urlencode({"code": code, "client_id": g("YT_CLIENT_ID"), "client_secret": g("YT_CLIENT_SECRET"),
    "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).encode()
try:
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data, timeout=30) as r: t = json.load(r)
except urllib.error.HTTPError as e:
    try: err = json.loads(e.read()); msg = f"{err.get('error')}: {err.get('error_description','')}"
    except Exception: msg = str(e.code)
    print("VB STOP: code exchange failed (" + msg + ")"); sys.exit(1)
rt, at = t.get("refresh_token", ""), t.get("access_token", "")
for v in (rt, at):
    if v: print("::add-mask::" + v)
print("VB: got refresh token:", bool(rt), "| scopes:", t.get("scope", "").replace("https://www.googleapis.com/auth/", ""))
if not rt: print("VB STOP: no refresh token (sign in again with the link, it forces consent)"); sys.exit(1)
req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", headers={"Authorization": "Bearer " + at})
items = json.load(urllib.request.urlopen(req, timeout=30)).get("items", [])
chs = [(c["id"], c["snippet"]["title"]) for c in items]
print("VB: token channel:", chs)
if not any(c[0] == WANT for c in chs): print("VB STOP: this sign-in is not the Playnox channel, token NOT saved"); sys.exit(1)
fd = os.open("px_token.json", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as f: json.dump({"refresh_token": rt, "channel_id": WANT, "scope": t.get("scope", "")}, f)
print("VB: Playnox token ready to store")
