import sys,random
from anim import *; from cars import *
s=reset(1080,1920,32,.6)
m=texmat('kitchen_wood',1.6,.8); box((3,3,.04),(0,0,-.02),m,.004)
world('brown_photostudio_02_2k.hdr',.5,0,(1,.85,.8),'blinds_tm.jpg',.8,(.9,.6,1.0),.8)
area((-.35,-.45,.6),(0,0,.03),.35,14,(1,.72,.45)); area((.5,.4,.45),(0,0,.05),.25,12,(1,.25,.6)); area((-.6,.35,.4),(0,0,.05),.25,8,(.2,.6,1))
a=Car('red'); a.place(1,(0,-.10),.5,steer=.3); c=Car('cop',1); c.place(1,(-.07,.08),.35); c.em(1,3,1,1); c=Car('cop',2); c.place(1,(.09,.12),.1); c.em(1,3,1,1)
g=Car('red'); g.place(1,(.0,.27),.4); glaze(g); donut((.13,-.06,.012),.034,1); donut((-.10,-.13,.030),.034,2,(1.2,0,.6))
camera((-.10,-.52,.30),(0,.03,.02),50,8); render('/home/user/kt/t_car.png')
