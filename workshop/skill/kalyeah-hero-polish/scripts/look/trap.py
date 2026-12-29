import sys,numpy as np
from midl import load
from bk import samp
F=dict(nar='../new_nrd/site/narda.json',jum='../new_jum/site/jumong.json',jold='sh/old/jumong.json',ing='../new_ing/site/inggo.json')
if __name__=='__main__':
  X=[0,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16]
  for n in sys.argv[1:] or F:
    f=F.get(n,n);J,v,nn,T,sr,p=load(f);N=J['names'];print('==',n,[(k,np.round(J['H'][N.index(k)],1).tolist()) for k in('neck_01','head','clavicle_l','upperarm_l') if k in N])
    for q in(('head',),('chest',),('arm_l','arm_r'),('tank',),('shirt',),('strap',),('towelskin',),('hair',)):
        if not np.isin(q[0],p):continue
        P=np.concatenate([samp(v,T,p,a,9) for a in q]);P=P[(P[:,2]<131)&(P[:,2]>95)] if n!='nar' else P[(P[:,2]>95)]
        if not len(P):continue
        a=np.abs(P[:,0]);o=[]
        # outline: half width by height for the neck; top by distance for the shoulder
        if q[0]=='head':print('  neck half width',' '.join(f'{z}:{a[k].max():.1f}/{P[k,1].min():.1f}..{P[k,1].max():.1f}' for z in range(112,134,2) if (k:=(abs(P[:,2]-z)<.4)).any()))
        for x in X:k=abs(a-x)<.3;o.append('%6.1f'%P[k,2].max() if k.any() else '  -   ')
        print('  ',q[0].ljust(8),' '.join(o))
        if q[0] in('chest','tank','shirt'):
            o=[]
            for x in X:
                k=abs(a-x)<.3;o.append('%6.1f'%P[k][P[k,2].argmax(),1] if k.any() else '  -   ')
            print('      at y ',' '.join(o))
  print('           ',' '.join('%6d'%x for x in X))
