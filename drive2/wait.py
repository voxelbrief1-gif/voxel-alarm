"""Waits for the user's sign-in code in a private Google Doc on the old Drive, so GitHub's waiting line can't let the code
expire: this job already runs when he signs in. He pastes the code into the Doc, the job swaps it at once for a token, tests
the new Drive, and writes the result into the same Doc. Several accounts one after the other. Never prints a code or address.
Env: WAIT_MIN (default 190). The Doc is made here, named DOC, in the root of the old Drive."""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request
import add, connect, keep
DOC = "NAYA DRIVE CODE"
UP = "https://www.googleapis.com/upload/drive/v3/files"
ASK = "Code is line ke neeche paste karo:\n\n"
CODE = re.compile(r"4(?:/|%2F)0[A-Za-z0-9_\-]{20,}")


def find_code(text, used):
    for m in CODE.findall(text.replace("\u200b", "")):
        c = urllib.parse.unquote(m)
        if c not in used: return c
    return None


def write(tok, fid, text):
    r = urllib.request.Request(f"{UP}/{fid}?uploadType=media", method="PATCH", data=text.encode(),
                               headers={"Authorization": "Bearer " + tok, "Content-Type": "text/plain; charset=utf-8"})
    urllib.request.urlopen(r, timeout=30).read()


def read(tok, fid):
    r = urllib.request.Request(f"{keep.API}/{fid}/export?mimeType=text/plain", headers={"Authorization": "Bearer " + tok})
    return urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "replace")


def the_doc(tok):
    q = f"name='{DOC}' and 'root' in parents and trashed=false and 'me' in owners and mimeType='application/vnd.google-apps.document'"
    fs = keep.call(tok, "GET", keep.API + "?" + urllib.parse.urlencode({"q": q, "fields": "files(id)"}))["files"]
    if len(fs) > 1: sys.exit("VB STOP: more than one code Doc")
    if fs: return fs[0]["id"]
    return keep.call(tok, "POST", keep.API + "?fields=id", {"name": DOC, "mimeType": "application/vnd.google-apps.document"})["id"]


def one(code, tok, keys):
    """-> text for the Doc. SystemExit from connect.stop is caught by the caller."""
    names = [n for n in json.loads(keep.run("rclone", "config", "dump").stdout) if re.fullmatch(r"gd|vbdrive|vb[2-9]drive", n)]
    owners = {n: add.owner(n) for n in names}
    rt, about = connect.exchange(code)
    q = about["storageQuota"]; free = (int(q.get("limit", 15 * 2**30)) - int(q.get("usage", 0))) / 2**30
    n, msg = add.choose(about["user"]["permissionId"], owners)
    if n is None: return "NAHI JUDA: yeh account pehle se use me hai (VoxelBrief ya Playnox). Sign-in link dobara kholo aur doosra account chuno.\n\n" + ASK
    if free < 1: return "NAHI JUDA: is account me jagah nahi hai. Sign-in link dobara kholo aur doosra account chuno.\n\n" + ASK
    keep.put(tok, keys, keep.slot(n), rt)
    conf = os.path.expanduser("~/.config/rclone/rclone.conf"); s = open(conf).read()
    open(conf, "w").write(re.sub(rf"\n\[vb{n}drive\]\n(?:[^\n\[][^\n]*\n)*", "\n", s))
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (["bash", here + "/setup.sh"], ["bash", here + "/selftest.sh", f"vb{n}drive"]):
        r = subprocess.run(c, capture_output=True, text=True); print(re.sub(r"::add-mask::.*", "", r.stdout).strip())
        if r.returncode: print("VB STOP: test failed on", f"vb{n}drive"); return "Sign-in hua, par test nahi chala. Claude dekh raha hai, tumhe kuch nahi karna.\n"
    print(f"VB: CONNECTED vb{n}drive ({msg}), free {free:.2f} GiB")
    return f"JUD GAYA. Naye Drive me {free:.1f} GB khali hai.\n\nEk aur account jodna ho to sign-in link dobara kholo aur naya code yahan paste karo:\n\n"


def space():
    """free space of every Drive -> vb2drive BUILDS/_space/free.txt (numbers only), readable while this job still runs"""
    here = os.path.dirname(os.path.abspath(__file__))
    t = time.strftime("%F %T UTC\n", time.gmtime()) + subprocess.run(["bash", here + "/free.sh"], capture_output=True, text=True).stdout
    open("/tmp/free.txt", "w").write(t)
    subprocess.run(["rclone", "copyto", "/tmp/free.txt", "vb2drive:BUILDS/_space/free.txt", "-q"], capture_output=True)


def main():
    space()
    tok, keys = keep.auth(); fid = the_doc(tok)
    till = time.strftime("%I:%M %p", time.gmtime(time.time() + 60 * int(os.environ.get("WAIT_MIN") or 190) - 600 + 19800)).lstrip("0")
    if not find_code(read(tok, fid), set()): write(tok, fid, f"SIGN-IN KHULA HAI, {till} tak (India time).\n\n" + ASK)      # never wipe a code that is already there
    print("VB: READY, waiting for the code", flush=True)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.Popen(["bash", here + "/pooltest.sh"])      # one real test of pool.sh, result in BUILDS/_space/pool.txt
    end = time.time() + 60 * int(os.environ.get("WAIT_MIN") or 190); used, done, renew, sp = set(), 0, time.time() + 1800, time.time() + 900
    while time.time() < end:
        time.sleep(5)
        if time.time() > sp: space(); sp = time.time() + 900
        try:
            if time.time() > renew: tok, keys = keep.auth(); renew = time.time() + 1800
            code = find_code(read(tok, fid), used)
        except Exception as e: print("VB: read hiccup", type(e).__name__, flush=True); renew = 0; continue
        if not code: continue
        used.add(code); print("::add-mask::" + code, flush=True)
        try: text = one(code, tok, keys); done += text.startswith("JUD")
        except SystemExit as e:
            print("VB: this code did not work", flush=True)
            text = "Code nahi chala, shayad purana ho gaya. Sign-in link dobara kholo aur naya code yahan paste karo:\n\n"
        write(tok, fid, text); sys.stdout.flush()
    keep.call(tok, "DELETE", f"{keep.API}/{fid}")      # only the Doc this job uses
    print("VB: waiting over, accounts connected:", done)


if __name__ == "__main__":
    main()
