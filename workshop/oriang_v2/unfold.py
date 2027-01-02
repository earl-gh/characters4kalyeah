# the head had a few triangles turned back on themselves: in the crease between chin and throat (2 mm) and at both corners of the mouth. Seen close they were a dotted line and a small hook.
# Points there move to the middle of their neighbours until nothing is folded; the rest of the face stays
import numpy as np,collections
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def folds(V,T,k,lim=0.):
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=f/np.maximum(np.linalg.norm(f,axis=1),1e-9)[:,None];ed=collections.defaultdict(list)
    for t,a in enumerate(T):
        for i in range(3):ed[tuple(sorted((a[i],a[(i+1)%3])))].append(t)
    return sum(len(l)==2 and k[list(e)].any() and (n[l[0]]*n[l[1]]).sum()<lim for e,l in ed.items())
def unfold(V,F,tag):
    V=V.copy();T=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];nb=[set() for _ in V]
    for f in F:
        q=[i for i in f if i>=0]
        for i in range(len(q)):nb[q[i]].add(q[i-1]);nb[q[i-1]].add(q[i])
    I=np.concatenate([[i]*len(s) for i,s in enumerate(nb)]).astype(int);J=np.concatenate([list(s) for s in nb]).astype(int);dg=np.bincount(I,minlength=len(V))
    L=lambda P:np.stack([np.bincount(I,P[J,c],len(V)) for c in range(3)],1)/np.maximum(dg,1)[:,None]
    V0=V.copy();mo=tag=='mouth';d=np.linalg.norm((V-[0,-7.9,119.4])/[4.6,1.5,1.0],axis=1);th=sm((1.9-d)/1.1)*~mo;wt=th.copy();C=[V[mo][np.argmin(V[mo][:,0])],V[mo][np.argmax(V[mo][:,0])]]
    print('folded edges, throat',folds(V,T,th>.3),end=' ')
    for n_ in range(14):
        if not folds(V,T,th>.3,.86):break
        V+=.5*th[:,None]*(L(V)-V)
    print('->',folds(V,T,th>.3),'steps',n_,'moved',np.abs(V-V0).max().round(2))
    for c in C:
        d=np.linalg.norm((V0-c)/[1.5,1.5,1.1],axis=1);w=sm((1.25-d)/.8);k=w>.3;a=folds(V,T,k)
        for n_ in range(30):
            if not folds(V,T,k,.1):break
            V+=.5*w[:,None]*(L(V)-V)
        print('corner',c.round(1),'folded',a,'->',folds(V,T,k),'steps',n_,'moved',np.linalg.norm(V-V0,axis=1)[k].max().round(2))
    return V
if __name__=='__main__':
    import pickle
    P=pickle.load(open('parts.pkl','rb'));hd=np.load('headj.npz',allow_pickle=True);unfold(P['P']['head'][0],P['P']['head'][1],hd['tag'])
