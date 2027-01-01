#!/usr/bin/env python3
"""ONE SHORT FROM ONE DAY FILE (how-to: HOWTO.md). Run inside a work folder that holds day.json.
 job     day.json -> job.json for reads.py (Cole reads every part several times)
 pick    reads/ + rep.json (voice check) -> best take per part, timeline tl_use.json, vo.npz, vo_only.wav
 frames  raw/seg_START_COUNT.mp4 or raw.mp4 -> fr/f%04d.png, stops when one is missing
 mix     sounds + music + voice -> mix.wav; words that an effect hides are found by transcript and that effect is turned down
 cut     fr + mix.wav -> FINAL.mp4, SHEET.jpg      cover -> COVER.jpg      sizes -> JUDGE.mp4, upload.json, part files
 check   FINAL.mp4 -> REPORT.md + report.json (exit 1 when a check fails)      finish = frames mix cut cover sizes check"""
import sys,os,json,re,glob,subprocess,difflib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.path.insert(0,os.getcwd()); D=json.load(open('day.json')); V=D.get('voice',{}); run=lambda *a,**k:subprocess.run([str(x) for x in a],check=True,**k); PY=[sys.executable,'-W','ignore']
NUM=dict(zip('0 1 2 3 4 5 6 7 8 9 10 12'.split(),'zero one two three four five six seven eight nine ten twelve'.split()))
BIG={'30':['thirty'],'1200':['twelve','hundred'],'1200s':['twelve','hundred']}   # numbers the transcript writes as digits
def nm(w): w=re.sub(r"[^a-z0-9]",'',str(w).lower()); return NUM.get(w,w)
def toks(ws):   # [[word,a,b]] -> [(token,a,b,index)], hyphens and "PS 5" made equal on both sides
    out=[]
    for i,(w,a,b) in enumerate(ws):
        for q in re.split(r"[-\s]+",str(w)):
            q=nm(q)
            if not q: continue
            if q in BIG: out+=[(x,a,b,i) for x in BIG[q]]; continue
            if out and q=='five' and out[-1][0]=='ps': out[-1]=('ps5',out[-1][1],b,out[-1][3]); continue
            out.append((q,a,b,i))
    return out
def script(part): return [(sh,w) for sh,t in part[1] for w in t.split() if nm(w)]
def align(part,ws):
    "script words with the times of the heard ones; returns words, share really heard"
    S=script(part); a=toks([[w,0,0] for _,w in S]); b=toks(ws); T=[[None,None] for _ in S]; hit=set()
    for x in difflib.SequenceMatcher(None,[q[0] for q in a],[q[0] for q in b],autojunk=False).get_matching_blocks():
        for k in range(x.size): i=a[x.a+k][3]; hit.add(i); T[i]=[b[x.b+k][1] if T[i][0] is None else T[i][0],b[x.b+k][2]]
    i=0
    while i<len(T):
        if T[i][0] is not None: i+=1; continue
        j=i
        while j<len(T) and T[j][0] is None: j+=1
        lo=T[i-1][1] if i else 0; hi=T[j][0] if j<len(T) else (ws[-1][2] if ws else lo+.3); hi=max(hi,lo+.06*(j-i))
        for k in range(i,j): T[k]=[lo+(hi-lo)*(k-i)/(j-i),lo+(hi-lo)*(k-i+1)/(j-i)]
        i=j
    return [[w,t[0],t[1]] for (_,w),t in zip(S,T)],len(hit)/max(1,len(S))
