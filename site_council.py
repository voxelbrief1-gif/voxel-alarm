import base64,json,os,re,sys,time,urllib.request,urllib.parse
from vb_router import ask_all
B='https://getvoxelbrief.com/'; PG=['','guides/ps5-no-signal/','guides/ps5-saves/','guides/which-ps5/','blog/clean-ps5-dust-vacuum/']
def get(u,d=None,t=180): return urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(d).encode() if d else None,headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'}),timeout=t).read().decode('utf8','replace')
Q='''You are a senior product designer who reviews pages for PlayStation, Razer and Backbone. Be strict and concrete.
A small channel that fixes console problems with 3D films (PS5, PS4, Xbox; US viewers, mostly on phones, from YouTube Shorts) redesigned its website: dark, colourful, it must look truly professional, next to PlayStation.com. All 3D pictures are its own renders.
Pictures, in this order: 1 top half of the home page on a computer, 2 the next part, 3 the home page on a phone (four pieces side by side, read left to right, top to bottom), 4 a guide on a computer, 5 the one page PDF checklist that can be downloaded. They are drawn by a print tool, so ignore: square dots under the first banner, missing search icon, text sitting a little high in round chips.
Hard limits: team of one, no invented reviews, numbers or tests, static pages.
Answer in this order: (a) mark 1 to 10 for each: first impression, colour, type, spacing, pictures, phone version, trust; and one mark for the whole next to PlayStation.com = 10. (b) The FIVE changes with the biggest effect on a professional look, ranked, each with the exact element and exact value or wording (colour code, size, spacing, what to remove). (c) Anything hard to read: name the element. (d) ONE thing to leave as it is. No praise without a reason, no general advice.
'''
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
if not ok:
  try: [print('\n#####',a,'\n',b,flush=True) for a,b in ask_all(open('q.txt').read())]
  except Exception as x: print('others failed',type(x).__name__,str(x)[:200])
