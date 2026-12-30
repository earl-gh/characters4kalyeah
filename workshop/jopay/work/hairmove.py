"""places of the hair that look for a way out of shirt, shoulder and hand. One soft field over the whole solid, so it never tears.
c: the places at rest, nb: neighbours of a place, i and w: the four places of a hair point"""
import numpy as np,base64
from scipy.spatial import cKDTree
def places(v,top=147.,step=3.6):
    C=[];S=[]
    for lo,hi,st in((0,124.5,2.1),(124.5,top,step)):      # the tips are thin: their places lie closer together
        m=v[(v[:,2]<hi)&(v[:,2]>=lo)];_,k=np.unique(np.floor((m+[100,100,0])/st).astype(int),axis=0,return_inverse=True);k=k.ravel();n=np.bincount(k);c=np.stack([np.bincount(k,m[:,a])/n for a in range(3)],1)
        for i in np.argsort(-n):
            if all(((c[i]-x)**2).sum()>(min(st,y)*.72)**2 for x,y in zip(C,S)):C.append(c[i]);S.append(st)
    c=np.array(C);t=cKDTree(c);d,nb=t.query(c,k=7);nb=[[int(y) for y,e in zip(r[1:],q[1:]) if e<step*1.7] for r,q in zip(nb,d)]
    d,i=t.query(v,k=4);w=1/(d+.35)**2.4;w/=w.sum(1,keepdims=True);f=np.clip((top-v[:,2])/5,0,1);w*=(f*f*(3-2*f))[:,None];b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode();print('hair places',len(c));return dict(c=np.round(c,2).tolist(),nb=nb,i=b(i,np.uint8 if len(c)<256 else np.uint16),w=b(w,np.float32),b=1 if len(c)<256 else 2)
