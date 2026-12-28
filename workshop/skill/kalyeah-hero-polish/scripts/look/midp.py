import sys,numpy as np
from midl import load
def prof(v,T,part,ez,zs):   # outermost surface point (smallest y) on the plane x=0
    H=(part=='head');t=T[H[T].all(1)];P=v[t];P=P[(P[:,:,0].min(1)<=.001)&(P[:,:,0].max(1)>=-.001)];o=[]
    seg=[]
    for tr in P:
        q=[]
        for a,b in((0,1),(1,2),(2,0)):
            A,B=tr[a],tr[b]
            if (A[0]<=0)!=(B[0]<=0):s=A[0]/(A[0]-B[0]);q.append(A+s*(B-A))
        if len(q)==2:seg.append(q)
    seg=np.array(seg);out=[]
    for z in zs+ez:
        a,b=seg[:,0],seg[:,1];k=((a[:,2]<=z)!=(b[:,2]<=z));s=(z-a[k,2])/(b[k,2]-a[k,2]);y=a[k,1]+s*(b[k,1]-a[k,1]);out.append(y.min() if len(y) else np.nan)
    return np.array(out)
if __name__=='__main__':
    zs=np.arange(5,-14.6,-.5);R=[zs]
    for f in ('../new_jum/site/jumong.json','../new_ing/site/inggo.json','../new_nrd/site/narda.json'):
        J,v,nn,T,sr,part=load(f);R.append(prof(v,T,part,J['eyes']['l']['c'][2],zs))
    print('   z    jum    ing    nar');[print('%5.1f %6.2f %6.2f %6.2f'%tuple(r)) for r in np.array(R).T]
