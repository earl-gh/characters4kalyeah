"""Way from the shoulder joint to the armpit, in every move. The cut lies in the plane of arm and trunk. A real one is about 1.4 times half the thickness of the arm. python3 pitang.py tag site..."""
import json,sys,numpy as np
from midl import load
from bk import samp
nz=lambda a:a/np.linalg.norm(a)
def prof(P,S,E,C,s):
    up=C[:,2];u=nz(E-S);dn=-up;f=np.cross(u,dn);
    if np.linalg.norm(f)<.2:return None
    f=nz(f);e1=nz(dn);e2=nz(np.cross(f,e1));e2*=np.sign(e2@u);full=np.degrees(np.arccos(np.clip(u@dn,-1,1)));q=P-S;k=(abs(q@f)<1.6);q=q[k];a=np.degrees(np.arctan2(q@e2,q@e1));r=np.hypot(q@e1,q@e2);o=[]
    for t in np.linspace(.0,1.,11):
        m=(abs(a-t*full)<3.);o.append(r[m&(r<30)].max() if (m&(r<30)).any() else np.nan)
    return full,np.array(o)
def table(tag,Z=dict(nrd='narda',jum='jumong',ing='inggo')):
    for h,f in Z.items():
        J,v,nn,T,sr,p=load(f'../new_{h}/site/{f}.json');D=json.load(open(f'pit/{h}_{tag}.json'))
        for k,e in D.items():
            x=np.array(e['p']).reshape(-1,3);C=np.array(e['C']).reshape(3,3)
            for q in 'lr':
                R=[]
                for ps in(('chest','arm_'+q),('shirt','tank')):
                    s=[samp(x,T,p,a,25) for a in ps if (p==a).any()];r=prof(np.concatenate(s),np.array(e['S'+q]),np.array(e['E'+q]),C,1);R.append(r)
                if R[0] is None:continue
                g=lambda r:' '.join('%4.1f'%a for a in r[1]);print(h,'%-5s'%k,q,'lift %3.0f'%R[0][0],'skin',g(R[0]),'| cloth',g(R[1]))
if __name__=='__main__':table(sys.argv[1])
