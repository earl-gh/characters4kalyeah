import numpy as np,collections
B=np.load('body.npz');V=B['V'];F=B['F'];FP=B['FP'];nm=[str(p) for p in B['parts']]
_,w=np.unique(V.round(2),axis=0,return_inverse=True);w=w.ravel();E={}
for f,p in zip(F,FP):
    i=[w[j] for j in f if j>=0]
    for a,b in zip(i,i[1:]+i[:1]):
        if a!=b:E.setdefault((min(a,b),max(a,b)),[]).append(p)
uq=np.zeros((w.max()+1,3));uq[w]=V;op=[(a,b,p[0]) for (a,b),p in E.items() if len(p)==1];P=np.array([(uq[a]+uq[b])/2 for a,b,_ in op]);pt=np.array([p for *_,p in op])
for k in np.unique(pt):
    m=pt==k;d=[]
    A=np.array([uq[a] for a,b,p in op if p!=k]);C=np.array([uq[b] for a,b,p in op if p!=k])
    for q in P[m]:
        t=np.clip(((q-A)*(C-A)).sum(1)/(((C-A)**2).sum(1)+1e-9),0,1);d.append(np.linalg.norm(A+(C-A)*t[:,None]-q,axis=1).min())
    d=np.array(d);z=P[m];s=z[d>.15];print(nm[k],m.sum(),'edges, gap to the next part middle',d.mean().round(2),'max',d.max().round(2),'| wider than .15:',len(s),s[::max(1,len(s)//6)].round(0).tolist())
