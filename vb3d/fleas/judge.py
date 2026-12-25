# cold viewer + sound opinion on a Short without narration. Log: marks only; full text -> file
import os,sys,json,base64,re,time,urllib.request
KEY=os.environ['GEMINI_API_KEY']; H={'x-goog-api-key':KEY,'Content-Type':'application/json'}; B='https://generativelanguage.googleapis.com/v1beta/'
def req(u,b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers=H),timeout=400))
names=[m['name'] for m in req(B+'models?pageSize=200')['models'] if 'generateContent' in m.get('supportedGenerationMethods',[])]
bad=('omni','image','tts','live','audio','robot','embed','lite'); fl=sorted([n for n in names if 'flash' in n and not any(b in n for b in bad)],reverse=True); pro=sorted([n for n in names if 'pro' in n and not any(b in n for b in bad)],reverse=True); pool=pro[:2]+fl[:5]
P='''You are scrolling Shorts on your phone. You have heard of the game Silksong but never played it. This vertical video comes up with sound on. It has no narration on purpose. Watch and LISTEN to all of it. Be a harsh, honest viewer: most Shorts deserve 4-6.
Return only JSON: {"story":"what happens, scene by scene, with seconds, in your own words","frame0":n,"first2s":n,"clarity":n,"pace":n,"too_fast_at":["mm:ss what I could not follow"],"too_slow_at":["mm:ss"],"funny":n,"visual_quality":n,"sound":n,"sound_notes":["mm:ss which sound is annoying, too loud, too quiet, cheap or missing"],"music_notes":"..","ending_and_loop":n,"wish_to_share":n,"overall":n,"swipe_at":"second or none","confusing":[".."],"looks_wrong":["mm:ss what"],"counter_text":"what does the box at the top say and does it help","top_fixes":["3 changes, most important first"],"best_moment":".."} All n are 0-10, one decimal allowed.'''
v=base64.b64encode(open(sys.argv[1],'rb').read()).decode(); res=[]; print('models',pool)
for r in range(int(sys.argv[2])):
    for m in pool[r%len(pool):]+pool[:r%len(pool)]:
        try:
            d=req(B+m+':generateContent',{'contents':[{'parts':[{'inline_data':{'mime_type':'video/mp4','data':v},'video_metadata':{'fps':8}},{'text':P}]}],'generationConfig':{'temperature':.6,'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; res.append(j); print(m,{k:x for k,x in j.items() if isinstance(x,(int,float))},flush=True); break
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(4)
    time.sleep(6)
json.dump(res,open(sys.argv[3],'w'),indent=1)
