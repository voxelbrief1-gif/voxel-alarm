"""credits.py ID,ID,.. : channel name, licence of our CC BY sources (official YouTube Data API)"""
import sys, os, json, urllib.request
d = json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id=' + sys.argv[1] + '&key=' + os.environ['YOUTUBE_API_KEY'].strip(), timeout=30))
for v in d['items']: print('CREDIT', v['id'], '|', v['status']['license'], '|', v['snippet']['channelTitle'], '|', v['snippet']['title'][:90])
