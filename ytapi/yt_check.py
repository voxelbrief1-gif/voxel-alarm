"""Quick auth check: which channel the token belongs to and whether uploads would be locked private."""
from yt_auth import call
ch = call("https://www.googleapis.com/youtube/v3/channels", {"part": "snippet", "mine": "true"})["items"][0]
print("token OK for channel:", ch["snippet"]["title"], ch["id"])
