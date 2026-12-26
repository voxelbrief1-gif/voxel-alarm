"""Packs voice takes from the build Drive into a few zips that the connector can fetch: python gk_pack.py job.json out <folder,folder>  (json + mono flac, plus a small table of pitch and level)."""
import sys,os,json,glob,subprocess,zipfile,numpy as np,soundfile as sf,librosa
J=os.environ["JOB"]; src=os.environ.get("OUTROOT","gdsafe:PX_build/")+J+"/"; T={}
for d in json.load(open(sys.argv[1]))["pack"]:
    subprocess.run(["rclone","copy",src+d,"in/"+d,"-q"]); fs=sorted(glob.glob(f"in/{d}/*.flac")+glob.glob(f"in/{d}/*.wav")); n=0; Z=None; sz=0
    for f in fs:
        x,sr=sf.read(f,dtype="float32"); b=os.path.splitext(f)[0]; q=librosa.resample(x,orig_sr=sr,target_sr=16000); p,_,_=librosa.pyin(q,fmin=60,fmax=350,sr=16000,frame_length=1024); p=p[~np.isnan(p)]
        e=json.load(open(b+".json")) if os.path.exists(b+".json") else {}; e["pitch"]=float(np.median(p)) if len(p) else 0; e["mel"]=float((12*np.log2(p/np.median(p))).std()) if len(p) else 0; T[d+"/"+os.path.basename(b)]=e
        if Z is None or sz>7e6:
            if Z: Z.close()
            Z=zipfile.ZipFile(f"{d}_{n}.zip","w"); n+=1; sz=0
        if f.endswith(".wav"): g=b+".flac"; sf.write(g,x,sr,subtype="PCM_16"); f=g
        Z.write(f,os.path.basename(f)); sz+=os.path.getsize(f)
    if Z: Z.close()
    json.dump({k:v for k,v in T.items() if k.startswith(d+"/")},open(f"{d}.json","w"))
    for f in glob.glob(f"{d}_*.zip")+[f"{d}.json"]: subprocess.run(["rclone","copyto",f,f"gdsafe:PX_build/{J}/pack/{f}","-q"])
    print("PACKED",d,len(fs),n,flush=True)
