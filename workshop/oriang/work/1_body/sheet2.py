from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s);bg=(154,154,154)
g=Image.open('g1.png').convert('RGB');o=Image.new('RGB',(2200,2560),bg);d=ImageDraw.Draw(o);T=lambda x,y,t,s=32:d.text((x,y),t,(20,20,20),F(s))
T(20,15,'Oriang, gray shape in a plain shirt and shorts',44)
for i,t in enumerate(('Front','Three quarter','Side','Back')):o.paste(g.crop((800*i+125,0,800*i+675,800)),(550*i,110));T(550*i+20,85,t)
T(20,930,'Beside the finished heroes, same size, front and side',40)
for r in(0,1):
    for i,(n,t) in enumerate((('b_g1','Oriang'),('b_w_nar','Narda'),('b_w_jum','Jumong'),('b_w_ing','Inggo'))):
        w=(320,220)[r];im=Image.open(n+'.png').convert('RGB').crop((800*r,0,800*r+800,800));h=(248,170)[r];im=im.crop((400-h,0,400+h,800)).resize((w,int(800*w/(2*h))),1);x=(10,1310)[r]+i*w;o.paste(im,(x,1025));T(x+10,985,t,26)
f=Image.open('f_s1.png').convert('RGB');T(20,1560,'Head close',40)
for i,t in enumerate(('Front','Three quarter','Side')):o.paste(f.crop((800*i,0,800*i+800,800)).resize((730,730),1),(733*i,1620));T(733*i+20,1625,t)
o.crop((0,0,2200,2360)).save('Oriang_gray_body.png')