def job(): json.dump(dict(ref='refs/cole.wav',ref_text=V.get('ref_text',open(H+'/cole_ref.txt').read().strip()),parts=[[p[0],' '.join(t for _,t in p[1])] for p in D['script']],reads=V.get('reads',3),temps=V.get('temps',[.85,1.0])),open('job.json','w'))
def pick():
    R=json.load(open('rep.json')) if os.path.exists('rep.json') else {'lines':{}}; real={}
    for v in R['lines'].values(): real.setdefault(v['from'],[]).append(v.get('real',0))
    P=dict(start=0,lead=.08,lines=[],gap={},cap={'*':.20,**V.get('cap',{})},tempo={'*':1.05},gain={},scene={}); g=V.get('gap',{}); n=0; IDS={}
    for part in D['script']:
        C=[]
        for f in sorted(glob.glob(f'reads/{part[0]}_*.json')):
            k=os.path.basename(f)[:-5]; W,h=align(part,json.load(open(f))['words']); C.append((k,h,sum(real.get(k,[0]))/max(1,len(real.get(k,[0]))),W[-1][2]-W[0][1],W))
        if not C: raise SystemExit('STOP: no reads for part '+part[0])
        med=sorted(c[3] for c in C)[len(C)//2]; want=V.get('take',{}).get(part[0]); best=next((c for c in C if c[0]==want),None) or max(C,key=lambda c:(c[1]>=.97,c[1]>=.9,round(c[2],2)-.6*max(0,abs(c[3]/med-1)-.12)))
        print('PICK',best[0],'words heard %.0f%% real %.2f length %.1f of %.1f'%(best[1]*100,best[2],best[3],med),'' if best[1]>=.9 else '  <-- WARN words missing'); json.dump({'words':best[4]},open(f'{best[0]}.json','w')); os.path.exists(best[0]+'.wav') or os.symlink(f'reads/{best[0]}.wav',best[0]+'.wav'); i=0
        for m,(sh,t) in enumerate(part[1]):
            c=len([w for w in t.split() if nm(w)])
            if sh!='-': n+=1; k=f'l{n}'; IDS[sh]=k; P['lines'].append([k,best[0],i,c]); P['scene'][k]=sh; P['gap'][k]=g.get(sh,.24 if m==len(part[1])-1 else .15)
            i+=c
    P['gap'][k]=g.get(P['scene'][k],.06); P['tempo'].update({IDS.get(a,a):b for a,b in V.get('tempo',{}).items()}); P['cap']={IDS.get(a,a):b for a,b in P['cap'].items()}; P['cost']=D.get('cost',{}); json.dump(P,open('plan.json','w'))
    run(*PY,H+'/vo.py',env=dict(os.environ,PYTHONPATH=H)); TL=json.load(open('tl_use.json'))
    for a,b in V.get('times',{}).items():   # a word time heard wrong by the transcript: "G1:when": 35.68
        sh,w=a.split(':'); q=next(x for x in TL['lines'][IDS[sh]]['words'] if nm(x[0]).startswith(nm(w))); q[1]=b if b>0 else TL['T']+b
    json.dump(TL,open('tl_use.json','w'),indent=0); json.dump([[l['s'],l['e'],' '.join(w[0] for w in l['words'])] for l in TL['lines'].values()],open('lines.json','w'))
def frames():
    TL=json.load(open('tl_use.json')); N=round(TL['T']*30); os.makedirs('fr',exist_ok=True); S=[(f,int(m[1]),int(m[2])) for f in sorted(glob.glob('raw/**/seg_*.mp4',recursive=True)) if (m:=re.search(r'seg_(\d+)_(\d+)',f))] or [('raw.mp4',0,N)]
    for f,a,n in S: run('ffmpeg','-nostdin','-v','error','-y','-i',f,'-vf','scale=in_range=pc:in_color_matrix=bt709:out_range=pc' if 'seg_' in f else 'null','-start_number',a,'fr/f%04d.png')
    miss=[i for i in range(N) if not os.path.exists(f'fr/f{i:04d}.png')]
    if miss: raise SystemExit(f'STOP: {len(miss)} of {N} frames missing: {miss[:3]} to {miss[-1]}')
_W=[]
def hear(f):
    if not _W: from faster_whisper import WhisperModel; _W.append(WhisperModel('small.en',device='cpu',compute_type='int8'))
    return [[w.word.strip(),w.start,w.end] for s in _W[0].transcribe(__import__('numpy').frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,'f4'),language='en',word_timestamps=True)[0] for w in s.words]
def lost(f):
    "script words that the transcript of f does not have: [(shot, word, time)]"
    TL=json.load(open('tl_use.json')); A=[(s[3],*w) for s in TL['shots'] for w in TL['lines']['l'+s[0][1:]]['words']]; a=toks([[w,x,y] for _,w,x,y in A]); b=[q[0] for q in toks(hear(f))]; ok=set()
    for x in difflib.SequenceMatcher(None,[q[0] for q in a],b,autojunk=False).get_matching_blocks(): ok|=set(range(x.a,x.a+x.size))
    return [(A[q[3]][0],q[0],q[1]) for i,q in enumerate(a) if i not in ok]
def mix():
    base={(s,w,t) for s,w,t in lost('vo_only.wav')}; dk={}; log=[]
    for r in range(4):
        json.dump(dk,open('duck.json','w')); run(*PY,H+'/loopmix.py',os.getcwd(),'mix','mix.wav',env=dict(os.environ,PYTHONPATH=H)); L=[q for q in lost('mix.wav') if q not in base]; print('MIX round',r,'hidden words',len(L))
        if not L or r==3: break
        from anchors import at
        for s,w,t in L:
            for i,(k,x,g) in enumerate(D['sounds']):
                if t-.7<=at(x)<=t+.25: dk[str(i)]=dk.get(str(i),1)*.5; log.append(f'{k} at {at(x):.1f} s turned down for "{w}"')
            for i,(k,x,y,g) in enumerate(D.get('beds',[])):
                if at(x)<=t<=at(y): dk[f'b{i}']=dk.get(f'b{i}',1)*.7
    json.dump(dict(voice_alone=sorted(base),mix=L,ducked=log),open('hear.json','w'))
