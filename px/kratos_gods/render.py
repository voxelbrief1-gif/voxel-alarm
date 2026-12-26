# raw pictures: python3 render.py tl.json outdir [shard n] [procs]   every shot -> outdir/<id>.mp4 (1080p, no text). Short: tl has "shots"
import sys,json,os,subprocess,time,traceback
TL=json.load(open(sys.argv[1])); OUT=sys.argv[2]; SHD,NS=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,1); NP=int(sys.argv[5]) if len(sys.argv)>5 else 3; ONLY=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None
W,H=(1080,1920) if TL.get('short') else (1920,1080)
def job(a):
    import cv2; cv2.setNumThreads(1)
    x,b,n=a; fn=f'{OUT}/{n}.mp4'
    if os.path.exists(fn): return n,0
    t0=time.time()
    try:
        if TL.get('short'): import short_shots as SH
        else: import shots as SH
        f=getattr(SH,n); N=round((b-x)*30); tmp=f'{OUT}/tmp_{n}.mp4'; P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-crf','7','-pix_fmt','yuv444p','-threads','1',tmp],stdin=subprocess.PIPE); d=b-x
        for k in range(N):
            q=k/30; w,s,c,m,fx,wv=f(q/d,q,d,40+x+q); P.stdin.write(w.draw(s,c,W,H,1,m,fx,wv).tobytes())
        P.stdin.close(); P.wait(); os.replace(tmp,fn); return n,N/(time.time()-t0)
    except Exception: traceback.print_exc(); return n,-1
if __name__=='__main__':
    import multiprocessing as mp; from tl import shots
    os.makedirs(OUT,exist_ok=True); S=TL.get('shots') or [(a,a+round((b-a)*30*float(os.environ.get('MARG','1.08'))+2)/30,n) for a,b,n in shots(TL)]; A=sorted(S,key=lambda s:-(s[1]-s[0])); L=[]; load=[0]*NS
    for s in A: i=load.index(min(load)); load[i]+=s[1]-s[0]; L+=[s] if i==SHD else []
    if ONLY: L=[s for s in A if s[2] in ONLY]
    t0=time.time(); print(len(L),'shots',round(sum(b-a for a,b,_ in L)*30),'frames',flush=True)
    for a in L:
        c=f"{OUT}/.{a[2]}"
        if os.path.exists(f"{OUT}/{a[2]}.mp4"): continue
        try: os.mkdir(c)
        except FileExistsError: continue
        n,v=job(a); os.rmdir(c); import resource; r=int(open('/proc/self/statm').read().split()[1])*4096/1e9; print(n,'%.2f fps'%v,round(time.time()-t0),'%.1f GB, top %.1f'%(r,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
        if r>2.2: sys.exit(3)
