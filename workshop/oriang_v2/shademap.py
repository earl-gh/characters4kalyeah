"""the light and shadow of the sheet on her face, as a map to multiply with: sheet / flat paint, soft, the same left and right. Writes shade.npy. python3 shademap.py"""
import numpy as np;from PIL import Image
from scipy import ndimage as nd
import headpaint as H
H.SHADE=None
S=np.asarray(Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')).astype(float);K=19.8;D=20      # dots a cm
xs=(np.arange(28*D)+.5)/D-14;zs=142-(np.arange(28*D)+.5)/D;X,Z=np.meshgrid(xs,zs)
s=np.stack([nd.map_coordinates(nd.gaussian_filter(S[...,c],1.),[537+(132.75-Z)*K,542.5+X*K],order=1) for c in range(3)],-1)
P=np.stack([X,0*X-14.,Z],-1);N=np.zeros_like(P);N[...,1]=-1;f=H.face(P,N);u=np.abs(X)
ho=np.interp(Z,H.OZ,H.OX);ok=(u<ho-.45)&(Z>119.9)&(Z<np.interp(u,[0,2,4,6,8.5,9.5],[137.2,136.8,136.6,136.2,134.8,133.]))
for ex in(5.3,-5.4):ok&=~(((X-ex)/3.1)**2+((Z-132.6)/1.35)**2<1)
for cx,cz in((5.0,125.5),(-4.5,125.0)):ok&=~(((X-cx)/1.9)**2+((Z-cz)/1.5)**2<1)      # the corners of the mouth stay plain skin
ok&=~((u<9.3)&(u>1.9)&(Z>134.8)&(Z<137))      # eyes, brows and hair tell nothing about the light
L=np.log(np.clip(s,8,255))-np.log(np.clip(f,8,255));g=lambda a,q:nd.gaussian_filter(a,q*D)
def soft(q):w=g(ok*1.,q);return np.stack([g(L[...,c]*ok,q)/np.maximum(w,1e-6) for c in range(3)],-1),w
a,wa=soft(.32);b,wb=soft(1.3);c,_=soft(4.);k=np.clip(wa*1.6-.3,0,1)[...,None];m=np.clip(wb*2.-.2,0,1)[...,None];R=a*k+(b*m+c*(1-m))*(1-k)
R=.5*(R+R[:,::-1]);R=np.stack([g(R[...,i],.12) for i in range(3)],-1);np.save('shade.npy',R.astype(np.float32))
for n,x,z in(('forehead',0,137),('nose ball',0,128.7),('nose side',1.9,128.3),('cheek',5.2,129.8),('cheek low',6.6,127.6),('rim',9.2,128),('above lip',1.5,126),('upper lip',1,124.7),('lower lip',0,123.5),('under lip',0,122.3),('chin',0,120.8),('jaw',5.5,122.6)):i,j=int((142-z)*D),int((x+14)*D);print(f'{n:10}',np.exp(R[i,j]).round(2))
Image.fromarray((np.exp(R)*200).clip(0,255).astype(np.uint8)).save('t/shade.png')
