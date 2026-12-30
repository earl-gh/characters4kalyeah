import numpy as np,json,base64
P='/home/user/characters4kalyeah/characters/'
I=json.load(open(P+'C03_Inggo/polish/inggo.json'));b=lambda k,t,q:np.frombuffer(base64.b64decode(I[k]),t).reshape(-1,q).astype(float)
part=np.array(I['part']);v=b('v','f4',3)[:len(part)];T=b('T','u2',3).astype(int)
def sl(V,T,z,cond=None):
    a=V[T][:,:,2]-z;o=[]
    for i,j in((0,1),(1,2),(2,0)):
        m=a[:,i]*a[:,j]<0;p,q=V[T[m,i]],V[T[m,j]];t=(a[m,i]/(a[m,i]-a[m,j]))[:,None];o.append(p+(q-p)*t)
    o=np.concatenate(o);return o if cond is None else o[cond(o)]
c=np.load('comp0.npz');u=c['u'].copy();t=c['t'];l=c['l'][t[:,0]];t2=t[l==2]
tk=T[(T<len(part)).all(1)];tk=tk[part[tk[:,0]]=='tank']
g=lambda o:'-' if len(o)<4 else f'{np.ptp(o[:,0])/2:5.1f} y {o[:,1].min():6.1f} {o[:,1].max():6.1f}  mid0 {o[np.abs(o[:,0])<2][:,1].min() if (np.abs(o[:,0])<2).any() else 0:6.1f}'
print('PAENG clothes');
for z in range(44,132,3):print(z,g(sl(u,t2,z)))
print('INGGO tank')
for z in range(72,122,3):print(z,g(sl(v,tk,z)))
r=np.load('old/hero.npz');rv=(r['v1']-[0,0,r['v0'][:,2].min()])*171.6877;print('rope',rv.min(0),rv.max(0))
