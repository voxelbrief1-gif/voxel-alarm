import subprocess,numpy as np,sys
f=sys.argv[1];W,H=240,135
p=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,H,W).astype(np.float32);n=len(a);fps=float(sys.argv[2])
d1=np.abs(a[1:]-a[:-1]).reshape(n-1,-1).mean(1);d2=np.abs(a[2:]-a[:-2]).reshape(n-2,-1).mean(1)
print('frames',n)
print('one-frame glitches',[(round(i/fps,2),round(float(d1[i-1]),1),round(float(d2[i-1]),1)) for i in range(1,n-1) if d1[i-1]>2 and d1[i]>2 and d2[i-1]<.45*min(d1[i-1],d1[i])])
cut=[i for i in range(1,n) if d1[i-1]>9];print('cuts',len(cut),[round(i/fps,2) for i in cut])
fz=0
for i in range(n-1):
    if d1[i]<.02: fz+=1
    else:
        if fz>fps*.7: print('frozen',round((i-fz)/fps,2),round(fz/fps,2))
        fz=0
m=a.reshape(n,-1).mean(1);print('dark',[round(i/fps,1) for i in range(0,n,6) if m[i]<6])
