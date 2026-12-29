import sys,numpy as np
from midl import load
from bk import samp
def outline(f,zs):
    J,v,nn,T,sr,p=load(f);P=np.concatenate([samp(v,T,p,q,12) for q in('head','chest')]);o=[]
    for z in zs:
        r=[]
        for lo,hi in((-9,-2.5),(-2.5,0),(0,2.5),(2.5,9)):
            k=(abs(P[:,2]-z)<.2)&(P[:,1]>lo)&(P[:,1]<hi);r.append('%5.1f'%abs(P[k,0]).max() if k.any() else '  -  ')
        o.append((z,r))
    return o
if __name__=='__main__':
    for n,f in (('nar','../new_nrd/site/narda.json'),('jum0','tr/old_jum/jumong.json'),('jum','../new_jum/site/jumong.json'),('ing0','tr/old_ing/inggo.json'),('ing','../new_ing/site/inggo.json')):
        print(n,'half width by y: front chin | front side | back side | nape')
        zs=np.arange(124,113.5,-.75) if n=='nar' else np.arange(131,119.5,-.75)
        for z,r in outline(f,zs):print('  %6.2f'%z,' '.join(r))
    for n,f in(('jum','tr/old_jum/jumong.json'),('ing','tr/old_ing/inggo.json')):
        J,v,nn,T,sr,p=load(f);k=np.isin(p,['head','chest'])&(v[:,0]>4)&(v[:,0]<10)&(v[:,2]>121)&(v[:,2]<129)&(v[:,1]>-3)&(v[:,1]<4);print(n,len(np.unique(v[k].round(2),axis=0)));print(' '.join(f'{q[0]}/{q[1]}/{q[2]}' for q in np.unique(v[k].round(1),axis=0)))
