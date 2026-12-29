# the face of the sheet as paint: hair taken off, the free side fills the hidden side. 40 dots a cm, x -16..16, z 136..168 (first line on top)
import numpy as np,cv2
from PIL import Image,ImageDraw
D=40;W=32*D;K=15.1
im=Image.open('/home/user/characters4kalyeah/sheets/C4 Jopay.jpg').convert('RGB')
def crop():
    cx,cy=547,570+(156.3-152)*K;h=16*K;return np.asarray(im.transform((W,W),Image.AFFINE,(2*h/W,0,cx-h,0,2*h/W,cy-h),3)).astype(np.float32)
px=lambda x,y:((x-547)/K*D+W/2,(y-570-(156.3-152)*K)/K*D+W/2)
def poly(P,blur=0):
    m=Image.new('L',(W,W),0);ImageDraw.Draw(m).polygon([px(*p) for p in P],fill=255);m=np.asarray(m).astype(np.float32)/255;return cv2.GaussianBlur(m,(0,0),blur) if blur else m
C=crop()
# skin that the hair leaves free on each side (sheet dots)
R_free=poly([(547,590),(547,548),(560,520),(585,486),(600,468),(640,452),(665,430),(680,400),(684,330),(697,400),(712,445),(738,474),(748,505),(747,620),(737,690),(700,735),(547,735)])
L_free=poly([(547,590),(547,548),(520,545),(500,556),(492,574),(460,582),(400,584),(372,576),(357,590),(354,640),(364,680),(392,735),(547,735)])
low=poly([(352,600),(355,650),(368,690),(400,730),(445,765),(490,788),(548,799),(605,788),(650,762),(690,730),(722,690),(738,650),(741,600)])
F=np.clip(np.maximum(np.maximum(R_free,L_free),low),0,1)
M=C[:,::-1];Fm=R_free[:,::-1]          # her free left side as a mirror for the right one
up=np.clip(((570-(np.arange(W)-W/2)*0)-570),0,1)
z=168-(np.arange(W)+.5)/D;x=(np.arange(W)+.5)/D-16;X,Z=np.meshgrid(x,z);sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
# the right eye with brow, temple and upper cheek comes from the mirror, softly over the bridge of the nose
wm=sm((-X-1.0)/1.6)*sm((Z-154.6)/1.6)
lum=lambda a:a.mean(2)
# equal tone at the seam
b=cv2.GaussianBlur(M-C,(0,0),1)*0
A=C*(1-wm[...,None])+(M+b)*wm[...,None];Fa=np.where(wm>.5,Fm,F)
hole=(Fa<.5).astype(np.uint8);hole=cv2.dilate(hole,np.ones((9,9),np.uint8))
small=cv2.resize(A,(W//4,W//4),interpolation=cv2.INTER_AREA);hs=(cv2.resize(hole*255,(W//4,W//4),interpolation=cv2.INTER_AREA)>8).astype(np.uint8)
# fill: smooth spread of the skin around
v=small.copy();w=(1-hs).astype(np.float32);acc=np.zeros_like(v);wa=np.zeros_like(w)
for s in(3,6,12,24,48,90):
    g=cv2.GaussianBlur(v*w[...,None],(0,0),s);gw=cv2.GaussianBlur(w,(0,0),s);k=10.**(-np.log2(s));acc+=k*g;wa+=k*gw
fill=cv2.resize(cv2.GaussianBlur(acc/np.maximum(wa,1e-9)[...,None],(0,0),3),(W,W),interpolation=cv2.INTER_CUBIC)
h=cv2.GaussianBlur(hole.astype(np.float32),(0,0),5);h=np.clip(np.maximum(h*2-.0,0),0,1)[...,None]
A=A*(1-h)+fill*h
# take the painted light off: the slow change of tone goes back to one skin, lips, lids, brows and nose stay
SK=np.array([170,121,75.],np.float32);l=A.mean(2);fe=np.clip((np.maximum(118-l,0)/14),0,1).astype(np.float32)      # brows, lashes, mouth line, nostrils
eyeb=np.zeros((W,W),np.float32)
for s_ in(1,-1):eyeb=np.maximum(eyeb,((X-s_*7.2)**2/4.6**2+(Z-158.0)**2/2.4**2<1).astype(np.float32))
use=(1-cv2.GaussianBlur(cv2.dilate(np.maximum(fe,eyeb),np.ones((15,15),np.uint8)),(0,0),3))*(1-cv2.GaussianBlur(hole.astype(np.float32),(0,0),6))
ho=np.interp(Z,[140.7,141.4,142.4,143.7,145,146.4,147.7,149,151.7,157],[0,3.9,5.7,7.65,9.4,10.65,11.6,12.2,13,13.2]);use*=np.clip((ho-.5-np.abs(X))/.6,0,1).astype(np.float32);use=np.maximum(use,0)+1e-4*(np.abs(X)<10)*(1-hole)
def nb_(a,s):return cv2.GaussianBlur(a*use[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(use,(0,0),s),1e-6)[...,None]
lo=nb_(A,1.1*D);tg_=SK*(1-.0)+0*lo;keep=.14      # how much of the slow change stays
nose=np.exp(-((X/3.6)**2+((Z-152.6)/2.6)**2))[...,None].astype(np.float32);keep=keep+.35*nose
A=A/np.maximum(lo,20)*(tg_*(1-keep)+lo*keep)
A=np.clip(A,0,255);np.save('ho.npy',0)
np.save('facepic.npy',A.astype(np.float32));Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save('facepic.png')
