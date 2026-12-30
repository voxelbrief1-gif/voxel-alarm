# picture judge: v.mp4 is really a tar with p.txt (question) and A.jpg, B.jpg ...; Gemini compares them. Log = marks only, full text goes to private Drive.
import os,sys,json,base64,re,time,tarfile,glob,urllib.request
KEY=os.environ['GEMINI_API_KEY']; H={'x-goog-api-key':KEY,'Content-Type':'application/json'}; B='https://generativelanguage.googleapis.com/v1beta/'
def req(u,b=None): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers=H),timeout=300))
names=[m['name'] for m in req(B+'models?pageSize=200')['models'] if 'generateContent' in m.get('supportedGenerationMethods',[])]
bad=('omni','image','tts','live','audio','robot','embed','lite'); pool=sorted([n for n in names if 'pro' in n and not any(b in n for b in bad)],reverse=True)[:2]+sorted([n for n in names if 'flash' in n and not any(b in n for b in bad)],reverse=True)[:5]
tarfile.open(sys.argv[1]).extractall('j',filter='data'); parts=[]
for f in sorted(glob.glob('j/*.jpg')): parts+=[{'text':'Picture '+os.path.basename(f)[:-4]+':'},{'inline_data':{'mime_type':'image/jpeg','data':base64.b64encode(open(f,'rb').read()).decode()}}]
parts.append({'text':open('j/p.txt').read()}); res=[]
for r in range(int(sys.argv[2])):
    for m in pool[r%len(pool):]+pool[:r%len(pool)]:
        try:
            d=req(B+m+':generateContent',{'contents':[{'parts':parts}],'generationConfig':{'temperature':.4,'responseMimeType':'application/json'}}); t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']); j=json.loads(re.search(r'\{.*\}',t,re.S).group(0)); j['model']=m; res.append(j); print(m,j.get('marks'),flush=True); break
        except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__)); time.sleep(5)
    time.sleep(8)
json.dump(res,open(sys.argv[3],'w'),indent=1)