def cut():
    e=dict(os.environ,PYTHONPATH=H); run(*PY,H+'/cut.py','render','fr','mix.wav','FINAL.mp4',env=e); import cv2,numpy as np
    TL=json.load(open('tl_use.json')); c=cv2.VideoCapture('FINAL.mp4'); I=[]; F=[(s[3],i) for s in TL['shots'] for a,b in [(round(s[1]*30),round(s[2]*30))] for i in(a+2,a+(b-a)//3,a+(b-a)*2//3,b-2)]; n=0; want={i:s for s,i in F}
    while True:
        ok,f=c.read()
        if not ok: break
        if n in want: q=cv2.resize(f,(216,384),interpolation=cv2.INTER_AREA); cv2.putText(q,f'{want[n]} {n/30:.1f}',(4,16),0,.5,(0,255,255),1); I.append(q)
        n+=1
    while len(I)%12: I.append(np.zeros_like(I[0]))
    cv2.imwrite('SHEET.jpg',np.vstack([np.hstack(I[k:k+12]) for k in range(0,len(I),12)]),[1,82])
def cover():
    "a clean frame + the console's name + the problem, both above 65% of the height"
    from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance; from anchors import at
    c=D['cover']; f=c.get('file') or 'fr/f%04d.png'%round(at(c['frame'])*30); im=Image.open(f).convert('RGB').resize((1080,1920),Image.LANCZOS); im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.10); W=1080; lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay); y=c.get('y',300)
    for t,yy,n,s,box,pad in((c['name'],y,'Inter-Black.otf',230,(9,12,20,235),36),(c['problem'],y+200,'Anton-Regular.ttf',128,(214,18,22,255),34)):
        ft=ImageFont.truetype(f'{H}/fonts/{n}',s)
        while d.textlength(t,font=ft)>W-140: s-=4; ft=ImageFont.truetype(f'{H}/fonts/{n}',s)
        w=d.textlength(t,font=ft); b=d.textbbox((W/2,yy),t,font=ft,anchor='mm'); d.rounded_rectangle((W/2-w/2-pad,b[1]-pad*.7,W/2+w/2+pad,b[3]+pad*.7),26,fill=box); d.text((W/2,yy),t,font=ft,fill=(255,)*4,anchor='mm')
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.paste((0,0,0,140),(0,10),lay.split()[3]); im=im.convert('RGBA'); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(lay); im.convert('RGB').save('COVER.jpg',quality=92)
def sizes():
    T=json.load(open('tl_use.json'))['T']; run('ffmpeg','-nostdin','-v','error','-y','-i','FINAL.mp4','-vf','scale=720:1280','-c:v','libx264','-preset','slow','-b:v',int(min(2500,6.3*8000/T-130)*1000),'-maxrate','3M','-bufsize','4M','-c:a','aac','-b:a','128k','-movflags','+faststart','JUDGE.mp4')
    [os.remove(f) for f in glob.glob('FINAL.part*')]; run('split','-b','9000000','-d','-a','2','FINAL.mp4','FINAL.part'); open('FINAL.md5','w').write(subprocess.run(['md5sum','FINAL.mp4'],capture_output=True,text=True).stdout.split()[0])
    if D.get('youtube'): json.dump(dict(D['youtube'],file='FINAL.mp4',thumbnail='COVER.jpg',categoryId='20',madeForKids=False),open('upload.json','w'),indent=1)
