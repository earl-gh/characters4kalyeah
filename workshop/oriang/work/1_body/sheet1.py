from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
a=Image.open('f_s1.png').convert('RGB');o=Image.new('RGB',(1950,1500),(154,154,154));d=ImageDraw.Draw(o)
P=lambda n,k:Image.open('f_%s.png'%n).convert('RGB').crop((800*k,0,800*k+800,800))
for i,k in enumerate((2,1,0)):o.paste(P('s1',k).resize((650,650),1),(650*i,80));d.text((650*i+20,90),('Side','Three quarter','Front')[i],(30,30,30),F(30))
d.text((20,20),'Oriang, new gray head',(20,20,20),F(42))
# side view beside the others: face only, from under the hair to the chin
d.text((20,770),'Side view of the face beside the others (cut at the hair)',(20,20,20),F(36))
for i,(n,t) in enumerate([('h0','Oriang before'),('s1','Oriang now'),('o_nar','Narda'),('o_jum','Jumong'),('o_ing','Inggo')]):
    import json,base64,numpy as np
    L={'h0':20,'s1':35,'o_nar':95,'o_jum':0,'o_ing':0}
    p=np.asarray(P(n,2)).astype(int);bg=(abs(p-p[2,2]).max(2)>9);bg[:300]=0;bg[640:]=0;x0=np.where(bg.any(0))[0][0];x=max(x0-25,0);im=Image.new('RGB',(500,500),tuple(int(q) for q in p[2,2]));im.paste(P(n,2).crop((x,265,x+500,765)),(0,0));c=im.resize((380,380),1);o.paste(c,(8+388*i,870));d.text((20+388*i,825),t,(20,20,20),F(28))
o=o.crop((0,0,1950,1270));o.save('Oriang_gray_head.png')
