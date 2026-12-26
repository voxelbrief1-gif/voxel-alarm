import numpy as np,glob,lzma,pickle,os,io
O={}
for f in sorted(glob.glob('mesh/*.npz')):
    z=np.load(f); d={}
    for k in z.files:
        a=z[k]
        if a.dtype.kind=='f' and a.size>300:
            lo,hi=a.min((0,)+tuple(range(1,a.ndim-1))) if a.ndim>1 else a.min(),a.max((0,)+tuple(range(1,a.ndim-1))) if a.ndim>1 else a.max(); b=np.uint8 if k in('N','C','A') and k!='N' else np.uint16; m=255 if b is np.uint8 else 65535
            q=np.round((a-lo)/np.maximum(hi-lo,1e-9)*m).astype(b); d[k]=('q',q,np.asarray(lo),np.asarray(hi),m,str(a.dtype))
        else: d[k]=('r',a)
    O[os.path.basename(f)]=d
b=pickle.dumps(O); print(len(b)/1e6); c=lzma.compress(b,preset=6); open('mesh.xz','wb').write(c); print(len(c)/1e6)
