# Second free opinion when the Gemini day limit is used up: free vision models on OpenRouter see timed frames + the word-timed transcript (they can't hear). view_judge2.py video.mp4 tx.json out.json [marks wanted]. Log = marks only.
import os,sys,json,re,base64,subprocess,glob,time,urllib.request
K=os.environ['OPENROUTER_API_KEY'].strip(); f,tx,o=sys.argv[1:4]; want=int(sys.argv[4]) if len(sys.argv)>4 else 3
def req(u,b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers={'Authorization':'Bearer '+K,'Content-Type':'application/json'}),timeout=240))
M=[m for m in req('https://openrouter.ai/api/v1/models')['data'] if m['id'].endswith(':free') and 'image' in (m.get('architecture',{}).get('input_modalities') or [])]; ids=[m['id'] for m in M]; print('free vision models',len(ids))
d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout); n=24; subprocess.run(['rm','-rf','jf']); os.makedirs('jf'); T=[d*(i+.02)/n for i in range(n)]
w=360 if d<90 else 480
for g in range(4):   # 4 sheets of 6 frames, time printed on each
    for i in range(6): t=T[g*6+i]; subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf',f"scale={w}:-2,drawtext=text='{t:.1f} s':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black",f'jf/{i}.png'])
    subprocess.run(['ffmpeg','-v','error','-y','-i','jf/%d.png','-vf',f"tile={'6x1' if d<90 else '3x2'}",'-frames:v','1','-q:v','4',f'jf/s{g}.jpg'])
W=json.load(open(tx)); S='';c=-9
for x in W:
    if x[1]-c>4: S+=f'\n[{x[1]:.0f}s] '; c=x[1]
    S+=x[0]+' '
kind='Short (vertical, loops)' if d<90 else 'long YouTube video'
P=f'''You are a US gamer in your 20s who owns a PS5. You judge a finished {kind}, {d:.0f} seconds, from timed frames and its spoken words. It is December 2026; GTA 6 is out since November 2026. Be a harsh, honest viewer: most videos deserve 4-6, only one that would clearly beat what is in the feed gets 8+. You can't hear it, so do not judge the voice.
Spoken words with times:{S}
Return only JSON: {{"hook":n,"clarity":n,"visual_quality":n,"usefulness":n,"ending":n,"overall":n,"what_it_said":"one sentence","confusing":[".."],"looks_wrong":["time, what"],"text_problems":[".."],"top_fixes":["3 changes"]}}'''
C=[{'type':'text','text':P}]+[{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()}} for p in sorted(glob.glob('jf/s*.jpg'))]
R=[]; G=os.environ.get('GROQ_API_KEY','').strip(); OR='https://openrouter.ai/api/v1/chat/completions'; pool=[]
def post(u,k,b): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode(),headers={'Authorization':'Bearer '+k,'Content-Type':'application/json','User-Agent':'python-requests/2.32'}),timeout=240))
if G:
    try: q=json.load(urllib.request.urlopen(urllib.request.Request('https://api.groq.com/openai/v1/models',headers={'Authorization':'Bearer '+G,'User-Agent':'python-requests/2.32'}),timeout=60))['data']; q=[m['id'] for m in q if re.search('llama-4|vision|vl|qwen3.[5-9]|gemma-[34]',m['id'])]; print('groq vision',q); pool+=[('https://api.groq.com/openai/v1/chat/completions',G,m) for m in q]
    except Exception as e: print('groq list',getattr(e,'code',type(e).__name__))
pool+=[(OR,K,m) for m in ids]; done=set()
for r in range(6):
    for u,k,m in pool:
        if len(R)>=want or m in done: continue
        try: t=(post(u,k,{'model':m,'messages':[{'role':'user','content':C}],'temperature':.4,'max_tokens':4000})['choices'][0]['message'].get('content') or ''); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; R.append(j); done.add(m); print(m,{a:x for a,x in j.items() if isinstance(x,(int,float))},flush=True)
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__),flush=True); time.sleep(5)
    if len(R)>=want: break
    time.sleep(45)
json.dump(R,open(o,'w'),indent=1)
