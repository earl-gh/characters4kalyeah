import json,numpy as np
from midl import load
from bk import samp
def prof(P,A,D,n=(0,2,4,6,8,10,12,14,17,20)):
    D=D/np.linalg.norm(D);d=P-A;s=d@D;q=d-s[:,None]*D;fr=np.array([0,-1,0.]);fr-=fr@D*D;fr/=np.linalg.norm(fr);up=np.cross(D,fr);o=[]
    for t in n:
        k=abs(s-t)<.7;a=q[k]@up;b=q[k]@fr;o.append('%5.1f/%4.1f'%(np.ptp(a) if k.any() else 0,np.ptp(b) if k.any() else 0))
    return ' '.join(o)
if __name__=='__main__':
  print('width up-down / front-back every step along the upper arm: 0 2 4 6 8 10 12 14 17 20 cm')
  for h,f in(('nrd','narda'),('jum','jumong'),('ing','inggo')):
    J,v,nn,T,sr,p=load(f'../new_{h}/site/{f}.json');N=J['names'];H=np.array(J['H']);A=H[N.index('upperarm_l')];L=H[N.index('lowerarm_l')];print(h,'S',J['S'],'shoulder',A.round(1),'elbow',L.round(1),'len',np.linalg.norm(L-A).round(1),'head h',v[p=='head'][:,2].max().round(0))
    q='arm_l';P=samp(v,T,p,q,9);print('  rest  ',prof(P,A,L-A))
    D=json.load(open(f'tr/s_{h}.json'));x=np.array(D['p']).reshape(-1,3)[:len(v)];R=np.array(D['AR']).reshape(3,3);y=(x-np.array(D['AP']))@R+A;P2=samp(y,T,p,q,9);print('  moving',prof(P2,A,L-A))
