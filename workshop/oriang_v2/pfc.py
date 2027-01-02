"""side silhouettes of all heroes side by side, same scale eye to chin, face forward line through the brow. python3 pfc.py"""
from ceph import *
from PIL import Image,ImageDraw
N=list(S);im=Image.new('RGB',(330*len(N),760),(235,235,238));g=ImageDraw.Draw(im)
for k,n in enumerate(N):
    v,t,ez,zz,y,nt,me,e=marks(n);h=ez-me;q=(zz-me)/h;m=(q>-.0)&(q<1.75);b=y[np.argmin(abs(q-1.22))]
    P=[(330*k+110+(a-b)/h*380,720-c*400) for a,c in zip(y[m],q[m])];g.polygon(P+[(330*k+320,P[-1][1]),(330*k+320,P[0][1])],fill=(200,140,100));g.line([(330*k+110,0),(330*k+110,760)],fill=(60,90,200));g.text((330*k+10,10),n,fill=(0,0,0))
im.save('t/pfc.png')
