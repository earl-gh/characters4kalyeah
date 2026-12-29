"""Side view numbers of the bare head at rest: middle line, skull, ear, jaw, neck. cm, eye at 0, front is minus."""
from wearlib import *
from midp import prof
H={'nar':'../new_nrd/site/narda.json','jum':'../new_jum/site/jumong.json','ing':'../new_ing/site/inggo.json'}
if __name__=='__main__':
    R={}
    for k,f in H.items():
        J,v,nn,T,sr,p=load(f);T=T.reshape(-1,3);c=np.array(J['eyes']['l']['c']);zs=np.arange(9,-14.6,-.5);h=v[p=='head'];R[k]=prof(v,T,p,c[2],zs);print(k,'eye',c.round(1),'head bone',np.round(J['H'][list(J['names']).index('head')],1) if 'head' in J['names'] else '', 'y',h[:,1].min().round(1),h[:,1].max().round(1),'z',h[:,2].min().round(1),h[:,2].max().round(1),'parts',sorted(set(p)))
        s=h[(abs(h[:,0])>c[0]+4)];z=s[:,2]-c[2];e=s[(abs(s[:,0])>np.percentile(abs(h[:,0]),99.2)-1.2)];print('  ear y',e[:,1].min().round(1),e[:,1].max().round(1),'z',(e[:,2]-c[2]).min().round(1),(e[:,2]-c[2]).max().round(1))
        for q in(6,3,0,-3,-6,-9):m=abs(h[:,2]-c[2]-q)<.6;print('  z',q,'front',h[m,1].min().round(1),'back',h[m,1].max().round(1),end=';')
        print()
    print('z   ',*R);[print('%5.1f'%z,*['%7.2f'%R[k][i] for k in R]) for i,z in enumerate(zs)]
