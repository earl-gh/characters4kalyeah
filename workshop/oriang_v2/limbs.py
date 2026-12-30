"""girth of arm and leg of all four heroes, along the bones. Mean radius of the skin as part of the limb length, of the torso length and of the head height. python3 limbs.py"""
import json,base64,numpy as np
from scipy.spatial import ConvexHull
R='/home/user/characters4kalyeah/characters/';fs=dict(narda=R+'C01_Narda/polish/narda.json',jumong=R+'C02_Jumong/polish/jumong.json',inggo=R+'C03_Inggo/polish/inggo.json',jopay=R+'C04_Jopay/polish/jopay.json',oriang=None)
def cut(v,T,o,n):      # section of a mesh by a plane: girth of its hull, and width and depth
    h=(v-o)@n;a=h[T];out=[]
    for i,j in((0,1),(1,2),(2,0)):
        m=(a[:,i]*a[:,j]<0);p,q=v[T[m,i]],v[T[m,j]];t=(a[m,i]/(a[m,i]-a[m,j]))[:,None];out.append(p+(q-p)*t)
    return np.concatenate(out)
res={};TT=[.1,.2,.3,.4,.5,.6,.7,.8,.9,1.,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2.]
for nm,f in fs.items():
    if f is None:
        import fit;B=fit.body();v=[];T=[];p=[];n0=0;H=fit.H
        for k,x in B.items():F=x[1];T.append(np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]+n0);v.append(x[0]);p+=[k]*len(x[0]);n0+=len(x[0])
        v=np.concatenate(v);T=np.concatenate(T);p=np.array(p);tor=H['neck_01'][2]-H['thigh_l'][2]
    else:D=json.load(open(f));b=lambda k,t,q:np.frombuffer(base64.b64decode(D[k]),t).reshape(-1,q);p=np.array(D['part']);v=b('v','f4',3)[:len(p)].astype(float);T=b('T','u2',3).astype(int);H=dict(zip(D['names'],np.array(D['H'],float)));tor=H['neck_01'][2]-H['thigh_l'][2]
    res[nm]=dict(tor=tor,sh=H['upperarm_l'][0],height=0 if f is None else v[:,2].max())
    for L,(A,B,C),pt in(('arm',('upperarm_l','lowerarm_l','hand_l'),'arm_l'),('leg',('thigh_l','calf_l','foot_l'),'leg')):
        t=T[p[T[:,0]]==pt];t=t[v[t].mean(1)[:,0]>0];a,m,c=H[A],H[B],H[C];l1,l2=np.linalg.norm(m-a),np.linalg.norm(c-m);r=[]
        for s in TT:
            o,n=(a+(m-a)*s,(m-a)/l1) if s<=1 else (m+(c-m)*(s-1),(c-m)/l2);q=cut(v,t,o,n)
            q=q[np.linalg.norm(q-o,axis=1)<(l1+l2)*.3]
            if len(q)<6:r.append(np.nan);continue
            e1=np.cross(n,[0,1,0]);e1/=np.linalg.norm(e1);e2=np.cross(n,e1);P=np.c_[(q-o)@e1,(q-o)@e2];w=np.ptp((P@np.array([[np.cos(x),np.sin(x)] for x in np.linspace(0,np.pi,24,0)]).T),axis=0);r.append(w.mean()/2 if w.min()>1 else np.nan)
        res[nm][L]=np.array(r);res[nm][L+'len']=l1+l2
if __name__=='__main__':
    x_=0;print({n:{k:round(float(x),1) for k,x in r.items() if np.ndim(x)==0} for n,r in res.items()})
    for L in('arm','leg'):
        for unit in(L+'len','sh'):
            print('\n',L,'radius / ',unit,'x1000   0 to 1 upper bone, 1 to 2 lower');print('  at  ',*('%7s'%n for n in fs),'  mean4  oriang/mean')
            for i,s in enumerate(TT):
                x=[res[n][L][i]/res[n][unit]*1000 for n in fs];m=np.nanmean(x[:4]) if np.isfinite(x[:4]).any() else np.nan;print('%5.1f'%s,*('%7.0f'%y for y in x),'%9.0f %9.2f'%(m,x[4]/m))
