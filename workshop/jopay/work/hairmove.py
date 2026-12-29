"""places of the hair that look for a way out of shirt, shoulder and hand. One soft field over the whole solid, so it never tears.
c: the places at rest, nb: neighbours of a place, i and w: the four places of a hair point"""
import numpy as np,base64
from scipy.spatial import cKDTree
def places(v,top=147.,step=3.6):
    m=v[v[:,2]<top];_,k=np.unique(np.floor((m+[100,100,0])/step).astype(int),axis=0,return_inverse=True);k=k.ravel();n=np.bincount(k);c=np.stack([np.bincount(k,m[:,a])/n for a in range(3)],1);keep=[]
    for i in np.argsort(-n):
        if all(((c[i]-c[j])**2).sum()>(step*.72)**2 for j in keep):keep.append(i)
    c=c[keep];t=cKDTree(c);d,nb=t.query(c,k=7);nb=[[int(y) for y,e in zip(r[1:],q[1:]) if e<step*1.9] for r,q in zip(nb,d)]
    d,i=t.query(v,k=4);w=1/(d+.6)**2;w/=w.sum(1,keepdims=True);f=np.clip((top-v[:,2])/5,0,1);w*=(f*f*(3-2*f))[:,None];b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode();print('hair places',len(c));return dict(c=np.round(c,2).tolist(),nb=nb,i=b(i,np.uint8 if len(c)<256 else np.uint16),w=b(w,np.float32),b=1 if len(c)<256 else 2)
