"""Jumong: no painted step under the nape, no streaks on the straps. python3 shoulderpaint.py HERO.json A_IN.png N_IN.png OUTFOLDER"""
import sys
from tex import *
from scipy.spatial import cKDTree
hj,ai,ni,out=sys.argv[1:5];sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));im=np.asarray(Image.open(ai).convert('RGB')).astype(float).copy();o=im.copy()
Ih,Vh,J,v,p=ras(hj,['head']);k=(Vh[:,2]<127.5)&(Vh[:,2]>123);kt=cKDTree(Vh[k]);Ch=im[Ih[k,0],Ih[k,1]]
I,V,*_=ras(hj,['chest','side']);C=im[I[:,0],I[:,1]];d,j=kt.query(V,64);nb=np.median(Ch[j],1);dk=sm((V[:,1]+1)/3.5)      # only sides and back, the collar bones stay
base=np.array([152,104,69.]);f=sm((125-V[:,2])/9)[:,None];tg=nb*(1-f)+np.minimum(base*1.03,255)*f;w=(dk*sm((V[:,2]-104)/6))[:,None];o[I[:,0],I[:,1]]=C*(1-w)+tg*w
# the straps: one even cloth color on the thin strip of texture, also a little past its edge where nothing else lies
I,V,*_=ras(hj,['tank']);C=im[I[:,0],I[:,1]];x=np.abs(V[:,0]);w=sm((V[:,2]-117.5)/3)*sm((15-x)/3)*(1-sm((V[:,1]-5)/4));g=np.median(C[(V[:,2]>112)&(x>8)&(V[:,1]<0)],0);print('cloth',g,'back',base,'neck',np.median(nb,0))
rng=np.random.default_rng(1);nz_=nd.gaussian_filter(rng.normal(size=(2048,2048)),3);nz_*=1.6/nz_.std();t=g+nz_[I[:,0],I[:,1]][:,None];o[I[:,0],I[:,1]]=C*(1-w[:,None])+t*w[:,None]
occ=np.zeros((2048,2048),bool);A,*_=ras(hj,sorted(set(p)-{'hair','band','prop','towelskin','wrist','bracelets','towel'}));occ[A[:,0],A[:,1]]=1;M=np.zeros((2048,2048),bool);kk=w>.5;M[I[kk,0],I[kk,1]]=1;r=nd.distance_transform_edt(~M);e=(r<5)&~occ;o[e]=g
Image.fromarray(o.clip(0,255).astype(np.uint8)).save(out+'/a.png')
N=Image.open(ni);n=np.asarray(N.convert('RGB')).astype(float).copy();R=n.shape[0];s=R/2048;W=np.zeros((2048,2048));W[I[:,0],I[:,1]]=w;W[e]=1;W=nd.zoom(W,s,order=1) if s!=1 else W;n=n*(1-W[...,None])+np.array([128,128,255.])*W[...,None];Image.fromarray(n.astype(np.uint8)).convert(N.mode).save(out+'/n.png')
