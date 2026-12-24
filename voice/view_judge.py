# A cold viewer's opinion of a finished Short: Gemini sees only the video (no plan, no script). Log = marks only, full text goes to private Drive.
import os,sys,json,base64,re,time,urllib.request,urllib.error
KEY=os.environ['GEMINI_API_KEY']; H={'x-goog-api-key':KEY,'Content-Type':'application/json'}; B='https://generativelanguage.googleapis.com/v1beta/'
def req(u,b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers=H),timeout=400))
names=[m['name'] for m in req(B+'models?pageSize=200')['models'] if 'generateContent' in m.get('supportedGenerationMethods',[])]
bad=('omni','image','tts','live','audio','robot','embed','lite'); fl=sorted([n for n in names if 'flash' in n and not any(b in n for b in bad)],reverse=True); pro=sorted([n for n in names if 'pro' in n and not any(b in n for b in bad)],reverse=True)
P='''You are scrolling Shorts on your phone late at night. You are a US gamer in your 20s who owns a PS5. This vertical video comes up with sound on. You know nothing about it. Watch and LISTEN to all of it. Be a harsh, honest viewer: most Shorts deserve 4-6, only videos that would clearly beat what is in the feed get 8+.
Return only JSON: {"frame0":n,"first2s":n,"clarity":n,"pace":n,"visual_quality":n,"voice":n,"music_sfx":n,"ending":n,"wish_to_share":n,"overall":n,
"swipe_at":"second where you would most likely swipe away, or none","what_it_said":"two sentences: what did the video tell you","confusing":[".."],"looks_cheap_or_wrong":["mm:ss what"],"voice_notes":"does it sound like a real man or a robot, which words sound odd","text_problems":["caption cut, covered, misspelled, late"],"top_fixes":["the 3 changes that would keep more people watching, most important first"],"best_moment":".."} All n are 0-10, one decimal allowed.'''
PL='''You are a US gamer in your 20s who owns a PS5. On your YouTube home page you see the three thumbnails and titles given first (pictures in order A, B, C). Then you open the video. You know nothing else about it. Watch and LISTEN to all of it. Be a harsh, honest viewer: most videos deserve 4-6, only videos that clearly beat what else is on your home page get 8+.
Return only JSON: {"title_thumbnail":n,"first15s":n,"clarity":n,"pace":n,"visual_quality":n,"voice":n,"middle":n,"ending":n,"overall":n,"best_thumbnail":"A, B or C and why","would_click":"yes/no and why","leave_at":["mm:ss and why you would leave or skip there"],"what_it_said":"three sentences","confusing":["mm:ss what"],"looks_cheap_or_wrong":["mm:ss what"],"voice_notes":"real man or robot, which words sound odd, with mm:ss","text_problems":["mm:ss"],"repeated_pictures":["mm:ss"],"top_fixes":["the 3 changes that would keep more people watching, most important first"],"best_moment":".."} All n are 0-10, one decimal allowed.'''
PA='''Listen to this whole narration (one male narrator, English, for a US gaming documentary). You are a strict voice director. Return only JSON: {"human":n 0-10,"energy":n,"clear":n,"bad":[{"t":"mm:ss","words":"the exact words","problem":"mispronounced / glitch / robotic / rushed / wrong emotion / cut off / strange noise"}],"best":["mm:ss"],"summary":".."}. List only problems a normal viewer would notice, worst first, at most 15.'''
AUD=sys.argv[1].endswith('.mp3'); LONG=os.path.exists('titles.txt')
f=sys.argv[1]; rounds=int(sys.argv[2]) if len(sys.argv)>2 else 3; v=base64.b64encode(open(f,'rb').read()).decode(); res=[]; pool=(pro[:2]+fl[:5]); print('models',pool)
if AUD: PARTS=[{'inline_data':{'mime_type':'audio/mp3','data':v}},{'text':PA}]
elif LONG: PARTS=[{'text':open('titles.txt').read()}]+[{'inline_data':{'mime_type':'image/jpeg','data':base64.b64encode(open(f'thumb_{k}.jpg','rb').read()).decode()}} for k in 'ABC']+[{'inline_data':{'mime_type':'video/mp4','data':v},'video_metadata':{'fps':1}},{'text':PL}]
else: PARTS=[{'inline_data':{'mime_type':'video/mp4','data':v},'video_metadata':{'fps':4}},{'text':P}]
for r in range(rounds):
    for m in pool[r%len(pool):]+pool[:r%len(pool)]:
        try:
            d=req(B+m+':generateContent',{'contents':[{'parts':PARTS}],'generationConfig':{'temperature':.6,**({'mediaResolution':'MEDIA_RESOLUTION_LOW'} if LONG else {}),'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; res.append(j); print(m,{k:x for k,x in j.items() if isinstance(x,(int,float))},flush=True); break
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(4)
    time.sleep(6)
json.dump(res,open(sys.argv[3],'w'),indent=1)
