"""Best take per paragraph for one cloned voice, then one flac per script line. python door_pick.py <reads dir> <groups.json> <voice check json or -> <prefix> <out dir> ["q03=1" overrides]"""
import sys,json,glob,os,re,subprocess,shutil,numpy as np,soundfile as sf,librosa
D,GJ,VC,PX,O=sys.argv[1:6]; OV=sys.argv[6] if len(sys.argv)>6 else ''; T='takes_'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); G={g['id']:g for g in json.load(open(GJ))['groups']}; vc=json.load(open(VC)) if VC!='-' and os.path.exists(VC) else {}
sc={}
def walk(o):
    if isinstance(o,dict):
        n=o.get('id') or o.get('file') or o.get('name'); v=next((o[k] for k in('score','human','p','mean','median') if isinstance(o.get(k),(int,float))),None)
        if isinstance(n,str) and v is not None: sc.setdefault(os.path.basename(n).split('.')[0],[]).append(v)
        for k,x in o.items(): 
            if isinstance(x,(int,float)) and re.search(r'__q\d',k): sc.setdefault(os.path.basename(k).split('.')[0],[]).append(x)
            walk(x)
    elif isinstance(o,list): [walk(x) for x in o]
walk(vc)
for f in sorted(glob.glob(f'{D}/{PX}__q*_*.json')):
    n=os.path.basename(f)[:-5]; g,k=n.split('__')[1].split('_'); j=json.load(open(f)); x,sr=sf.read(f[:-5]+'.wav'); y=librosa.resample(x,orig_sr=sr,target_sr=16000); p,_,_=librosa.pyin(y,fmin=60,fmax=350,sr=16000,frame_length=1024); p=p[~np.isnan(p)]; med=float(np.median(p)); sd=float((12*np.log2(p/med)).std())
    ws=j['words']; wps=len(ws)/max(.1,ws[-1][2]-ws[0][1]); gap=max([b[1]-a[2] for a,b in zip(ws,ws[1:])]+[0]); v=float(np.mean(sc.get(n,[.6])))
    j.update(wps=wps,ok=bool(j['match']>=.93 and gap<1.6 and 88<med<185),sd=sd+3*v-.02*abs(med-125),lines=G[g]['lines'],cut=[0,len(x)/sr]); json.dump(j,open(f'{T}/{g}_{k}.json','w')); shutil.copy(f[:-5]+'.wav',f'{T}/{g}_{k}.wav'); print(n,'match %.2f wps %.2f pitch %.0f melody %.1f gap %.2f human %.2f ok %s'%(j['match'],wps,med,sd,gap,v,j['ok']))
subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),'qwen_pick.py'),T,O,OV,GJ],check=True)
