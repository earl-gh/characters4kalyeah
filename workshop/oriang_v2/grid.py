"""sheet window with a cm ruler: grid.py out x0 x1 z0 z1 dots [step]"""
import sys;from ovl import *;from PIL import ImageDraw,ImageFont
o=sys.argv[1];x0,x1,z0,z1,d=map(float,sys.argv[2:7]);st=float(sys.argv[7]) if len(sys.argv)>7 else .5;w,h=int((x1-x0)*d),int((z1-z0)*d)
im=Image.open(SH).convert('RGB').transform((w,h),0,(K/d,0,SX+x0*K,0,K/d,SY+(SZ-z1)*K),3);D=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15);import numpy as np
for x in np.arange(np.ceil(x0/st)*st,x1,st):D.line([((x-x0)*d,0),((x-x0)*d,h)],fill=(0,255,255) if abs(x%1)<.01 else (0,120,140));D.text(((x-x0)*d+2,2),f'{x:g}',fill=(255,255,0),font=f)
for z in np.arange(np.ceil(z0/st)*st,z1,st):D.line([(0,(z1-z)*d),(w,(z1-z)*d)],fill=(0,255,255) if abs(z%1)<.01 else (0,120,140));D.text((2,(z1-z)*d+1),f'{z:g}',fill=(255,255,0),font=f)
im.save(o)
