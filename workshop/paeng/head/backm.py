# head from behind: the back view of the sheet and the model in one scale, overlay of outline and hair. python3 backm.py out.png
import sys,numpy as np,sil2
from PIL import Image,ImageDraw
from scipy import ndimage as nd
sil2.LIT=0;im,pid=sil2.ren('back');K=36.3
S=Image.open('/home/user/characters4kalyeah/sheets/C6 Paeng.jpg').convert('RGB');a=np.asarray(S.crop((2120,85,2500,430))).astype(float);A=nd.gaussian_filter(a,(1,1,0));m=((A.max(2)-A.min(2))/A.max(2)>.16)|(A.mean(2)<140);m=nd.binary_fill_holes(nd.binary_opening(m,iterations=2))
top=np.where(m.any(1))[0].min();h=m[top:top+130];w=max(np.ptp(np.where(r)[0]) for r in h[60:130]);xc=np.mean([np.mean(np.where(r)[0]) for r in h[50:120] if r.any()])
b=np.isin(pid,[1,2]);bt=np.where(b.any(1))[0].min() if b[0].any()==0 else 0
topz=171.1;hw=lambda z:np.ptp(np.where(b[int(750-(z-147)*K)])[0])/K
k=.932*2*15.2/np.median(np.sort([np.ptp(np.where(r)[0]) for r in h[30:78]])[-14:]);print('cm per dot',k,'top row',top)
print('ear top and hair end are compared by eye')
N=1500;q=S.crop((0,0,1,1));f=k*K;cx=2120+xc;cy=85+top+(topz-147)/k;R=N/2/f;sh=S.crop((round(cx-R),round(cy-R),round(cx+R),round(cy+R))).resize((N,N),Image.LANCZOS);sh=np.asarray(sh).astype(float)
G=nd.gaussian_filter(sh,(3,3,0));ms=((G.max(2)-G.min(2))/G.max(2)>.16)|(G.mean(2)<140);ms=nd.binary_fill_holes(nd.binary_opening(ms,iterations=4))
z=147-(np.arange(N)-750)/K
for zz in np.arange(167,133,-3):r=int(750-(zz-147)*K);p=np.where(ms[r])[0];g=np.where(np.isin(pid,[1,2])[r])[0];print(f'{zz:.0f} sheet {(p.min()-750)/K:.1f} {(p.max()-750)/K:.1f} model {(g.min()-750)/K:.1f} {(g.max()-750)/K:.1f}')
o=Image.new('RGB',(2250,750));o.paste(Image.fromarray(sh.astype(np.uint8)).resize((750,750)),(0,0));o.paste(Image.fromarray(im).resize((750,750)),(750,0));l=lambda c:nd.gaussian_filter(c.astype(float)@[.3,.6,.1],6)
t=np.repeat(sh.mean(2)[...,None]*.5+120,3,2);B=np.isin(pid,[1,2]);w_=(z>134)[:,None];t[ms&~B&w_]=(230,40,35);t[B&~ms&w_]=(35,80,235);o.paste(Image.fromarray(np.clip(t,0,255).astype(np.uint8)).resize((750,750)),(1500,0));o.save(sys.argv[1])
