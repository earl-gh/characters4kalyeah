"""Jopay's skull under the hair: goes on from the open edge of the head skin up to a closed crown, always inside the hair"""
import numpy as np
from lp import loops
from clothj import ray,nz,nbr
from scipy.spatial import cKDTree
CH=np.array([0,1.,157.])
def full(u,up=1.2):
    """a full round skull: the traced head of hairfit.py, a little higher, as she has much hair"""
    from hairfit import C,skull
    a=np.zeros(len(u));b=a+34
    for _ in range(26):m=(a+b)/2;q=(CH+u*m[:,None]-C)/np.array([1.06,1.,1.+up/14]);R=np.linalg.norm(q,axis=1);i=R<skull(q/np.maximum(R,1e-9)[:,None]);a=np.where(i,m,a);b=np.where(i,b,m)
    return a
def scalp(V,F,wi,ww,hair,gap=.55,rows=9):
    HV,HT=hair;L=[l for l in loops(F) if V[l][:,2].mean()>150 and np.ptp(V[l][:,1])>8][0];n=len(L);P=V[L]
    E={(int(a),int(b)) for f in F for a,b in zip(f[f>=0],np.roll(f[f>=0],-1))}
    if (int(L[0]),int(L[1])) in E:L=L[::-1];P=V[L]
    d0=P-CH;r0=np.linalg.norm(d0,axis=1);U0=d0/r0[:,None];R=[P];up=np.array([.05,.15,1.]);up/=np.linalg.norm(up);U=U0.copy()
    for k in range(1,rows+1):
        q=k/rows*.93
        for _ in range(2):U=nz(.5*U+.25*(np.roll(U,1,0)+np.roll(U,-1,0)))
        u=nz(U*(1-q)+up*q);h=ray(HV,HT,np.tile(CH,(n,1)),u,'near');h=np.where(np.isfinite(h)&(h>5),h,np.nan);a=np.arange(n);g=np.isfinite(h);h=np.interp(a,a[g],h[g],period=n) if g.any() else np.full(n,13.)
        rs=np.minimum(h-gap,full(u));b=min(1,q*2.4);R.append(CH+u*(np.minimum(r0,rs+.5)*(1-b)+rs*b)[:,None])
    X=np.concatenate(R+[[R[-1].mean(0)+[0,0,.15]]]);j=np.arange(n);k1=(j+1)%n;Q=np.concatenate([np.c_[k*n+j,k*n+k1,(k+1)*n+k1,(k+1)*n+j] for k in range(rows)]+[np.c_[rows*n+j,rows*n+k1,np.full(n,(rows+1)*n),np.full(n,-1)]]);fx=np.zeros(len(X),bool);fx[:n]=True;G=nbr(Q,len(X))
    for _ in range(6):X=np.where(fx[:,None],X,X+.4*(G@X-X))
    lk=np.r_[np.repeat(np.arange(rows+1),n),rows+1];wi_=np.r_[np.tile(wi[L],(rows+1,1)),wi[L[:1]]];ww_=np.r_[np.tile(ww[L],(rows+1,1)),ww[L[:1]]];print('scalp',len(X),len(Q),X[:,2].max().round(1));return X,Q,wi_,ww_
