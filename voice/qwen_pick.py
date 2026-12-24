"""Best take per paragraph -> one flac per script line + word times + natural gaps. python qwen_pick.py <dir with qNN_k.wav/json> <out> ["q03=1,q07=0" overrides]"""
import sys,json,glob,os,re,numpy as np,soundfile as sf
D,O=sys.argv[1],sys.argv[2]; OV=dict(x.split('=') for x in (sys.argv[3] if len(sys.argv)>3 else '').split(',') if '=' in x); os.makedirs(O,exist_ok=True); T={}
for f in sorted(glob.glob(D+'/q*_*.json')): j=json.load(open(f)); g,k=os.path.basename(f)[:-5].split('_'); T.setdefault(g,[]).append((j['match']*3-.35*abs(j['wps']-2.9)-(0 if j['ok'] else 1.5)+min(.25,j['sd']*.03),k,j,f[:-5]))
M={}
for g,c in sorted(T.items()):
    s,k,j,p=next((x for x in c if x[1]==OV.get(g)),max(c,key=lambda x:x[0])); x,sr=sf.read(p+'.wav'); e=np.convolve(np.abs(x),np.ones(int(.02*sr))/int(.02*sr),'same'); r=np.sqrt(np.mean(x[np.abs(x)>.01]**2)); C=j['cut']; ed=[]
    for a,b in zip(C[:-1],C[1:]):
        on=np.flatnonzero(e[int(a*sr):max(int(a*sr)+1,int(b*sr))]>.006); ed.append((a+on[0]/sr,a+on[-1]/sr) if len(on) else (a,b))
    for n,i in enumerate(j['lines']):
        a,b=C[n],C[n+1]; sf.write(f'{O}/g{i:03d}.flac',x[int(a*sr):int(b*sr)],sr); ws=[[w,round(s_-a,3),round(e_-a,3)] for w,s_,e_ in j['words'] if a-.05<=(s_+e_)/2<b+.05]; json.dump(ws,open(f'{O}/g{i:03d}.json','w'))
        M[i]=dict(g=g,k=k,rms=float(r),gap=round(ed[n+1][0]-ed[n][1],3) if n+1<len(ed) else None)
    print(g,'take',k,'score %.2f match %.2f wps %.2f ok %s'%(s,j['match'],j['wps'],j['ok']),'| others',[(y[1],round(y[0],2)) for y in c if y[1]!=k])
json.dump(M,open(O+'/meta.json','w'))
