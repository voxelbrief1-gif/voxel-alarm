"""Best take per paragraph -> one flac per script line + word times + natural gaps. python qwen_pick.py <dir with qNN_k.wav/json> <out> ["q03=1,q07=0" overrides]"""
import sys,json,glob,os,re,difflib,numpy as np,soundfile as sf
D,O=sys.argv[1],sys.argv[2]; OV=dict(x.split('=') for x in (sys.argv[3] if len(sys.argv)>3 else '').split(',') if '=' in x); os.makedirs(O,exist_ok=True); T={}
for f in sorted(glob.glob(D+'/q*_*.json')): j=json.load(open(f)); g,k=os.path.basename(f)[:-5].split('_'); T.setdefault(g,[]).append((j['match']*3-.35*abs(j['wps']-2.9)-(0 if j['ok'] else 1.5)+min(.25,j['sd']*.03),k,j,f[:-5]))
M={}
norm=lambda s:re.sub(r"[^a-z0-9 ]"," ",s.lower().replace("'","")).split()
TX={}
for jf in sys.argv[4:]:
    for g in json.load(open(jf))['groups']: TX[g['id']]=g['texts']
def cuts(j,e,sr,n):
    "boundary = middle of the longest quiet stretch between the last word of one line and the first word of the next"
    ws=j['words']; want=[];own=[]
    for li,t in enumerate(TX[j['gid']]):
        for z in norm(t): want.append(z); own.append(li)
    got=[];gi=[]
    for wi,a in enumerate(ws):
        for z in norm(a[0]): got.append(z); gi.append(wi)
    mp={}
    for a,b,m in difflib.SequenceMatcher(None,want,got,autojunk=False).get_matching_blocks():
        for q in range(m): mp[a+q]=gi[b+q]
    C=[0.0]
    for li in range(1,len(TX[j['gid']])):
        L_=[(i,mp[i]) for i in range(len(want)) if own[i]==li-1 and i in mp]; R_=[(i,mp[i]) for i in range(len(want)) if own[i]==li and i in mp]; il,wl=L_[-1]; ir,wr=R_[0]
        last=max(i for i in range(len(want)) if own[i]==li-1); first=min(i for i in range(len(want)) if own[i]==li); wl=min(wr-1,wl+(last-il)) if wr>wl else wl; wr=max(wl+1,wr-(ir-first))   # words the recogniser wrote differently (numbers, names)
        a=(ws[wl][1]*.45+ws[wl][2]*.55); b=(ws[wr][1]*.45+ws[wr][2]*.55); ia,ib=int(a*sr),max(int(a*sr)+int(.08*sr),int(b*sr)); q=e[ia:ib]<max(.004,.10*np.percentile(e,95)); d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0])); runs=[(y-x,x,y) for x,y in zip(d[::2],d[1::2])]
        C.append((ia+(sum(max(runs)[1:])//2 if runs else int(np.argmin(e[ia:ib]))))/sr)
    return C+[n/sr]
for g,c in sorted(T.items()):
    s,k,j,p=next((x for x in c if x[1]==OV.get(g)),max(c,key=lambda x:x[0])); x,sr=sf.read(p+'.wav'); e=np.convolve(np.abs(x),np.ones(int(.02*sr))/int(.02*sr),'same'); r=np.sqrt(np.mean(x[np.abs(x)>.01]**2)); j['gid']=g; C=cuts(j,e,sr,len(x)) if g in TX else j['cut']; ed=[]
    for a,b in zip(C[:-1],C[1:]):
        on=np.flatnonzero(e[int(a*sr):max(int(a*sr)+1,int(b*sr))]>.006); ed.append((a+on[0]/sr,a+on[-1]/sr) if len(on) else (a,b))
    for n,i in enumerate(j['lines']):
        a,b=C[n],C[n+1]; sf.write(f'{O}/g{i:03d}.flac',x[int(a*sr):int(b*sr)],sr); ws=[[w,round(s_-a,3),round(e_-a,3)] for w,s_,e_ in j['words'] if a-.05<=(s_+e_)/2<b+.05]; json.dump(ws,open(f'{O}/g{i:03d}.json','w'))
        M[i]=dict(g=g,k=k,rms=float(r),gap=round(ed[n+1][0]-ed[n][1],3) if n+1<len(ed) else None)
    print(g,'take',k,'score %.2f match %.2f wps %.2f ok %s'%(s,j['match'],j['wps'],j['ok']),'| others',[(y[1],round(y[0],2)) for y in c if y[1]!=k])
json.dump(M,open(O+'/meta.json','w'))
