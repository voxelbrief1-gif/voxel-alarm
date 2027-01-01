# Pre-render gate with the project's own Anthropic API credit: renders key stills of a kit on the runner, sends them
# + the gate text (workflow input) to Claude, prints the verdict and the token cost. Public repo: no keys, no video files.
import os, sys, json, base64, subprocess, urllib.request
kit, shots, model = sys.argv[1], sys.argv[2].split(), sys.argv[3]
out = os.path.abspath("gate_stills"); os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, "v3.py", "sheet", out, "432", "768", "10"] + shots, cwd=kit, check=True, stdout=subprocess.DEVNULL)
from PIL import Image, ImageDraw
files = sorted(os.listdir(out), key=lambda n: shots.index(next(s for s in shots if n.startswith(s.split(',')[0] + '_%.2f' % float(s.split(',')[1])))))
ims = [Image.open(os.path.join(out, f)).convert("RGB").resize((216, 384)) for f in files]
board = Image.new("RGB", (216 * len(ims), 404), (15, 15, 15)); d = ImageDraw.Draw(board)
for i, (im, s) in enumerate(zip(ims, shots)): board.paste(im, (216 * i, 20)); d.text((216 * i + 6, 4), "%d) %s %ss" % (i + 1, s.split(',')[0], s.split(',')[1]), fill=(230, 230, 230))
board.save("board.jpg", quality=85)
b64 = base64.b64encode(open("board.jpg", "rb").read()).decode()
text = os.environ["PROMPT"] + "\n\nThe attached strip shows stills of the planned Short in order (label = shot and second). Judge the script AND the look: does it read as a real gaming PC at a desk, does it look real or fake, would a stranger stop scrolling? Keep the answer under 200 words."
body = {"model": model, "max_tokens": 700, "messages": [{"role": "user", "content": [
    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64}}, {"type": "text", "text": text}]}]}
req = urllib.request.Request("https://api.anthropic.com/v1/messages", json.dumps(body).encode(),
    {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"})
r = json.load(urllib.request.urlopen(req, timeout=180))
print("===== anthropic:%s =====" % r.get("model", model)); print("".join(b.get("text", "") for b in r.get("content", [])))
u = r.get("usage", {}); print("USAGE input_tokens=%s output_tokens=%s" % (u.get("input_tokens"), u.get("output_tokens")))
