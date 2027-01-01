# A cold viewer's opinion of a finished Short: Gemini sees only the video (no plan, no script). Log = marks only, full text goes to private Drive.
import os,sys,json,base64,re,time,urllib.request,urllib.error
KEY=os.environ['GEMINI_API_KEY']; H={'x-goog-api-key':KEY,'Content-Type':'application/json'}; B='https://generativelanguage.googleapis.com/v1beta/'
def req(u,b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers=H),timeout=400))
names=[m['name'] for m in req(B+'models?pageSize=200')['models'] if 'generateContent' in m.get('supportedGenerationMethods',[])]
bad=('omni','image','tts','live','audio','robot','embed','lite','banana','lyria','veo'); fl=sorted([n for n in names if 'flash' in n and not any(b in n for b in bad)],reverse=True); pro=sorted([n for n in names if 'pro' in n and not any(b in n for b in bad)],reverse=True)
P='''You are scrolling Shorts on your phone late at night. You are a US gamer in your 20s who owns a PS5. This vertical video comes up with sound on. You know nothing about it. Watch and LISTEN to all of it. Be a harsh, honest viewer: most Shorts deserve 4-6, only videos that would clearly beat what is in the feed get 8+.
Return only JSON: {"frame0":n,"first2s":n,"clarity":n,"pace":n,"visual_quality":n,"voice":n,"music_sfx":n,"ending":n,"wish_to_share":n,"overall":n,
"swipe_at":"second where you would most likely swipe away, or none","what_it_said":"two sentences: what did the video tell you","confusing":[".."],"looks_cheap_or_wrong":["mm:ss what"],"voice_notes":"does it sound like a real man or a robot, which words sound odd","text_problems":["caption cut, covered, misspelled, late"],"top_fixes":["the 3 changes that would keep more people watching, most important first"],"best_moment":".."} All n are 0-10, one decimal allowed.'''
# GATE: the file is JSON {"prompt":..,"media":[{"mime":..,"data":base64}]} instead of a video: script, still or voice gate before a render. Log = numbers only.
if open(sys.argv[1],'rb').read(1)==b'{':
    q=json.load(open(sys.argv[1])); parts=[{'inline_data':{'mime_type':x['mime'],'data':x['data']}} for x in q.get('media',[])]+[{'text':q['prompt']}]; res=[]; pool=pro[:2]+fl[:5]
    for r in range(int(sys.argv[2])):
        for m in pool[r%len(pool):]+pool[:r%len(pool)]:
            try:
                d=req(B+m+':generateContent',{'contents':[{'parts':parts}],'generationConfig':{'temperature':.7,'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; res.append(j); print(m,{k:x for k,x in j.items() if isinstance(x,(int,float))},flush=True); break
            except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(4)
        time.sleep(5)
    if not q.get('media') and len(res)<2:
        sys.path.insert(0,'.'); import vb_router as VR
        for tgt in ('groq:auto-reason','groq:auto-big','openrouter:auto-free'):
            try:
                VR.ROUTES['gate']=[tgt]; t=VR.ask('gate',q['prompt'],max_tokens=5000)[0]; j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=tgt; res.append(j); print(tgt,{k:x for k,x in j.items() if isinstance(x,(int,float))},flush=True)
            except Exception as e: print('skip',tgt,type(e).__name__)
    json.dump(res,open(sys.argv[3],'w'),indent=1); sys.exit(0)
f=sys.argv[1]; rounds=int(sys.argv[2]) if len(sys.argv)>2 else 3; v=base64.b64encode(open(f,'rb').read()).decode(); res=[]; pool=(pro[:2]+fl[:5]); print('models',pool)
for r in range(rounds):
    for m in pool[r%len(pool):]+pool[:r%len(pool)]:
        try:
            d=req(B+m+':generateContent',{'contents':[{'parts':[{'inline_data':{'mime_type':'video/mp4','data':v},'video_metadata':{'fps':4}},{'text':P}]}],'generationConfig':{'temperature':.6,'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; res.append(j); print(m,{k:x for k,x in j.items() if isinstance(x,(int,float))},flush=True); break
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(4)
    time.sleep(6)
# the same marks for public reference Shorts (YouTube ids), then a blind head to head with ours
P2='''You are a US gamer in your 20s who owns a PS5, scrolling Shorts. Watch and LISTEN to video A, then video B. Different creators made them. Be harsh and fair; do not assume either one is better.
Return only JSON: {"rows":[{"moment":"frame 0|1 s|3 s|5 s|middle reveal|ending","A":"what is on screen and heard","B":"..","better":"A|B|same","why":"max 15 words"}],"marks":{"A":{"hook":n,"clarity":n,"pace":n,"visual_quality":n,"voice":n,"sound":n,"ending":n,"overall":n},"B":{..same..}},"which_would_you_watch_to_the_end":"A|B|both|none","A_is_weaker_because":["max 4, concrete, with the second"],"B_is_weaker_because":[".."]} Marks 0-10.'''
def ask(parts,pool):
    for m in pool:
        try:
            d=req(B+m+':generateContent',{'contents':[{'parts':parts}],'generationConfig':{'temperature':.5,'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; return j
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(4)
    return {}
ours={'inline_data':{'mime_type':'video/mp4','data':v}}; out={'ours':res,'refs':{},'versus':[]}
for k,i in enumerate([x for x in os.environ.get('REFS','').split(',') if x]):
    yt={'file_data':{'file_uri':'https://www.youtube.com/watch?v='+i}}; j=ask([dict(yt,video_metadata={'fps':4}),{'text':P}],pool); out['refs'][i]=j; print('REF',i,{a:x for a,x in j.items() if isinstance(x,(int,float))},flush=True); time.sleep(6)
    a,b=(ours,yt) if k%2==0 else (yt,ours); j=ask([{'text':'Video A:'},a,{'text':'Video B:'},b,{'text':P2}],pool); j['ours_is']='A' if k%2==0 else 'B'; j['ref']=i; out['versus'].append(j); print('VS',i,'ours is',j['ours_is'],j.get('marks'),j.get('which_would_you_watch_to_the_end'),flush=True); time.sleep(6)
json.dump(out if os.environ.get('REFS') else res,open(sys.argv[3],'w'),indent=1)
