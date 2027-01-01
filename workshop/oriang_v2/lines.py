"""the form lines of the head mesh drawn over the sheet, close up: rings of the lids, the lips, the outline of the face. Green form, no paint. python3 lines.py"""
import numpy as np
from PIL import Image,ImageDraw
K=19.8;Z=90;S=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')
h=np.load('headj.npz',allow_pickle=True);V,F,tg,row=h['V'],h['F'],h['tag'],h['row']
def crop(x0,x1,z0,z1,col):
    w,hh=int((x1-x0)*Z),int((z1-z0)*Z);im=S.transform((w,hh),0,(K/Z,0,542.5+x0*K,0,K/Z,537+(132.75-z1)*K),3);d=ImageDraw.Draw(im);p=lambda q:((q[0]-x0)*Z,(z1-q[2])*Z)
    for x in range(int(np.ceil(x0)),int(x1)+1):d.line([((x-x0)*Z,0),((x-x0)*Z,hh)],fill=(150,150,150));d.text(((x-x0)*Z+2,2),str(x),fill=(255,255,0))
    for z in range(int(np.ceil(z0)),int(z1)+1):d.line([(0,(z1-z)*Z),(w,(z1-z)*Z)],fill=(150,150,150));d.text((2,(z1-z)*Z),str(z),fill=(255,255,0))
    for f in F:
        q=[i for i in f if i>=0]
        for a,b in zip(q,q[1:]+q[:1]):
            if tg[a]==tg[b] and row[a]==row[b] and (tg[a],row[a]) in col and max(V[a][1],V[b][1])<-5:d.line([p(V[a]),p(V[b])],fill=col[(tg[a],row[a])],width=2)
    return im
C={};[C.update({('eye'+q,1):(80,160,255),('eye'+q,2):(0,255,255),('eye'+q,3):(0,255,0),('eye'+q,4):(255,0,255)}) for q in 'lr'];C.update({('mouth',1):(0,255,255),('mouth',2):(80,160,255),('mouth',3):(0,255,0)})
a=crop(-9.5,-1.5,130,136,C);b=crop(1.5,9.5,130,136,C);c=crop(-6,6.5,121.5,126.5,C);c=c.resize((1440,int(c.height*1440/c.width)))
o=Image.new('RGB',(1440,a.height+c.height));o.paste(a,(0,0));o.paste(b,(720,0));o.paste(c,(0,a.height));o.save('t/lines.png')
