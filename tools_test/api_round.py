#!/usr/bin/env python3
"""One build-loop round on the Anthropic API: review a Short script + stills plan.
Prints token use and cost only (public repo)."""
import json, os, sys, urllib.request
M = os.environ.get("MODEL", "claude-sonnet-5-6")
script = open(sys.argv[1]).read()[:12000]
body = {"model": M, "max_tokens": 4000, "messages": [{"role": "user", "content":
  "You are the script doctor for a realistic-3D PS5 fix YouTube Short. Check: hook in first 2 s, one fix only, "
  "each line maps to a visible shot, full sentences at 2.6-2.8 words/s, debate question early + answer near end, "
  "perfect loop (last line runs into first word), no wrong facts. Return JSON {score:0-10, fixes:[...max 8], "
  "rewritten_hook:str}.\n\nSCRIPT:\n" + script}]}
req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
  headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"})
r = json.loads(urllib.request.urlopen(req, timeout=300).read())
u = r.get("usage", {})
txt = "".join(c.get("text", "") for c in r.get("content", []))
try:
    j = json.loads(txt[txt.find("{"):txt.rfind("}")+1]); score = j.get("score"); nfix = len(j.get("fixes", []))
except Exception:
    score, nfix = None, None
print(json.dumps({"model": r.get("model"), "in": u.get("input_tokens"), "out": u.get("output_tokens"), "score": score, "fixes": nfix, "stop": r.get("stop_reason")}))
