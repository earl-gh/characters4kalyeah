"""Raggedness of the leg holes of the shorts: how far each edge point stands off the line of its neighbours, cm. python3 hemjag.py SITEjson DUMP"""
import sys
from wearlib import *
def run(a,dump):
    J,v,nn,T,sr,p=load(a);m=p=='shorts';K=weld(v,m.astype(float));t=T[m[T].all(1)];L=[l for l in loops(t,v,K)];X=np.zeros((K.max()+1,3));X[K]=v;D=json.load(open(dump));rep=np.zeros(K.max()+1,int);rep[K]=np.arange(len(v))
    for l in L:print('loop',len(l),X[l].mean(0).round(1),'z',X[l][:,2].min().round(1),X[l][:,2].max().round(1),'length',np.linalg.norm(np.diff(X[l],axis=0),axis=1).sum().round(1),'shortest/longest edge',np.linalg.norm(np.diff(X[l],axis=0),axis=1).min().round(2),np.linalg.norm(np.diff(X[l],axis=0),axis=1).max().round(2))
    def jag(x,l):
        q=x[rep[l]];q=np.r_[q[-2:],q,q[:2]];mid=(q[1:-1]+0);a,b,c=q[:-2],q[1:-1],q[2:];d=c-a;w=((b-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9);e=np.linalg.norm(b-a-d*np.clip(w,0,1)[:,None],axis=1);return e
    for k,x in [('rest',v)]+[(k,np.array(e['p']).reshape(-1,3)) for k,e in D.items()]:
        print(k.ljust(6),[('%.2f %.2f'%(jag(x,l).mean(),jag(x,l).max())) for l in L if X[l][:,2].mean()<75])
    print('triangles',len(t),'points',m.sum())
if __name__=='__main__':run(*sys.argv[1:3])
