import base64,json,os,re,sys,time,urllib.request,urllib.parse
from vb_router import ask_all
B='https://getvoxelbrief.com/'; PG=['','guides/ps5-no-signal/','guides/ps5-saves/','guides/which-ps5/','blog/clean-ps5-dust-vacuum/']
def get(u,d=None,t=180): return urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(d).encode() if d else None,headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'}),timeout=t).read().decode('utf8','replace')
for s in('mobile','desktop'):
    for p in PG[:2]:
        try:
            r=json.loads(get('https://www.googleapis.com/pagespeedonline/v5/runPagespeed?'+urllib.parse.urlencode([('url',B+p),('strategy',s)]+[('category',c) for c in('performance','accessibility','best-practices','seo')])))['lighthouseResult']
            print('SPEED',s,p or 'home',{k:round(v['score']*100) for k,v in r['categories'].items()},r['audits']['largest-contentful-paint'].get('displayValue'),[k for k,a in r['audits'].items() if a.get('score') is not None and a['score']<.5][:14],flush=True)
        except Exception as x: print('SPEED',s,p or 'home','no answer',str(x)[:90],flush=True)
T=''
for p in PG:
    h=get(B+p); h=re.sub(r'(?s)<(script|style|svg).*?</\1>','',h); T+=f'\n=== {B+p}\n'+re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' | ',h)).replace('| |','|')[:4200]
Q='''You review a new website for a small creator channel. It fixes console problems (PS5, PS4, Xbox) with 3D films. Viewers are mostly from the US, on phones, arriving from YouTube Shorts, Instagram and Google. It went live today.
Goals, in this order: a visitor trusts it, a visitor finds the fix fast, it can earn (shop links for cheap parts that fit the problem, Google ads, paid product films for brands).
Hard limits: a team of one person, about zero money, static pages on GitHub Pages, no invented reviews, numbers or tests, nothing said that is not in a checked source, no names or emails collected yet, ads and shop links only after those companies approve. Already planned, do not repeat: privacy page and affiliate disclosure page, Videos page, email list, one new guide per video, PS5 vs Slim vs Pro article, Search Console.
Below is the text of all five pages. Pictures, if you got them: 1 home on a computer, 2 home on a phone, 3 the checker on a phone, 4 its result, 5 a guide on a computer.
Give your FIVE best changes, ranked by effect on trust and earnings. Be concrete to THIS site: name the page and the element, say what exactly to change to (write the words where words matter), why it works, how sure you are 1 to 5. Then: ONE thing that looks unprofessional today, ONE claim or sentence you would not trust, and ONE thing to leave as it is. No marketing words, no general advice.
'''+T
open('q.txt','w').write(Q)
K=os.environ['GEMINI_API_KEY'].strip(); parts=[{'text':Q}]+[{'inline_data':{'mime_type':'image/jpeg','data':base64.b64encode(open(f'site/{i}.jpg','rb').read()).decode()}} for i in range(1,6)]
G='https://generativelanguage.googleapis.com/v1beta/'
try: M=[m['name'] for m in json.loads(get(G+'models?pageSize=200&key='+K))['models'] if 'generateContent' in m.get('supportedGenerationMethods',[]) and 'flash' in m['name'] and not re.search('image|tts|audio|live|embed',m['name'])]
except Exception as x: M=[]; print('models: no answer')
M=sorted(M,reverse=True); print('models',M[:12])
ok=0
for m in M[:10]:
    try:
        d=json.loads(get(G+m+':generateContent?key='+K,{'contents':[{'parts':parts}]})); print('\n##### GEMINI, with pictures',m,'\n',''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']),flush=True); ok=1; break
    except urllib.error.HTTPError as x: print(m,'code',x.code,flush=True)
    except Exception as x: print(m,'failed',type(x).__name__,flush=True)
try: [print('\n#####',a,'\n',b,flush=True) for a,b in ask_all(open('q.txt').read())]
except Exception as x: print('others failed',type(x).__name__,str(x)[:200])
