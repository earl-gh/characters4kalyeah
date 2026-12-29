"""Skin just inside a collar steps back a little, so the collar edge stays whole when the neck moves. python3 collarskin.py IN OUT"""
import sys
from wearlib import *
from kidtraps import enc
J,v,nn,T,sr,p=load(sys.argv[1]);K=weld(v,(p=='shirt').astype(float));X=np.zeros((K.max()+1,3));X[K]=v;L=loops(T[(p=='shirt')[T].all(1)],v,K);l=max((l for l in L if abs(X[l][:,0].mean())<4),key=lambda l:X[l][:,2].mean());R=X[l]
m=np.isin(p,['head','chest'])&(v[:,2]<121)&(v[:,2]>100);c=R.mean(0);an=lambda q:np.arctan2(q[:,0]-c[0],-(q[:,1]-c[1]));o=np.argsort(an(R));zr=np.interp(an(v[m]),an(R)[o],R[o,2],period=2*np.pi);dz=zr-v[m][:,2];k=sm((dz+1.2)/1.6)*(1-sm((dz-9)/4));ax=np.c_[v[m][:,0]-c[0],v[m][:,1]-c[1],0*dz];r=np.linalg.norm(ax,axis=1);k*=(r<11);w=v.copy();w[m]-=nz(ax)*(.65*k)[:,None];w[m,2]-=.25*k;print('eased',int((k>.05).sum()));J['v']=enc(w);json.dump(J,open(sys.argv[2],'w'),separators=(',',':'))
