"""Clothes with their own sheet. Helpers: islands, packing, raster with a gutter, rings from an open edge, distance to an edge."""
import json,base64,numpy as np,scipy.ndimage as nd
from collections import Counter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
from scipy.spatial import cKDTree
from midl import load
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def weld(v,p=None):_,i=np.unique(np.round(v,3) if p is None else np.c_[np.round(v,3),p],axis=0,return_inverse=True);return i.ravel()
def islands(t,n):
    _,l=cc(coo_matrix((np.ones(len(t)*3),(t.ravel(),np.roll(t,1,1).ravel())),(n,n)),False);l=l[t[:,0]];return [np.where(l==i)[0] for i in np.unique(l)]
def loops(t,v,I):
    """open edges as closed lines: list of arrays of welded ids in order"""
    C=Counter();
    for a in I[t].tolist():
        for i in range(3):C[tuple(sorted((a[i],a[(i+1)%3])))]+=1
    nb={}
    for (a,b),c in C.items():
        if c==1 and a!=b:nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
    o=[];left=set(nb)
    while left:
        s=min(left);r=[s];left.discard(s);c=s
        while True:
            q=[x for x in nb[c] if x in left]
            if not q:break
            c=q[0];r.append(c);left.discard(c)
        o.append(np.array(r))
    return o
def rings(t,I,seed,n):
    """number of steps from the open edge for every vertex (welded)"""
    d=np.full(I.max()+1,-1);d[seed]=0;a=I[t];k=0
    while True:
        e=np.concatenate([a[:,[0,1]],a[:,[1,2]],a[:,[2,0]]]);e=np.r_[e,e[:,::-1]];m=(d[e[:,0]]==k)&(d[e[:,1]]<0)
        if not m.any():break
        d[e[m,1]]=k+1;k+=1
    return d[I]
def pack(size,W,H,gut):
    """shelves: the largest common scale at which all boxes fit. size: (w,h) in cm. returns scale and per box x,y,turned"""
    def fit(s):
        b=[(w*s+2*gut,h*s+2*gut,i) for i,(w,h) in enumerate(size)];b=[(w,h,i,0) if w>=h else (h,w,i,1) for w,h,i in b];b.sort(key=lambda x:-x[1]);sh=[];y=0;o={}
        for w,h,i,r in b:
            if w>W:return None
            for q in sh:
                if q[1]+w<=W and h<=q[2]:o[i]=(q[1],q[0],r);q[1]+=w;break
            else:
                if y+h>H:return None
                sh.append([y,w,h]);o[i]=(0,y,r);y+=h
        return o
    a,b=1.,200.
    for _ in range(40):
        m=(a+b)/2
        if fit(m):a=m
        else:b=m
    return a,fit(a)
def raster(uv,t,W,H,pad=6):
    """for every dot: triangle and weights. Dots just outside an island take the nearest triangle and run on past its edge, so no line shows at a cut"""
    I=np.full((H,W),-1,np.int32);B=np.zeros((H,W,3),np.float32);P=uv[t]*[W,H];P[...,1]=H-P[...,1];P-=.5
    for k,(a,b,c) in enumerate(P):
        x0,y0=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0);x1,y1=np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int),(W-1,H-1));den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-9:continue
        Y,X=np.mgrid[y0:y1+1,x0:x1+1];w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den;w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den;w2=1-w0-w1;m=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6);s=(slice(y0,y1+1),slice(x0,x1+1));I[s][m]=k;B[s][m]=np.stack([w0,w1,w2],-1)[m]
    d,(iy,ix)=nd.distance_transform_edt(I<0,return_indices=True);m=(d>0)&(d<=pad);yy,xx=np.where(m);k=I[iy[m],ix[m]];a,b,c=P[k,0],P[k,1],P[k,2];den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);w0=((b[:,1]-c[:,1])*(xx-c[:,0])+(c[:,0]-b[:,0])*(yy-c[:,1]))/den;w1=((c[:,1]-a[:,1])*(xx-c[:,0])+(a[:,0]-c[:,0])*(yy-c[:,1]))/den;core=I>=0;I[m]=k;B[m]=np.stack([w0,w1,1-w0-w1],-1);return I,B,core
def toline(P,L,closed=True):
    """distance to a line and way along it"""
    Q=np.r_[L,L[:1]] if closed else L;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];n=max(int(s[-1]/.05),8);u=np.linspace(0,s[-1],n);D=np.stack([np.interp(u,s,Q[:,k]) for k in range(3)],1);d,i=cKDTree(D).query(P,workers=4);return d,u[i],s[-1]
def noise(P,size,seed=0):
    """soft smooth noise in space, -1 to 1"""
    r=np.random.default_rng(seed);o=np.zeros(len(P))
    for i in range(5):k=nz(r.normal(size=3))*2*np.pi/size*r.uniform(.7,1.3);o+=np.sin(P@k+r.uniform(0,6.28))
    return o/3.2
