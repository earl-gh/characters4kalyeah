"""a part of the sheet with a ruler in cm of the model. python3 cmgrid.py f|b|g out.png : portrait, back figure, front figure"""
import sys
from PIL import Image,ImageDraw,ImageFont
k,o=sys.argv[1:3];a=Image.open('__HEROES__/sheets/C4 Jopay.jpg').convert('RGB')
u,v,s=dict(f=(545.,543.,16.83),b=(2308.,284.,8.13),g=(1428.,284.,8.13))[k];sg=-1 if k=='b' else 1;x0,x1,z0,z1=(-25,25,112,169);Z=30
if len(sys.argv)>3:x0,x1,z0,z1,Z=map(float,sys.argv[3:8])
W,H=int((x1-x0)*Z),int((z1-z0)*Z);f=s/Z;im=a.transform((W,H),Image.AFFINE,(f,0,u+x0*s,0,f,v+(142.3-z1)*s),Image.BICUBIC).point(lambda q:min(255,int((q/255)**.62*255)));d=ImageDraw.Draw(im);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
import math
for i in range(math.ceil(x0),int(x1)+1):
    if i%5==0 or Z>=60:d.line([((i-x0)*Z,0),((i-x0)*Z,H)],fill=(0,200,255) if i%5==0 else (0,90,110));i%5==0 and d.text(((i-x0)*Z+2,2),str(i*sg),fill=(255,240,0),font=ft)
for i in range(math.ceil(z0),int(z1)+1):
    if i%5==0 or Z>=60:d.line([(0,(z1-i)*Z),(W,(z1-i)*Z)],fill=(0,200,255) if i%5==0 else (0,90,110));i%5==0 and d.text((2,(z1-i)*Z+1),str(i),fill=(255,240,0),font=ft)
im.save(o)
