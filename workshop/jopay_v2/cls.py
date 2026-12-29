"""which part of the original upper piece is skin and which is shirt, read from its own colors -> cls.npz: s (1 shirt) per point of OV, neck line"""
import numpy as np;from PIL import Image
from fitj import *
from collections import Counter
I=np.array(Image.open('old/site/a.png').convert('RGB')).astype(float)/255;h,w=I.shape[:2];uv=Z['uv0'][Z['T0']]
def tex(u):x=np.clip((u[...,0]%1)*w,0,w-1).astype(int);a=np.clip((u[...,1]%1)*h,0,h-1).astype(int);b=np.clip((1-u[...,1]%1)*h,0,h-1).astype(int);return I[a,x],I[b,x]
k=np.where((COMP==0)&(OV[OT].mean(1)[:,2]<140)&(OV[OT].mean(1)[:,2]>75))[0]
B_=np.array([[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[1/3]*3]);c=np.einsum('bi,kij->kbj',B_,uv[k]);t0,t1=tex(c)
pur=lambda t:((t[...,2]>t[...,0]*1.02)&(t[...,2]>t[...,1]*1.35)).mean(1);p0,p1=pur(t0),pur(t1);print(p0.mean(),p1.mean());p=p0 if p0.mean()>p1.mean() else p1
s=np.zeros(len(OV));n=np.zeros(len(OV));[np.add.at(s,OT[k][:,i],p) for i in range(3)];[np.add.at(n,OT[k][:,i],1) for i in range(3)];s=s/np.maximum(n,1)
np.savez('cls.npz',s=s,n=n,fk=k,fp=p)
P=OV[OT[k]].mean(1);q=P[(P[:,2]>112)]
E=Counter();fs={}
for f,pp in zip(OT[k],p):
    for a,b in zip(f,np.roll(f,-1)):fs.setdefault(tuple(sorted((a,b))),[]).append(pp)
bd=np.array([(OV[a]+OV[b])/2 for (a,b),v in fs.items() if len(v)==2 and (v[0]>.5)!=(v[1]>.5) and (OV[a]+OV[b])[2]/2>117]);an=np.degrees(np.arctan2(bd[:,0],-(bd[:,1]-3)));
for a in range(-180,180,15):
    m=(an>=a)&(an<a+15);print(a,m.sum(),np.median(bd[m],0).round(1) if m.any() else '')
