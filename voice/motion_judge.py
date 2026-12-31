# A.I. viewer for body movement and look: old and new cut of the same shots, blind order. Log = marks only; the full text goes to the private Drive.
import os,sys,json,base64,re,time,urllib.request
KEY=os.environ['GEMINI_API_KEY']; H={'x-goog-api-key':KEY,'Content-Type':'application/json'}; B='https://generativelanguage.googleapis.com/v1beta/'
def req(u,b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers=H),timeout=500))
names=[m['name'] for m in req(B+'models?pageSize=200')['models'] if 'generateContent' in m.get('supportedGenerationMethods',[])]
bad=('omni','image','tts','live','audio','robot','embed','lite','banana','lyria'); pool=sorted([n for n in names if 'pro' in n and not any(b in n for b in bad)],reverse=True)[:2]+sorted([n for n in names if 'flash' in n and not any(b in n for b in bad)],reverse=True)[:5]
P='''You are a senior animation director. The video is a small, rough moving draft (low picture quality and grain are fine, ignore them) of shots from a 3D story film about a man named Mike. A small number at the top left names each shot. Watch and LISTEN. Judge only MOVEMENT and BODY: does he move like a living person, or stiff like a doll, or twitchy, floating, robotic; do head, chest, shoulders and hands belong together; does the body fit the voice and mood; do hands or arms go through objects; do lips fit the voice; is the hair on the back and sides of his head full and natural.
Return only JSON: {"overall_movement":n,"alive":n,"hair":n,"shots":[{"shot":"number on screen","mark":n,"stiff_or_jerky":"what and at which second of the video, or none","wrong":"object, hand or hair fault, or none"}],"worst_three":["shot: the concrete change"],"best":"shot and why"} n = 0-10, harsh and honest.'''
PS='''You are a senior animation director. Each numbered shot of a 3D film is shown twice at the same moment: LEFT and RIGHT are two versions of the acting (small rough picture; ignore sharpness, grain, light and colour). The number at the top middle names the shot. For every shot say which version moves more like a living person (breathing, weight, head, chest, shoulders and hands together, gestures that fit the voice) and whether either one is jerky or wrong.
Return only JSON: {"rows":[{"n":"number","more_alive":"LEFT|RIGHT|SAME","left_mark":n,"right_mark":n,"left_fault":"second + fault or none","right_fault":"second + fault or none"}]} marks 0-10.'''   # SIDE
PW='''You are a picky film editor and a US gamer. This is a finished 3D story film (or Short) for YouTube about Mike and his PS5, before upload. Watch and LISTEN to all of it. Report real faults a viewer would notice: a picture that freezes, jumps, flickers or goes black; a cut to a wrong picture; a finger, hand or object going through another thing; sound that breaks, clicks, stops, or a voice that is cut off or suddenly another person; lips far away from the voice; text that is cut off, misspelled or hard to read; anything confusing.
Return only JSON: {"overall":n,"story":n,"movement":n,"look":n,"voice":n,"sound":n,"faults":[{"at":"m:ss","what":"..","how_bad":"stops the upload|noticeable|small"}],"best_moment":"..","for_next_episode":["the 5 changes that would make the next episode better, most important first"]} n = 0-10, harsh and honest.'''   # WHOLE
def asktext(f,m0):
    t0=open(f).read()
    for k,m in enumerate(pool[m0:]+pool[:m0]):
        try:
            d=req(B+m+':generateContent',{'contents':[{'parts':[{'text':t0}]}],'generationConfig':{'temperature':.6,'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; return j
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(5)
    for u,k,m in [('https://api.groq.com/openai/v1/chat/completions','GROQ_API_KEY',x) for x in ('openai/gpt-oss-120b','qwen/qwen3-32b','llama-3.3-70b-versatile')][m0:]+[('https://openrouter.ai/api/v1/chat/completions','OPENROUTER_API_KEY',x) for x in ('deepseek/deepseek-chat-v3.1:free','openai/gpt-oss-120b:free')]:
        try:
            q=urllib.request.Request(u,data=json.dumps({'model':m,'messages':[{'role':'user','content':t0}],'temperature':.6}).encode(),headers={'Authorization':'Bearer '+os.environ.get(k,''),'Content-Type':'application/json','User-Agent':'python-requests/2.32'})
            t=json.load(urllib.request.urlopen(q,timeout=200))['choices'][0]['message']['content']; j=json.loads(re.search(r'\{.*\}',t.split('</think>')[-1],re.S).group(0)); j['model']=m; return j
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(5)
    return {}
def ask(f,m0=0):
    if f.endswith('.md'): return asktext(f,m0)
    v=base64.b64encode(open(f,'rb').read()).decode()
    for k,m in enumerate((pool[m0:]+pool[:m0])*4):
        if k and k%len(pool)==0: time.sleep(70)   # the free line is busy: wait, then round again
        try:
            d=req(B+m+':generateContent',{'contents':[{'parts':[{'inline_data':{'mime_type':'video/mp4','data':v},'video_metadata':{'fps':2 if 'film' in f else 6}},{'text':PS if 'side' in f else PW if 'st_small' in f else P}]}],'generationConfig':{'temperature':.4,'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; return j
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(5)
    return {}
out={}
for f in sys.argv[2:]:
    for r in range(int(os.environ.get('ROUNDS','3' if 'side' in sys.argv[-1] or sys.argv[-1].endswith('.md') else '1'))):
        j=ask(f,r); out.setdefault(os.path.basename(f),[]).append(j); print(os.path.basename(f),r,j.get('model'),[(q.get('n'),q.get('more_alive'),q.get('left_mark'),q.get('right_mark')) for q in j.get('rows',[])],{k:x for k,x in j.items() if isinstance(x,(int,float))},flush=True); time.sleep(8)
json.dump(out,open(sys.argv[1],'w'),indent=1)
