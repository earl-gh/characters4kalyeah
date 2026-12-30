import numpy as np,collections
def topo(F):
    ef=collections.defaultdict(list);vn=collections.defaultdict(set)
    for i,f in enumerate(F):
        g=[int(x) for x in f if x>=0]
        for a,b in zip(g,g[1:]+g[:1]):ef[frozenset((a,b))].append(i);vn[a].add(b);vn[b].add(a)
    return ef,vn
def walk(F,a,b,stop=None,T=None,n=200):
    """edge loop over points with four neighbours"""
    ef,vn=T or topo(F);L=[a,b]
    while len(L)<n:
        p,c=L[-2],L[-1];fs=set(ef[frozenset((p,c))]);o=[x for x in vn[c] if x!=p and not(set(ef[frozenset((c,x))])&fs)]
        if len(vn[c])!=4 or len(o)!=1:return L,'pole %d (%d)'%(c,len(vn[c]))
        if o[0]==L[0]:return L,'closed'
        L.append(o[0])
    return L,'long'
