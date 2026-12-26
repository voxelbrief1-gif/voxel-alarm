import sys
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
w,src,out,font=sys.argv[1:5]; im=Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS); im=ImageEnhance.Brightness(im).enhance(1.14); im=ImageEnhance.Color(im).enhance(1.22); im=ImageEnhance.Contrast(im).enhance(1.06); W,H=im.size
g=Image.new('L',(1,H)); [g.putpixel((0,y),int(190*max(0,1-y/860)**.75)) for y in range(H)]; im.paste((12,7,10) if w=='er' else (14,8,44),(0,0,W,H),g.resize((W,H)))
def txt(s,cy,width,fill,st=11):
    global im
    size=300
    while True:
        f=ImageFont.truetype(font,size)
        if f.getlength(s)<=width: break
        size-=4
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); d.text((W/2+6,cy+12),s,font=f,fill=(0,0,0,190),anchor='mm',stroke_width=st+5,stroke_fill=(0,0,0,190)); L=L.filter(ImageFilter.GaussianBlur(10)); d=ImageDraw.Draw(L); d.text((W/2,cy),s,font=f,fill=fill,anchor='mm',stroke_width=st,stroke_fill=(16,8,14)); im.paste(L,(0,0),L)
if w=='er': txt('ELDEN RING',500,900,(255,255,255)); txt('99 DEATHS TO A TOASTER',700,860,(255,190,64),8)
else: txt('FORTNITE',500,900,(255,255,255)); txt('SHOT ONCE. BUILT THIS.',715,860,(255,214,60),8)
im.save(out,quality=95)
