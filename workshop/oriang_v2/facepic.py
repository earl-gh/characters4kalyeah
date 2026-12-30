"""the face of the sheet as paint, seen straight from the front. 40 dots a cm, x -16..16, z 113..145. What hair hides is filled from the other side or from the skin around. The slow light of the painting is taken out"""
import numpy as np,cv2
from PIL import Image,ImageDraw
from ovl import sheet,CZ
W=1280;D=40.;C=np.asarray(sheet()).astype(np.float32)
z=CZ+16-(np.arange(W)+.5)/D;x=(np.arange(W)+.5)/D-16;X,Z=np.meshgrid(x,z);sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
OZ=np.array([119.0,119.15,119.5,120,121,122,123,124,125,126,127,128,129,131,133,135,140]);OX=np.array([0,2.,3.,4.1,5.7,6.9,7.9,8.65,9.15,9.6,9.9,10.05,10.15,10.2,10.1,9.9,9.6])
def poly(P):m=Image.new('L',(W,W),0);ImageDraw.Draw(m).polygon([((a+16)*D,(CZ+16-b)*D) for a,b in P],fill=255);return np.asarray(m)>0
free=poly([(-9.5,130),(-9.3,133.6),(-9.15,134.9),(-8.7,135.9),(-7.9,136.45),(-6.9,136.75),(-5.9,136.9),(-4.6,137.05),(-3.6,137.35),(-2.6,137.75),(-1.4,137.9),(-.6,137.25),(.2,137.5),(1.1,137.35),(2.4,138.3),(3.6,138.6),(4.5,137.7),(5.4,137.05),(6.6,136.85),(7.6,136.6),(8.4,136.0),(9.0,135.1),(9.3,133.6),(9.5,130),(9.5,127),(8.2,123.6),(5.8,121.3),(3.,119.8),(0,119.3),(-3,119.8),(-5.8,121.3),(-8.2,123.6),(-9.5,127)])
SK=np.array([176,120,76.],np.float32)
f=(cv2.erode(free.astype(np.uint8),np.ones((5,5),np.uint8))>0)
def spread(a,use):      # smooth fill of what is not used
    acc=np.zeros_like(a);w=np.zeros(use.shape,np.float32)
    for s in(4,8,16,32,64,120):k=10.**(-np.log2(s));acc+=k*G(a*use[...,None],s);w+=k*G(use,s)
    return acc/np.maximum(w,1e-9)[...,None]
l=C.mean(2);dark=(l<92)&f
det=np.zeros((W,W),bool)
for s in(1,-1):det|=((X*s-5.6)/3.7)**2+((Z-132.6)/2.2)**2<1;det|=(np.abs(X*s-5.4)<3.8)&(Z>134.6)
det|=((X-.05)/2.9)**2+((Z-128.0)/2.3)**2<1;det|=((X-.4)/5.6)**2+((Z-124.4)/2.0)**2<1
use=(f&~det).astype(np.float32);lo=spread(C,use);lo=G(lo,14)
keep=np.array([.22])
A=C/np.maximum(lo,20)*(SK*(1-keep)+lo*keep);h=G((~f).astype(np.float32),7)[...,None];h=np.clip(h*2-.15,0,1);A=A*(1-h)+(SK*(1-keep)+lo*keep)*h
A=np.clip(A,0,255);np.save('facepic.npy',A.astype(np.float32));Image.fromarray(A.astype(np.uint8)).save('t/facepic.png')
