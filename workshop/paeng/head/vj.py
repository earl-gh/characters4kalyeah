# mesh with quads to a file for view.js
import numpy as np,json
def vj(fn,V,F,col=None,uv=None,tex=None,flat=False,n=None):
    F=np.asarray(F);q=F[:,3]>=0 if F.shape[1]==4 else np.zeros(len(F),bool);T=np.r_[F[:,:3],F[q][:,[0,2,3]]] if q.any() else F[:,:3]
    E=[];m=F.shape[1]
    for f in F:
        f=[x for x in f if x>=0];E+=[(a,b) for a,b in zip(f,f[1:]+f[:1]) if a<b]
    d=dict(p=np.round(V,4).tolist(),i=T.tolist(),e=[list(map(int,x)) for x in E])
    if col is not None:d['c']=np.round(col,3).tolist()
    if uv is not None:d['uv']=uv.tolist();d['tex']=tex
    if n is not None:d['n']=np.round(n,4).tolist()
    json.dump(d,open(fn,'w'))
