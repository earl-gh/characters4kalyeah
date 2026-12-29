"""Jopay from the side: the original file, the present version and Inggo. Bare cut through the middle, ear, numbers. python3 side0.py OUT"""
import sys,json,base64,numpy as np
from sidenum import marks,nums,NORM,cut
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as pl,matplotlib.collections as mc
R='../../../';D={}
def js(f):
    J=json.load(open(f));d=lambda k,t,w:np.frombuffer(base64.b64decode(J[k]),t).reshape(-1,w);V=d('v',np.float32,3).astype(float);T=d('T',np.uint16,3).astype(int);p=np.array(J['part']);c=np.array(J['eyes']['l']['c']);return V-[0,c[1],0],T[np.isin(p[T[:,0]],['head','chest'])],c[2]
D['now']=js(R+'jop/site/jopay.json')
C=np.load(R+'jop/comp.npz');OV,OT=C['OV'].astype(float),C['OT'];ot=OT[C['COMP'][:len(OT)]==0] if len(C['COMP'])==len(OT) else OT[C['COMP'][OT[:,0]]==0];D['original']=(OV-[0,D['now'][2]*0+ -7.725,0],ot,142.32)
D['Inggo']=js(R+'fin/ing/inggo.json')
if __name__=='__main__':
    TR={k:eval(v) for k,v in (a.split('=') for a in sys.argv[2:])};fig,ax=pl.subplots(1,3,figsize=(24,10));Q={}
    for a,(k,(v,T,ez)) in zip(ax,D.items()):
        t=T[v[T][:,:,0].min(1)>-.5];q=v[t];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;o=np.argsort(q[:,:,0].mean(1));sh=np.clip(.35+.6*(abs(n[:,0])*.6-n[:,1]*.5+n[:,2]*.4),0,1);a.add_collection(mc.PolyCollection(q[o][:,:,[1,2]]-[0,ez],facecolors=pl.cm.gray(sh[o]),edgecolors='none'))
        a.add_collection(mc.LineCollection(cut(v,T)-[0,ez],colors='r',lw=1.2))
        try:
            M=marks(v,T,ez);[a.plot(*m,'c.',ms=9) or a.text(*m,n_,color='b') for n_,m in M.items()]
            if k in TR:Q[k]=nums(M,np.array(TR[k]));a.plot(*TR[k],'gx',ms=12)
        except Exception as e:print(k,e)
        a.set_xlim(-14,16);a.set_ylim(-24,16);a.set_aspect('equal');a.set_xticks(range(-14,17,2));a.set_yticks(range(-24,17,2));a.grid(alpha=.4);a.set_title(k)
    pl.tight_layout();pl.savefig(sys.argv[1],dpi=65)
    if Q:print('%-13s%14s'%('','child 12'),*['%9s'%k for k in Q]);[print('%-13s%8.2f +-%4.1f'%(n,*NORM[n]),*['%9.2f'%Q[k][n] for k in Q]) for n in NORM]
