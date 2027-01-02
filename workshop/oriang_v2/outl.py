"""outline of the hair, half widths in cm for each height: sheet (portrait, back figure) and model (front, back). python3 outl.py"""
import numpy as np,sys
from PIL import Image
K=19.8;SX,SZ=542.5,132.75;SY=537.
S=np.asarray(Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')).astype(float)
def mask(a):
    b=a.max(2)-a.min(2);return (a.mean(2)<135)|((b>48)&(a.mean(2)<205))
from scipy import ndimage as nd
def big(m):l,k=nd.label(m);return l==1+np.argmax(nd.sum(m,l,range(1,k+1)))
def wid(m,x0,k,z2y,zs):
    o=[]
    for z in zs:
        r=m[int(round(z2y(z)))];x=np.where(r)[0];o.append(((x0-x[0])/k,(x[-1]-x0)/k) if len(x) else (0,0))
    return np.array(o)
zs=np.arange(151,117,-1.)
P=S[:900,100:980];a=wid(big(mask(P)),SX-100,K,lambda z:SY+(SZ-z)*K,zs)
top=np.where(big(mask(P))[:, :].any(1))[0][0];print('top of sheet',SZ-(top-SY)/K)
def pic(f):m=np.asarray(Image.open(f).convert('RGB')).astype(int);return big(np.abs(m-m[3,3]).sum(2)>24)
# pictures 1280 dots, 42 cm, middle at z 132
k=1280/42.;f0=pic('t/f0.png');b=wid(f0,640,k,lambda z:640-(z-132)*k,zs);print('top of model',132+(640-np.where(f0.any(1))[0][0])/k)
f9=pic('t/f9.png');s=wid(f9,640,k,lambda z:640-(z-132)*k,zs)
print('z     sheet R L   model R L   side front back');[print(int(z),a[i].round(1),b[i].round(1),(-s[i][0]).round(1),s[i][1].round(1)) for i,z in enumerate(zs)]
