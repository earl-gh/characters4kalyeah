# ids of points in a window, front view: lab.py npz x0 x1 z0 z1 scale out [ymax]
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
Z=np.load(sys.argv[1]);V,F=Z['V'],Z['F'];x0,x1,z0,z1,k=map(float,sys.argv[2:7]);ym=float(sys.argv[8]) if len(sys.argv)>8 else 0
im=Image.new('RGB',(int((x1-x0)*k),int((z1-z0)*k)),'white');d=ImageDraw.Draw(im);f_=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13);p=lambda v:((v[1]-x0)*k,(z1-v[2])*k)
o=[]
for f in F:
    g=[x for x in f if x>=0];P=V[g];c=P.mean(0)
    if x0<c[1]<x1 and z0<c[2]<z1 and c[0]>ym:o.append((-c[0],g))
for y,g in sorted(o,reverse=True):
    P=V[g];n=np.cross(P[1]-P[0],P[2]-P[0]);n/=np.linalg.norm(n)+1e-9;s=int(255-70*(1-abs(n[0])));d.polygon([p(v) for v in P],fill=(s,s,255) if n[0]>0 else (255,s-60,s-60),outline=(60,60,60))
    for i in g:d.text(p(V[i]),str(i),font=f_,fill=(170,0,0))
im.save(sys.argv[7])
