"""cut of the bare head through the middle, with ear, hair outline and eye; grid of 1 cm. python3 sideplot.py OUT"""
import sys
from sidegeo import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as pl
fig,ax=pl.subplots(1,3,figsize=(21,9))
for a,(k,f) in zip(ax,H.items()):
    J,v,nn,T,sr,p=load(f);T=T.reshape(-1,3);c=np.array(J['eyes']['l']['c'])
    for q,col,al in(('hair','#bbb',.25),('head','#e0a070',.35),('chest','#c08050',.3)):
        t=T[(p==q)[T].all(1)];P=v[t][:,:,[1,2]]-[c[1],c[2]]
        import matplotlib.collections as mc;a.add_collection(mc.PolyCollection(P,facecolors=col,edgecolors='none',alpha=al))
    t=T[(p=='head')[T].all(1)];P=v[t];P=P[(P[:,:,0].min(1)<=.001)&(P[:,:,0].max(1)>=-.001)];sg=[]
    for tr in P:
        q=[]
        for i,j in((0,1),(1,2),(2,0)):
            A,B=tr[i],tr[j]
            if (A[0]<=0)!=(B[0]<=0):s=A[0]/(A[0]-B[0]);q.append((A+s*(B-A))[1:]-c[1:])
        if len(q)==2:sg.append(q)
    a.add_collection(mc.LineCollection(sg,colors='k',lw=1.5))
    m=(p=='head')&(v[:,0]>0);t=T[m[T].all(1)];n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;P=v[t][:,:,[1,2]]-c[1:];o=np.argsort(v[t][:,:,0].mean(1));sh=np.clip(.35+.6*(n[:,0]*.6-n[:,1]*.5+n[:,2]*.4),0,1);a.add_collection(mc.PolyCollection(P[o],facecolors=pl.cm.gray(sh[o]),edgecolors='none'))
    b=np.array(J['H'][list(J['names']).index('head')])-c;a.plot(b[1],b[2],'r+',ms=14);a.plot(0,0,'b.');a.set_xlim(-12,24);a.set_ylim(-22,16);a.set_aspect('equal');a.set_xticks(range(-12,25,2));a.set_yticks(range(-22,17,2));a.grid(alpha=.5);a.set_title(k)
pl.tight_layout();pl.savefig(sys.argv[1],dpi=70)
