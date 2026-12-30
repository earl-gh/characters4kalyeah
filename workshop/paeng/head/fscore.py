# every part of the face as a silhouette, sheet against model, same cutter. python3 fscore.py out.png   green both, red only sheet, blue only model
import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
import sil2;sil2.LIT=0
im,pid=sil2.ren();sh=sil2.sheet();K=36.3
def X(x):return int(750+x*K)
def Z(z):return int(750-(z-147)*K)
W={'brow R':(-11.6,-2.4,150.6,156.2),'brow L':(2.4,11.8,151.2,156.6),'eye R':(-10.2,-2.6,146.4,150.9),'eye L':(2.6,10.2,146.4,150.9),'mouth':(-6.6,6.6,134.0,142.0),'teeth':(-5.6,5.6,135.8,140.4),'nose':(-4.2,4.2,141.2,146.2)}
def big(m,n=1):
    l,k=nd.label(m)
    if k==0:return m
    s=nd.sum(m,l,range(1,k+1));return np.isin(l,1+np.argsort(s)[::-1][:n])
def cut(a,n,w):
    a=nd.gaussian_filter(a.astype(float),(2,2,0));x0,x1,z0,z1=w;s=np.s_[Z(z1):Z(z0),X(x0):X(x1)];a=a[s];lum=a@[.3,.6,.1];sat=(a.max(2)-a.min(2))/np.maximum(a.max(2),1);base=np.percentile(lum,72);r=lum/base;red=a[...,0]/np.maximum(a[...,1],1)
    if n[:4]=='brow':return nd.binary_fill_holes(big(nd.binary_opening(r<.70,iterations=2)))
    if n[:3]=='eye':
        m=(r<.62)|(sat<.36);return nd.binary_opening(nd.binary_fill_holes(big(nd.binary_closing(m,iterations=5))),iterations=5)
    if n=='teeth':
        return nd.binary_opening((sat<.42)&(lum>105),iterations=2)
    if n=='mouth':
        rb=np.median(red);m=(red>rb*1.13)|(r<.55)|((sat<.42)&(lum>105));return nd.binary_opening(nd.binary_fill_holes(big(nd.binary_closing(m,iterations=5))),iterations=6)
    return nd.binary_opening(big(r<.60,2),iterations=2)
tot=[];tiles=[]
for n,w in W.items():
    a,b=cut(sh,n,w),cut(im,n,w);iou=(a&b).sum()/max((a|b).sum(),1);f=lambda m:(lambda q:(q[:,1].min()/K+w[0],q[:,1].max()/K+w[0],w[3]-q[:,0].max()/K,w[3]-q[:,0].min()/K) if len(q) else (0,)*4)(np.argwhere(m));A,B=f(a),f(b)
    print(f'{n:8} overlap {iou:.2f}  sheet x {A[0]:.2f} {A[1]:.2f} z {A[2]:.2f} {A[3]:.2f} | model x {B[0]:.2f} {B[1]:.2f} z {B[2]:.2f} {B[3]:.2f} | area {b.sum()/max(a.sum(),1):.2f}');tot.append(iou)
    t=np.full(a.shape+(3,),235,np.uint8);t[a&b]=(90,180,90);t[a&~b]=(220,60,50);t[b&~a]=(60,90,220);g=[Image.fromarray(q[Z(w[3]):Z(w[2]),X(w[0]):X(w[1])]) for q in(sh,im)]+[Image.fromarray(t)];tiles.append([q.resize((int(q.width*150/q.height),150)) for q in g])
print('mean',np.mean(tot).round(3))
o=Image.new('RGB',(1500,800),(120,)*3);x=y=0
for t in tiles:
    ww=sum(q.width for q in t)
    if x+ww>1500:x=0;y+=155
    for q in t:o.paste(q,(x,y));x+=q.width
    x+=10
o.save(sys.argv[1])
