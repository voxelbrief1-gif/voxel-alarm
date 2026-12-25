# For each video id: channel subs, median and best/worst of its last 50 uploads. Public data, log only.
import os,json,re,urllib.request,urllib.parse,datetime as dt,statistics as st
from concurrent.futures import ThreadPoolExecutor
K=os.environ['YOUTUBE_API_KEY'];IDS=[x.strip() for x in os.environ['IDS'].split(',') if x.strip()]
def api(ep,**p):
    p['key']=K;return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{ep}?'+urllib.parse.urlencode(p),timeout=60))
now=dt.datetime.now(dt.timezone.utc)
def secs(s):
    m=re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',s or '');return sum(int(x or 0)*k for x,k in zip(m.groups(),(86400,3600,60,1)))
def row(v):
    h=(now-dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z','+00:00'))).total_seconds()/86400
    return dict(id=v['id'],v=int(v['statistics'].get('viewCount',0) or 0),d=round(h,1),s=secs(v['contentDetails'].get('duration')),c=v['statistics'].get('commentCount'),t=v['snippet']['title'][:85])
V=[]
for i in range(0,len(IDS),50): V+=api('videos',part='snippet,statistics,contentDetails',id=','.join(IDS[i:i+50]))['items']
ch={}
for v in V: ch.setdefault(v['snippet']['channelId'],[]).append(row(v))
def one(c):
    C=api('channels',part='snippet,statistics',id=c)['items'][0]
    ids=[x['contentDetails']['videoId'] for x in api('playlistItems',part='contentDetails',playlistId='UU'+c[2:],maxResults=50)['items']]
    return C,[row(x) for x in api('videos',part='snippet,statistics,contentDetails',id=','.join(ids))['items']]
with ThreadPoolExecutor(6) as ex:
    for c,(C,R) in zip(ch,ex.map(one,list(ch))):
        f=lambda r:f"   {r['id']} {r['v']:>10,} {r['d']}d {r['s']}s c{r['c']} | {r['t']}"
        old=[r['v'] for r in R if r['d']>2]
        print(f"## {C['snippet']['title']} subs {C['statistics'].get('subscriberCount')} videos {C['statistics'].get('videoCount')} since {C['snippet']['publishedAt'][:10]} | last {len(R)}: median {st.median(old) if old else 0:,.0f}, 100K+ {sum(x>=1e5 for x in old)}, 10K+ {sum(x>=1e4 for x in old)}")
        for r in ch[c]: print(' REF',f(r))
        R.sort(key=lambda r:-r['v'])
        for r in R[:9]: print(f(r))
        print('   ...weakest')
        for r in [r for r in R if r['d']>2][-5:]: print(f(r))
