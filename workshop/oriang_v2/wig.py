"""why does hair look like a wig: numbers. python3 wig.py
gap   how far the outside of the hair stands off the skull, by height and way
rim   the lower edge of the fringe seen from the front: number of tips, how deep the notches, share of forehead that looks through"""
import pickle,sys,numpy as np
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
from scipy.signal import find_peaks
hd=pickle.load(open('hd.pkl','rb'));lo=pickle.load(open('ha_lo.pkl','rb'));hi=pickle.load(open('ha_hi.pkl','rb'));q=np.load('ha_q.npz',allow_pickle=True);print(q.files,[q[k].shape for k in q.files][:6])
net=(q['V'],q['F']) if 'V' in q.files else None
def front(V,F,K=20,x=12,z0=128,z1=152,ymax=-4):
    im=Image.new('L',(2*x*K,(z1-z0)*K));d=ImageDraw.Draw(im);T=F[:,:3] if F.shape[1]==3 else np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
    c=V[T];c=c[c[...,1].min(1)<ymax]
    for t in c:d.polygon([((p[0]+x)*K,(z1-p[2])*K) for p in t],fill=255)
    return np.asarray(im)>0
def rim(m,K=20,x=12,z1=152,lo=-7.5,hi=7.5):
    c=np.arange(int((lo+x)*K),int((hi+x)*K));e=np.array([z1-(np.where(m[:,i])[0].max() if m[:,i].any() else 0)/K for i in c]);p,_=find_peaks(-e,prominence=.25);n,_=find_peaks(e,prominence=.25);return e,len(p),(e.max()-e.min()),np.abs(np.diff(e)).sum()/(hi-lo)
S=np.asarray(Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')).astype(float)
for n,(V,F) in dict(hi=hi,lo=lo,**({'net':net} if net else {})).items():
    V=np.asarray(V);F=np.asarray(F);m=front(V,F);e,a,b,l=rim(m);print(n,len(V),'tips',a,'notch depth',round(b,1),'edge length per cm',round(l,2));Image.fromarray((m*255).astype(np.uint8)).save(f't/rim_{n}.png')
K=19.8;c=np.array([[S[int(537+(132.75-z)*K),int(542.5+X*K)] for X in np.arange(-9,9,.05)] for z in np.arange(150,134,-.05)]);r,g,b=c[...,0],c[...,1],c[...,2];skin=(r>125)&(g>75)&(r>b*1.3)&(g/r>.58);Image.fromarray((~skin*255).astype(np.uint8)).save('t/rim_sheet.png')
print('forehead to be seen over z 136.5, cm2: sheet',round(skin[:270].sum()*.0025,1),{n:round((~front(np.asarray(V),np.asarray(F))[40:310,60:420]).sum()/400,1) for n,(V,F) in dict(hi=hi,lo=lo,net=net).items()})
t=cKDTree(hd);V=np.asarray(hi[0])
print('hair outside to skull (outermost by direction)');C=np.array([0,-2,134.])
for el in(0,20,40,60,80):
    o=[]
    for az in range(0,360,30):
        d=np.array([np.sin(np.radians(az))*np.cos(np.radians(el)),-np.cos(np.radians(az))*np.cos(np.radians(el)),np.sin(np.radians(el))]);f=lambda P:(lambda r,k:r[k].max() if k.any() else np.nan)(np.linalg.norm(P-C,axis=1),((P-C)@d)/np.linalg.norm(P-C,axis=1)>.996);o.append(f(V)-f(hd))
    print('el',el,np.round(o,1))
