"""First picture for the user: sheet above, original below. board0.py work_folder out.jpg"""
import sys;from PIL import Image,ImageDraw,ImageFont
w,o=sys.argv[1:];sh=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB');k=sh.width/2576
f=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def cr(im,b,h):
    c=im.crop([round(x) for x in b]);return c.resize((round(c.width*h/c.height),h),3)
s=lambda *b:[x*k for x in b];A=Image.open(w+'/st_f.png').convert('RGB');B=Image.open(w+'/st_o.png').convert('RGB');M=Image.open(w+'/o_i.png').convert('RGB')
H=900;R1=[cr(sh,s(125,110,900,860),H)]+[cr(A,(1000*i+(60 if i!=1 else 120),0,1000*i+(940 if i!=1 else 900),800),H) for i in range(3)]
R2=[cr(sh,s(940,70,1730,1400),H),cr(sh,s(1775,70,2540,1400),H)]+[cr(B,(1000*i+(190 if i!=1 else 320),10,1000*i+(810 if i!=1 else 690),990),H) for i in(0,1,2)]+[cr(M,(170,90,570,740),H)]
W=max(sum(i.width+12 for i in r)-12 for r in(R1,R2));c=Image.new('RGB',(W,2*H+150),(32,34,38));d=ImageDraw.Draw(c)
for r,(R,y,T) in enumerate(((R1,66,['SHEET','ORIGINAL, front','side','back']),(R2,66+H+76,['SHEET, front','SHEET, back','ORIGINAL, front','side','back','in motion: legs come through the skirt']))):
    x=0
    for im,t in zip(R,T):c.paste(im,(x,y));d.text((x+12,y-48),t,font=f(24 if len(t)>30 else 34),fill=(255,255,255));x+=im.width+12
c.save(o,quality=90);print(c.size)
