"""Shared OAuth helper. Reads YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN from env (GitHub secrets only)."""
import os, json, urllib.request, urllib.parse, urllib.error
_tok = None
def token():
    global _tok
    if _tok: return _tok
    g = lambda k: os.environ[k].strip().strip('"').strip("'").strip()
    data = urllib.parse.urlencode({"client_id": g("YT_CLIENT_ID"), "client_secret": g("YT_CLIENT_SECRET"),
        "refresh_token": g("YT_REFRESH_TOKEN"), "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data, timeout=30) as r:
            _tok = json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        try: err = json.loads(e.read()); msg = f"{err.get('error')}: {err.get('error_description','')}"
        except Exception: msg = str(e.code)
        cid = g("YT_CLIENT_ID")
        print(f"VB STOP: token refresh failed ({msg}). client id ends with googleusercontent.com: {cid.endswith('.apps.googleusercontent.com')}, "
              f"refresh token starts with '1//': {g('YT_REFRESH_TOKEN').startswith('1//')}")
        raise SystemExit(1)
    return _tok
def call(url, params=None, method="GET", body=None, headers=None, raw=None):
    if params: url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    h = {"Authorization": "Bearer " + token()}
    if headers: h.update(headers)
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    if body is not None and raw is None: h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            t = r.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {url.split('?')[0]} -> {e.code}: {e.read()[:500].decode(errors='ignore')}")
