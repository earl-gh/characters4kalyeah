"""leg of all four heroes, ring by ring along the bones: half width across, half depth, and where the middle lies in front of (-) or behind (+) the bone line"""
import json,base64,numpy as np
R='/home/user/characters4kalyeah/characters/'
def prof(f):
    D=json.load(open(f));n=len(D['part']);g=lambda k,t,c:np.frombuffer(base64.b64decode(D[k]),t).reshape(-1,c)
    p=np.array(D['part']);v=g('v','f4',3)[:n];T=g('T','u2',3);H={k:np.array(x) for k,x in zip(D['names'],D['H'])};T=T[(p[T]=='leg').all(1)];T=T[(v[T][:,:,0]>0).all(1)];A,K,F=H['thigh_l'],H['calf_l'],H['foot_l'];o=[]
    for t in np.r_[np.linspace(-.6,-.1,6),-.05,0,.05,np.linspace(.1,.9,9)]:
        c=K+(K-A)*t if t<0 else K+(F-K)*t;S=[]
        for i,j in((0,1),(1,2),(2,0)):
            a,b=v[T[:,i]],v[T[:,j]];m=(a[:,2]-c[2])*(b[:,2]-c[2])<0;u=((c[2]-a[m,2])/(b[m,2]-a[m,2]))[:,None];S.append(a[m]+(b[m]-a[m])*u)
        S=np.concatenate(S)-c
        if len(S)<8:o.append([t]+[np.nan]*4);continue
        lo,hi=S[:,:2].min(0),S[:,:2].max(0);o.append([t,*(hi-lo)/2,*(hi+lo)/2])
    return np.array(o)
if __name__=='__main__':
    Q=[prof(x) for x in(R+'C01_Narda/polish/narda.json',R+'C02_Jumong/polish/jumong.json',R+'C03_Inggo/polish/inggo.json','site/jopay.json')]
    print('  t   | half width N J I Jop | half depth | side | depth middle')
    for r in zip(*Q):print('%5.2f'%r[0][0],*['| '+' '.join('%5.1f'%q[k] for q in r) for k in(1,2,3,4)])
