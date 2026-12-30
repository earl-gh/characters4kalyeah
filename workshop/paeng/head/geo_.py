import numpy as np,collections,scipy.sparse as sp
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));mir=np.array([-1,1,1])
G_=lambda f:[int(x) for x in f if x>=0]
def tri(F):F=np.asarray(F);return np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
def nbr(F,n):
    e=np.array([(a,b) for f in F for a,b in (lambda g:zip(g,g[1:]+g[:1]))(G_(f))]);g=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();g=((g+g.T)>0).astype(float);return sp.diags(1/np.maximum(np.asarray(g.sum(1)).ravel(),1))@g
def normals(V,F):
    T=tri(F);k=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=np.zeros_like(V);[np.add.at(n,T[:,i],k) for i in range(3)];return nz(n)
def catmull(V,F,tags=()):
    """one step of Catmull and Clark. Old points keep their number, then edges, then faces. Returns V,F, edge->number"""
    n=len(V);E={};ef=collections.defaultdict(list)
    for i,f in enumerate(F):
        g=G_(f)
        for a,b in zip(g,g[1:]+g[:1]):
            k=(min(a,b),max(a,b))
            if k not in E:E[k]=n+len(E)
            ef[k].append(i)
    fc=np.array([V[G_(f)].mean(0) for f in F]);ne=len(E);W=np.zeros((n+ne+len(F),V.shape[1]));W[n+ne:]=fc
    bd=collections.defaultdict(list);val=np.zeros(n);Q=np.zeros_like(V);R=np.zeros_like(V);nf=np.zeros(n)
    for (a,b),i in E.items():
        m=(V[a]+V[b])/2;f=ef[(a,b)]
        if len(f)==2:W[i]=(m*2+fc[f[0]]+fc[f[1]])/4
        else:W[i]=m;bd[a].append(b);bd[b].append(a)
        for x in(a,b):R[x]+=m;val[x]+=1
    for i,f in enumerate(F):
        for a in G_(f):Q[a]+=fc[i];nf[a]+=1
    u=nf>0;W[:n]=V;k=val[u][:,None];W[:n][u]=(Q[u]/nf[u][:,None]+2*R[u]/k+(k-3)*V[u])/k
    for a,l in bd.items():W[a]=V[a]*.75+(V[l[0]]+V[l[1]])*.125
    o=[]
    for i,f in enumerate(F):
        g=G_(f);m=len(g);e=[E[(min(g[j],g[(j+1)%m]),max(g[j],g[(j+1)%m]))] for j in range(m)]
        for j in range(m):o.append([g[j],e[j],n+ne+i,e[j-1]])
    return W,np.array(o),E
def openloops(F):
    c=collections.Counter();d={}
    for f in F:
        g=G_(f)
        for a,b in zip(g,g[1:]+g[:1]):c[frozenset((a,b))]+=1;d[(a,b)]=1
    nx={a:b for a,b in d if c[frozenset((a,b))]==1};L=[]
    while nx:
        a=next(iter(nx));l=[a]
        while nx.get(l[-1]) is not None and nx[l[-1]]!=a:l.append(nx.pop(l[-1]))
        nx.pop(l[-1],None);L.append(l)
    return L
def drop_loose(V,F,*A):
    u=np.unique(F[F>=0]);m=np.full(len(V)+1,-1);m[u]=np.arange(len(u));return (V[u],np.where(F>=0,m[F],-1),m,*[a[u] for a in A])