def check():
    import cv2,numpy as np; from anchors import at; TL=json.load(open('tl_use.json')); T=TL['T']; R=[]; add=lambda n,ok,t:R.append((n,bool(ok),t))
    p=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json','FINAL.mp4'],capture_output=True,text=True).stdout); v=next(s for s in p['streams'] if s['codec_type']=='video'); mb=int(p['format']['size'])/1e6; add('File',(v['width'],v['height'],v['codec_name'])==(1080,1920,'h264') and abs(float(p['format']['duration'])-T)<.08 and mb<100,f"{v['width']}x{v['height']} {v['codec_name']}, {float(p['format']['duration']):.2f} s, {mb:.1f} MB")
    e=subprocess.run(['ffmpeg','-nostdin','-i','FINAL.mp4','-vf','blackdetect=d=0.05:pix_th=0.06,freezedetect=n=0.0008:d=0.35','-af','ebur128=peak=true,silencedetect=n=-38dB:d=0.35','-f','null','-'],capture_output=True,text=True).stderr; bad=[l.split('] ')[-1] for l in e.splitlines() if re.search('black_start|freeze_start|silence_start',l)]; add('Black, frozen, silent',not bad,'; '.join(bad) or 'none found')
    I=float(re.findall(r'I:\s+(-[\d.]+) LUFS',e)[-1]); pk=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1]); add('Loudness',abs(I+14)<=.7 and pk<=-1,f'{I} LUFS, peak {pk}')
    c=cv2.VideoCapture('FINAL.mp4'); P=[]
    while True:
        ok,f=c.read()
        if not ok: break
        P.append(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA).astype('f4'))
    d=[float(np.abs(P[i+1]-P[i]).mean()) for i in range(len(P)-1)]; own=[round(s[1]*30) for s in TL['shots']]+[round(at(x[k])*30) for x in D.get('cards',[]) for k in('from','to')]
    G=[round(i/30,2) for i in range(1,len(P)-1) if min(d[i-1],d[i])>1.8*max(float(np.abs(P[i+1]-P[i-1]).mean()),.4) and min(d[i-1],d[i])>2 and min(abs(i-o) for o in own)>2]; add('One-frame flashes',not G,f'at {G}' if G else 'none found')
    j=float(np.abs(P[0]-P[-1]).mean()); near=max(d[:4]+d[-4:]); add('Loop picture',j<=max(8,2.2*near),f'last to first {j:.1f}, steps near it up to {near:.1f}')
    import soundfile as sf; q,_=sf.read('mix.wav'); q=q.mean(1) if q.ndim>1 else q; st=abs(q[0]-q[-1]); n99=float(np.quantile(np.abs(np.diff(q)),.99)); add('Loop sound',st<=n99,f'step {st:.4f}, normal {n99:.4f}')
    L=lost('FINAL.mp4'); base=[tuple(x) for x in json.load(open('hear.json'))['voice_alone']] if os.path.exists('hear.json') else lost('vo_only.wav'); L2=[x for x in L if tuple(x) not in base]; add('Words in the finished sound',not L2,('hidden by sound: '+', '.join(f'{w} ({s})' for s,w,_ in L2) if L2 else 'transcript has the script')+('; not heard in the voice alone either: '+', '.join(f'{w} ({s})' for s,w,_ in base) if base else ''))
    if os.path.exists('rep_final.json'): r=[x['real'] for x in json.load(open('rep_final.json'))['lines'].values()]; add('Voice check',min(r)>=.40,f'{sum(x>=.40 for x in r)} of {len(r)} lines pass, median {np.median(r):.2f}, lowest {min(r):.2f} (mark 0.40)')
    else: add('Voice check',False,'not run')
    if os.path.exists('marks.json'):
        m=json.load(open('marks.json')); m=m['ours'] if isinstance(m,dict) else m; o=[x['overall'] for x in m if 'overall' in x]; add('Outside viewer',o and np.mean(o)>=6,('marks '+', '.join(map(str,o))+f', average {np.mean(o):.1f}; swipe at: '+', '.join(str(x.get('swipe_at')) for x in m)+'; looks wrong: '+'; '.join(str(y) for x in m for y in x.get('looks_cheap_or_wrong',[])[:2])) if o else 'no answer (free limit)')
    else: add('Outside viewer',False,'not run')
    json.dump([dict(check=a,ok=b,text=t) for a,b,t in R],open('report.json','w'),indent=1); ok=all(b for _,b,_ in R)
    s=f"# Automatic check: {D['name']}\n"+('ALL AUTOMATIC CHECKS PASS' if ok else 'NOT PASSED: '+', '.join(a for a,b,_ in R if not b))+'\n'+''.join(f"- {'ok  ' if b else 'FAIL'} {a}: {t}\n" for a,b,t in R)+'- STILL BY HAND: look at SHEET.jpg and COVER.jpg (edges, 3D, hands), facts and rights, nobody has listened by ear.\n'; open('REPORT.md','w').write(s); print(s); return ok
if __name__=='__main__':
    q=sys.argv[1:] or [print(__doc__) or sys.exit()]
    if q==['finish']: q='frames mix cut cover sizes check'.split()
    for x in q:
        if x not in 'job pick frames mix cut cover sizes check'.split(): sys.exit(__doc__)
        if globals()[x]() is False and x=='check': sys.exit(1)
