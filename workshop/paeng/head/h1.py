# head of the original: one clean half, mirrored. Both halves give the shape
from vj import vj;import numpy as np,collections
from scipy.spatial import cKDTree
Z=np.load('hq.npz');V,F=Z['V'],Z['F'];X0=-.2;V=V-[X0,0,0];mir=np.array([-1,1,1])
cen=np.where(np.abs(V[:,0])<.45)[0]
# centre chain: points whose edge neighbours also lie on it
E=collections.defaultdict(set)
for f in F:
    f=[x for x in f if x>=0]
    for a,b in zip(f,f[1:]+f[:1]):E[a].add(b);E[b].add(a)
S=set(cen.tolist());S={a for a in S if len(E[a]&S)>=1}
def half(s):
    o=[]
    for f in F:
        g=[x for x in f if x>=0];c=np.mean([V[x,0]*s if x not in S else 0 for x in g])
        if c>0 and all(x in S or V[x,0]*s>0 for x in g):o.append(f)
    return np.array(o)
for s in(1,-1):
    h=half(s);c=collections.Counter(tuple(sorted(e)) for f in h for e in (lambda g:zip(g,g[1:]+g[:1]))([x for x in f if x>=0]));bd=[e for e,n in c.items() if n==1];bad=[e for e in bd if not(e[0] in S and e[1] in S)]
    print('side',s,'faces',len(h),'triangles',(h[:,3]<0).sum(),'open edges',len(bd),'not in the middle',len(bad),[V[list(e)].mean(0).round(1).tolist() for e in bad if V[e[0],2]>118][:12])
print('faces in the middle that cross',len(F)-len(half(1))-len(half(-1)),'chain',len(S))
import sys;s=int(sys.argv[1]) if len(sys.argv)>1 else 1
H=half(s);u=np.unique(H[H>=0]);W=V[u]*[s,1,1];onc=np.array([x in S for x in u]);W[onc,0]=0
# the other side of the head gives its half of the shape: nearest partner, even over the neighbours
d,j=cKDTree(V*[-s,1,1]).query(W);P=(V*[-s,1,1])[j];P[onc]=W[onc];ok=d<.75;print('partner within .75:',ok.mean().round(3))
m=np.full(len(V)+1,-1);m[u]=np.arange(len(u));h=np.where(H>=0,m[H],-1)
if s==-1:h=np.array([[*[x for x in f if x>=0][::-1],*[-1]*(f<0).sum()] for f in h])
import scipy.sparse as sp
e=np.array([(a,b) for f in h for a,b in (lambda g:zip(g,g[1:]+g[:1]))([x for x in f if x>=0])]);G=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(u),)*2).tocsr();G=((G+G.T)>0).astype(float);G=sp.diags(1/np.asarray(G.sum(1)).ravel())@G
D=np.where(ok[:,None],(P-W)/2,0)
for _ in range(2):D=.5*D+.5*(G@D)
D[onc,0]=0;W=W+D
n=len(W);r=np.where(onc,np.arange(n),-1);k=np.where(~onc)[0];r[k]=n+np.arange(len(k));VV=np.r_[W,W[k]*mir];hm=np.array([[*[r[x] for x in f if x>=0][::-1],*[-1]*(f<0).sum()] for f in h]);FF=np.r_[h,hm]
c=collections.Counter(tuple(sorted(e)) for f in FF for e in (lambda g:zip(g,g[1:]+g[:1]))([x for x in f if x>=0]));print('points',len(VV),'faces',len(FF),'triangles',(FF[:,3]<0).sum(),'open',sum(v==1 for v in c.values()),'three',sum(v>2 for v in c.values()))
mi=np.r_[np.where(onc,np.arange(n),r),k];np.savez('h1.npz',V=VV,F=FF,mi=mi,n=n);vj('h1.json',VV,FF)
