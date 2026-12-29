import numpy as np,json,base64,pickle
from scipy.spatial import cKDTree
A='__WORK__/w/k/ori/site/oriang.json'
d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
J=json.load(open(A));v=d(J['v'],'<f4').reshape(-1,3).astype(float);p=np.array(J['part']);n=len(v)
wi=d(J['wi'],'u1' if len(d(J['wi'],'u1'))==4*n else '<u2').reshape(n,4).astype(int);ww=d(J['ww'],'<f4').reshape(n,4).astype(float)
B=np.load('body.npz',allow_pickle=True);N=len(B['V']);nb=len(J['names']);W=np.zeros((N,nb));print('bones',nb,'same names',J['names'][:109]==pickle.load(open('parts.pkl','rb'))['names'],sorted(set(p)))
for i,k in enumerate(B['parts']):
    m=np.where(B['VP']==i)[0];q=np.where(p==str(k))[0]
    if not len(q):print('missing',k);continue
    dd,j=cKDTree(v[q]).query(B['V'][m]);print(k,'widest',dd.max().round(3));r=q[j];np.add.at(W,(np.repeat(m,4),wi[r].ravel()),ww[r].ravel())
W/=W.sum(1)[:,None]+1e-12;np.savez('w0.npz',W=W,names=np.array(J['names']),pa=np.array(J['pa']),H=np.array(J['H']))
u=W.sum(0);print({J['names'][i]:round(u[i]) for i in np.argsort(-u) if u[i]>1})
