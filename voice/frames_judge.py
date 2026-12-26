# Fallback when Gemini's free limit is used up: free vision models look at time-stamped frame sheets of the finished Short + its spoken words. No sound. Marks only in the log.
import os,sys,json,base64,re,time,subprocess,urllib.request
v,words,out=sys.argv[1:4]; T=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v]))
os.makedirs('fj',exist_ok=True); subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-vf',"fps=24/%f,scale=300:-1,tile=8x1:padding=6"%T,'fj/s%d.jpg'],check=True); S=[base64.b64encode(open(f'fj/s{i}.jpg','rb').read()).decode() for i in(1,2,3)]
P='''You are a US gamer in your 20s, scrolling Shorts late at night, harsh and honest: most Shorts deserve 4-6, only videos that clearly beat the feed get 8+. The 3 pictures are 24 frames of ONE vertical video in order (8 per picture, left to right, about %.1f s apart, %d s in all). It loops: the end runs into the start. You can't hear it; these are the words spoken: "%s"
Return only JSON: {"hook":n,"clarity":n,"pace":n,"visual_quality":n,"ending_and_loop":n,"wish_to_share":n,"overall":n,"looks_cheap_or_wrong":["frame number: what"],"top_fixes":["3 changes, most important first"]} All n 0-10, one decimal allowed.'''%(T/24,T,words)
C=[{'type':'text','text':P}]+[{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+s}} for s in S]; res=[]
def ask(u,k,m):
    r=urllib.request.Request(u,data=json.dumps({'model':m,'messages':[{'role':'user','content':C}],'temperature':.5}).encode(),headers={'Authorization':'Bearer '+k,'Content-Type':'application/json'}); t=json.load(urllib.request.urlopen(r,timeout=120))['choices'][0]['message']['content']; return json.loads(re.search(r'\{.*\}',t,re.S).group(0))
J=[]
if os.environ.get('GITHUB_TOKEN'): J+=[('https://models.github.ai/inference/chat/completions',os.environ['GITHUB_TOKEN'],m) for m in('openai/gpt-4.1','openai/gpt-4o','openai/gpt-4.1-mini')]
k=os.environ.get('OPENROUTER_API_KEY')
if k:
    ms=[m['id'] for m in json.load(urllib.request.urlopen('https://openrouter.ai/api/v1/models',timeout=60))['data'] if m['id'].endswith(':free') and 'image' in (m.get('architecture') or {}).get('input_modalities',[])]; J+=[('https://openrouter.ai/api/v1/chat/completions',k,m) for m in ms[:5]]
for u,k,m in J:
    if len(res)>=4: break
    try: j=ask(u,k,m); j['model']=m; res.append(j); print('FRAMES',m,{a:x for a,x in j.items() if isinstance(x,(int,float))},flush=True)
    except Exception as e: print('skip',m,getattr(e,'code',type(e).__name__),flush=True)
    time.sleep(5)
json.dump(res,open(out,'w'),indent=1)
