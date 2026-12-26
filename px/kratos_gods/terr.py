import math,urllib.request,io,numpy as np,os; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
Z=9; LON=(19.3,28.4); LAT=(34.7,41.9)
X=lambda l:(l+180)/360*2**Z; Y=lambda a:(1-math.log(math.tan(math.radians(a))+1/math.cos(math.radians(a)))/math.pi)/2*2**Z
x0,x1,y0,y1=X(LON[0]),X(LON[1]),Y(LAT[1]),Y(LAT[0]); print(x0,x1,y0,y1)
def g(p):
    x,y=p; f=f'terr/{Z}_{x}_{y}.png'
    if not os.path.exists(f): open(f,'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=60).read())
    a=np.asarray(Image.open(f).convert('RGB')).astype('f4'); return p,a[...,0]*256+a[...,1]+a[...,2]/256-32768
xs=range(int(x0),int(x1)+1); ys=range(int(y0),int(y1)+1)
M=np.zeros((len(ys)*256,len(xs)*256),'f4')
with ThreadPoolExecutor(16) as e:
    for (x,y),a in e.map(g,[(x,y) for x in xs for y in ys]): M[(y-ys[0])*256:(y-ys[0]+1)*256,(x-xs[0])*256:(x-xs[0]+1)*256]=a
c=M[int((y0-ys[0])*256):int((y1-ys[0])*256),int((x0-xs[0])*256):int((x1-xs[0])*256)]; np.save('dem.npy',c); print(c.shape,c.min(),c.max(),(c>0).mean())
v=np.clip(c/2500,0,1)**.6*200+40; v[c<=0]=0; Image.fromarray(v.astype('u1')).resize((c.shape[1]//2,c.shape[0]//2)).save('dem.png')
