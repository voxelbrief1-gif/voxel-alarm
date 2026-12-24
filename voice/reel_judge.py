"""One reel per voice (best take of every line), all reels judged blind in one call. python reel_judge.py takes.json <dir> [rounds] -> reel_judge.json + log"""
import sys,json,glob,os,random,base64,subprocess,time,re,urllib.request,collections
J,D=json.load(open(sys.argv[1])),sys.argv[2]; RN=int(sys.argv[3]) if len(sys.argv)>3 else 3; H={'x-goog-api-key':os.environ['GEMINI_API_KEY'].strip(),'Content-Type':'application/json'}; B='https://generativelanguage.googleapis.com/v1beta/models'
req=lambda u,b=None:json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers=H),timeout=300))
ml=[x['name'].split('/')[-1] for x in req(B+'?pageSize=200')['models'] if 'generateContent' in x.get('supportedGenerationMethods',[])]; ml=sorted([n for n in ml if n.startswith('gemini') and 'flash' in n and not re.search('tts|image|embed|live|audio|exp|omni|latest',n)],key=lambda n:('lite' not in n,n),reverse=True)
V=sorted(os.path.basename(p) for p in glob.glob(D+'/*') if os.path.isdir(p)); reel={}; print('voices',V,ml)
PICK=[*range(0,9),*range(56,67),*range(89,98),*range(130,136)]
if glob.glob(D+'/*/g000.flac'):
    for v in V:
        fs=[f'{D}/{v}/g{i:03d}.flac' for i in PICK if os.path.exists(f'{D}/{v}/g{i:03d}.flac')]; a=' '.join(f'-i {f}' for f in fs); n=len(fs); g=''.join(f'[{i}]aresample=24000,aformat=channel_layouts=mono[a{i}];' for i in range(n))+''.join(f'[a{i}]' for i in range(n))+f'concat=n={n}:v=0:a=1,loudnorm=I=-17:TP=-2,aresample=24000'
        subprocess.run(f'ffmpeg -v error -y {a} -filter_complex "{g}" -b:a 64k reel_{v}.mp3',shell=True,check=True); reel[v]=base64.b64encode(open(f'reel_{v}.mp3','rb').read()).decode(); print(v,'whole-script reel',n,'lines')
else:
  for v in V:
      fs=[]
      for l in J['lines']:
          c=[(json.load(open(f)).get('match',0),f[:-5]+'.wav') for f in sorted(glob.glob(f"{D}/{v}/{l['id']}_*.json"))]
          if c: fs.append(max(c)[1])
      m=[json.load(open(f[:-4]+'.json'))['match'] for f in fs]; print(v,'lines',len(fs),'match avg %.2f min %.2f'%(sum(m)/len(m),min(m)))
      a=' '.join(f'-i {f}' for f in fs); g=''.join(f'[{i}]aresample=24000,aformat=channel_layouts=mono,loudnorm=I=-17:TP=-2,aresample=24000,apad=pad_dur=0.35[a{i}];' for i in range(len(fs)))+''.join(f'[a{i}]' for i in range(len(fs)))+f'concat=n={len(fs)}:v=0:a=1'
      subprocess.run(f'ffmpeg -v error -y {a} -filter_complex "{g}" -b:a 80k reel_{v}.mp3',shell=True,check=True); reel[v]=base64.b64encode(open(f'reel_{v}.mp3','rb').read()).decode()
P='''These are blind recordings of the same script lines by different narrators for a 10-minute YouTube story about the PS5. Some may be A.I. voices, some real people. You are a picky US viewer with headphones who closes a video the moment the voice sounds like A.I. For each recording give 0-10 marks (use the whole scale, no ties in "real"): real (a real human, natural breath, stress, uneven rhythm), american (native US accent), age (guess in years), emotion (feeling fits the words: secret, shock, dry joke, sadness), clean (no buzz, slur, cut or wrong words). Return only JSON {"rank":["best number first"],"voices":[{"n":1,"real":n,"american":n,"age":n,"emotion":n,"clean":n,"note":"max 15 words","worst_line":"words","odd":["exact words that sound wrong, robotic or mispronounced"]}]}'''
S=collections.defaultdict(list); out=[]
for r in range(RN):
    o=V[:]; random.Random(11+r).shuffle(o); pt=[{'text':P}]
    for i,v in enumerate(o): pt+=[{'text':f'Recording {i+1}:'},{'inline_data':{'mime_type':'audio/mp3','data':reel[v]}}]
    for m in ml[r%2:]+ml[:r%2]:
        try:
            j=json.loads(req(f'{B}/{m}:generateContent',{'contents':[{'parts':pt}],'generationConfig':{'temperature':.3,'responseMimeType':'application/json'}})['candidates'][0]['content']['parts'][0]['text'])
            for q in j['voices']: v=o[int(q['n'])-1]; q['voice']=v; S[v].append(q); print(m,v,{k:q.get(k) for k in('real','american','age','emotion','clean','note','odd')},flush=True)
            out.append(j); break
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__),flush=True); time.sleep(3)
    time.sleep(5)
for v in sorted(S,key=lambda v:-sum(q['real']*2+q['emotion']+q['american'] for q in S[v])/len(S[v])): print('TOTAL',v,{k:round(sum(q[k] for q in S[v])/len(S[v]),1) for k in('real','american','age','emotion','clean')},len(S[v]))
json.dump(out,open('reel_judge.json','w'),indent=1)
