from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
im=Image.open('cov.png').convert('RGB'); im=ImageEnhance.Brightness(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(1.22); im=ImageEnhance.Contrast(im).enhance(1.05)
W,H=im.size; import os; FP='../px/fonts/Anton-Regular.ttf'; F=lambda s: ImageFont.truetype(FP if os.path.exists(FP) else '/home/claude/voxel-alarm/px/fonts/Anton-Regular.ttf',s)
g=Image.new('L',(1,H)); [g.putpixel((0,y),int(150*max(0,1-y/900)**.8)) for y in range(H)]; im.paste((16,6,24),(0,0,W,H),g.resize((W,H)))
def txt(s,cy,size,fill,st=10):
    global im
    f=F(size); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); d.text((W/2+6,cy+12),s,font=f,fill=(0,0,0,170),anchor='mm',stroke_width=st+4,stroke_fill=(0,0,0,170)); L=L.filter(ImageFilter.GaussianBlur(9)); d=ImageDraw.Draw(L); d.text((W/2,cy),s,font=f,fill=fill,anchor='mm',stroke_width=st,stroke_fill=(18,8,26)); im.paste(L,(0,0),L)
txt('GTA 6',500,280,(255,255,255)); txt('WORST DISGUISE EVER',706,112,(255,122,180),8)
im.save('PX_cover.jpg',quality=95); im.resize((540,960),3).save('cov_m.png')
