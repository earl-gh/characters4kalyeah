"""One paint recipe for all five children. The first four carry nearly flat skin color and let the game light model the form;
only brows, lids, lips, nostrils and a breath of warm shade are painted. This takes the painted light and shadow out of her skin,
keeps every fine line where the sheet has it, and sets her color one small step deeper than Jumong and Inggo."""
import numpy as np
from scipy import ndimage as nd
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
SKIN=np.array([146,99,64.]);KEEP=.26
def low(V,L,ok,s=1.5,h=.4):      # soft mean of L over the body itself, only from dots that are plain skin
    O=V.min(0)-6*s;N=((V.max(0)+6*s-O)/h).astype(int)+2;q=(V-O)/h;i=np.ravel_multi_index(np.round(q).astype(int).T,N);f=lambda w:nd.gaussian_filter(np.bincount(i,w,int(np.prod(N))).reshape(N).astype(np.float32),s/h,truncate=3)
    W=f(ok*1.);return np.stack([nd.map_coordinates(f(ok*L[:,k])/np.maximum(W,1e-5),q.T,order=1)*1. for k in range(3)],1),nd.map_coordinates(W,q.T,order=1)
def feature(P,all=1):      # brows, lids and lips: here the fine lines live, they never count as light or shadow
    x,z=P[:,0],P[:,2];u=np.abs(x);f=P[:,1]<-6
    if not all:return f&(((z>134.3)&(z<137.2)&(u>1.6)&(u<9.4))|(((x-.3)/5.3)**2+((z-124.1)/1.5)**2<1))
    return f&((((u-5.5)/4.1)**2+((z-132.6)/2.2)**2<1)|((z>134.3)&(z<137.2)&(u>1.6)&(u<9.4))|(((x-.3)/5.3)**2+((z-124.1)/1.5)**2<1)|(((u-1.5)/1.5)**2+((z-127.3)/.8)**2<1))
def flat(C,V,P,face,dark,keep=KEEP):      # C of skin dots, V where they are, P where they lay on the sheet; dark 0..1 = roots of the hair
    L=np.log(np.maximum(C,1));ok=(dark<.04)&~(face&feature(P))
    for _ in range(3):lo,w=low(V,L,ok);d=(L-lo).mean(1);ok&=(d>-.16)&(d<.12)
    far=w<1e-3;lo[far]=np.median(L[ok],0);hi=L-lo;me=np.median(lo[ok],0);r=(lo-me);a=r.mean(1,keepdims=True);r=(a+.35*(r-a)).clip(-.55,.25)*keep
    md,w=low(V,hi,~(face&feature(P,0)),.45,.15);x,z=P[:,0],P[:,2];u=np.abs(x);y=V[:,1]<-6      # shadow spots of one or two cm: half of them goes, more on the nose, which is round enough by itself
    nose=np.exp(-((x/2.6)**2+((z-128.6)/2.)**2)**2)*y*face;lid=np.exp(-(((u-5.6)/4.3)**2+((z-132.9)/2.6)**2)**2)*y*face;lip=np.exp(-(((x-.3)/5.2)**2+((z-124.1)/1.5)**2)**3)*y*face
    gone=(.45+.47*nose-.15*lid)*(1-lip)*(w>1e-3);hi=hi-(md.clip(-.42,0)*gone[:,None]+md.clip(0,.3)*.5*nose[:,None])
    brow=sm((z-np.interp(u,[2,4,6,8,9.2],[134.2,134.7,135.0,134.5,133.6]))/.3)*(1-sm((z-137.)/.4))*sm((9.4-u)/.5)*sm((u-1.5)/.5)*y*face
    near=(np.exp(-((x/4.2)**2+((z-128.5)/2.9)**2)**2)*y*face*(1-lip))[:,None];b=hi.mean(1,keepdims=True);hole=sm((-b-.20)/.22);tip=np.exp(-((x-.1)/1.2)**2-((z-129.2)/1.)**2)[:,None]      # nose: soft warm shade at the wings, no gray, no light rim; only the nostrils stay dark
    b2=np.where(b>0,(.45+.45*tip)*b,b*(.55+.55*hole));hi=hi*(1-near)+near*(b2*np.array([.78,1.04,1.18]))
    b=hi.mean(1);hi=hi+(brow*.55*np.minimum(b+.10,0))[:,None]      # solid clean brows
    hi=hi+lip[:,None]*sm(-b/.15)[:,None]*np.array([.07,.0,.02])
    out=np.exp(np.log(SKIN)+r+hi);return out*(1-dark[:,None])+C*dark[:,None]
