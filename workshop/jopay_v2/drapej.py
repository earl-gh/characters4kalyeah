"""The shirt of Jopay hangs on her. Cut: the old tee is taken in to her body plus a little ease, the sleeves to a cuff a quarter wider than the arm.
Then cloth: threads keep their length, gravity pulls, she stands under it (torso in the proportions of Inggo's, her own shoulders, arms and shorts). python3 drapej.py -> drape.npz"""
import pickle,numpy as np
from scipy.spatial import cKDTree
import teej
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
Q=pickle.load(open('pre0.pkl','rb'));P,H=Q['P'],Q['H'];V,F,lab,rg=teej.tee();CY=teej.CYT;n=len(V);ZR=87.
tri=lambda F:np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
# her torso under the shirt: height, front, back, half width
TB=np.array([[78,-9.9,13.3,15.8],[82,-9.9,13.0,15.6],[87,-10.4,12.0,14.8],[93,-11.0,11.0,14.3],[99,-11.4,10.8,14.3],[105,-11.4,11.2,14.8],[111,-11.1,12.0,15.4],[117,-10.3,12.5,16.0]])
def torso(z,a,e=0):
    f,b,w=(np.interp(z,TB[:,0],TB[:,i])for i in(1,2,3));s,c=np.sin(a),-np.cos(a);p=2.3;h=np.where(c<0,CY-f+e,b-CY+e);r=(np.abs(s/(w+e))**p+np.abs(c/h)**p)**(-1/p);return np.stack([s*r,CY+c*r,z],-1),r
zz,aa=np.meshgrid(np.arange(78,115.1,.6),np.linspace(0,2*np.pi,181)[:-1]);C=[];N=[]
p0,_=torso(zz.ravel(),aa.ravel());h=.02;pa,_=torso(zz.ravel(),aa.ravel()+h);pz,_=torso(zz.ravel()+h,aa.ravel());nn=nz(np.cross(pa-p0,pz-p0));nn*=np.sign((nn*(p0-[0,CY,0])*[1,1,0]).sum(1))[:,None];C.append(p0);N.append(nn)
def cloud(v,f,keep,flip=None,m=5):
    t=tri(f);t=t[keep(v[t].mean(1))];fn=nz(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]));vn=np.zeros_like(v);[np.add.at(vn,t[:,i],fn)for i in range(3)];vn=nz(vn)
    for i in range(m+1):
        for j in range(m+1-i):w=np.array([i,j,m-i-j])/m;C.append(np.einsum('i,kij->kj',w,v[t]));N.append(nz(np.einsum('i,kij->kj',w,vn[t])))
v,f=P['upper'][:2];c0=np.array([0,CY,118.]);t=tri(f);g=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);sg=np.sign((g*(v[t].mean(1)-c0)).sum());cloud(v,f if sg>0 else f[:,::-1] if (f[:,3]>=0).all() else f,lambda c:c[:,2]>115.5)
if sg<0 and not (f[:,3]>=0).all():N[-21:]=[-x for x in N[-21:]]
for q in 'lr':
    v,f=P['arm_'+q][:2];U=H['upperarm_'+q];d=nz(H['lowerarm_'+q]-U);t=tri(f);g=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);c=v[t].mean(1)-U;sg=np.sign((g*(c-np.outer(c@d,d))).sum());k=len(N);cloud(v,f,lambda c:((c-U)@d>1.)&((c-U)@d<20));N[k:]=[x*sg for x in N[k:]]
v,f=P['shorts'][:2];t=tri(f);k=len(N);cloud(v,f,lambda c:(c[:,2]>74)&(c[:,2]<84));N[k:]=[x*np.sign((x*([1,1,0]*(c-[0,CY,0]))).sum()) for x,c in zip(N[k:],C[k:])]
C=np.concatenate(C);N=np.concatenate(N);KT=cKDTree(C);print('body points',len(C))
# ---- the cut
W=V.copy();a=np.arctan2(V[:,0],-(V[:,1]-CY));r=np.hypot(V[:,0],V[:,1]-CY);sl=np.isin(lab,['sleeve','cuff']);ea=np.interp(V[:,2],[80,84,87,91,100,110,116],[1.7,1.5,1.1,1.5,1.5,1.2,1.]);_,rt=torso(np.clip(V[:,2],78,117),a,ea);k=sm((119-V[:,2])/9)*(~sl)
W=V+np.stack([np.sin(a),-np.cos(a),0*a],-1)*((np.minimum(rt,r)-r)*k)[:,None]
for q,s in(('l',1),('r',-1)):
    U=H['upperarm_'+q];d=nz(H['lowerarm_'+q]-U);m=sl&(V[:,0]*s>0);e=V[m]-U;t=e@d;R=e-np.outer(t,d);cf=rg['cuff_'+q];ce=V[cf]-U;rc=np.linalg.norm(ce-np.outer(ce@d,d),axis=1).mean();tc=(ce@d).mean();cm=(ce-np.outer(ce@d,d)).mean(0);want=5.75;fc=1-(1-want/rc)*sm((t-1.)/(tc-1.));W[m]=U+np.outer(t,d)+cm*sm((t-1)/(tc-1))[:,None]*.35+(R-cm*sm((t-1)/(tc-1))[:,None])*fc[:,None];print(q,'cuff radius %.1f to %.1f, %.1f along the arm'%(rc,want,tc))
E=np.concatenate([F[:,[i,(i+1)%4]]for i in range(4)]);E=np.unique(np.sort(E,1),axis=0);DG=np.unique(np.sort(np.r_[F[:,[0,2]],F[:,[1,3]]],1),axis=0)
import scipy.sparse as sp
G=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr();G=G+G.T;deg=np.asarray(G.sum(1)).ravel()
# bending: every point against the mean of its neighbours keeps the bow it was cut with, weakly
L0=np.linalg.norm(W[E[:,0]]-W[E[:,1]],axis=1);LD=np.linalg.norm(W[DG[:,0]]-W[DG[:,1]],axis=1)
AL=np.r_[E,DG];LL=np.r_[L0,LD];KK=np.r_[np.full(len(E),1.),np.full(len(DG),.35)];cnt=np.maximum(np.bincount(AL.ravel(),minlength=n),1)
# more cloth round than the body needs: threads that run round are a little longer, uneven, so folds have a reason to be where they are
dz=np.abs(W[E[:,0],2]-W[E[:,1],2])/L0;tors=(~sl[E]).all(1)&(W[E].mean(1)[:,2]<112);LL[:len(E)][tors&(dz<.4)]*=1.05
col=np.zeros(n,bool);col[rg['collar']]=True;pin=np.where(col,1.,0);nb=(G@col.astype(float))>0;pin=np.where(nb&~col,.35,pin);X=W.copy();rng=np.random.default_rng(4);X+=.0
GEO=0.
Y=X.copy();gap=.42
def collide(X,X0=None,mu=.0):
    d,i=KT.query(X,k=1);h=((X-C[i])*N[i]).sum(1);m=(h<gap)&(d<5);o=X.copy();o[m]+=N[i[m]]*(gap-h[m])[:,None]
    if X0 is not None:o[m]=o[m]-mu*((o[m]-X0[m])-N[i[m]]*((o[m]-X0[m])*N[i[m]]).sum(1)[:,None])
    return o,m
for it in range(500):
    X0=X.copy();vel=(X-Y)*.86;Y=X.copy();X=X+vel+np.array([0,0,-.012]);
    for s in range(14):
        d=X[AL[:,1]]-X[AL[:,0]];l=np.linalg.norm(d,axis=1);c=(l-LL)/np.maximum(l,1e-6);c=np.where(c>0,c,c*.22)*KK;g=d*(c*.5)[:,None];o=np.zeros_like(X);np.add.at(o,AL[:,0],g);np.add.at(o,AL[:,1],-g);X=X+o/cnt[:,None]*3.2
        X=X+pin[:,None]*(W-X)
    b=(G@X)/deg[:,None];X=X+.10*(b-X)*(~col)[:,None]
    m=np.abs(X[:,2]-ZR)<1.6      # the rope holds the shirt to the waist
    m&=~sl;a_=np.arctan2(X[m,0],-(X[m,1]-CY));_,rr=torso(X[m,2],a_,.75);rx=np.hypot(X[m,0],X[m,1]-CY);u=np.stack([np.sin(a_),-np.cos(a_),0*a_],-1);X[m]+=u*(np.minimum(rx,rr)-rx)[:,None]*.6
    X,m=collide(X,X0,.45)
    if it%100==99:print(it,'moved %.4f'%np.linalg.norm(X-X0,axis=1).max(),'touching %.2f'%m.mean(),'stretch %.3f'%(np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)/L0).mean(),'hem z %.1f'%X[rg['hem'],2].mean())
for _ in range(2):b=(G@X)/deg[:,None];X=X+.25*(b-X)*(~col&(np.bincount(np.r_[rg['hem'],rg['cuff_l'],rg['cuff_r']],minlength=n)==0))[:,None];X,_=collide(X)
import foldj
SH_=3.7;H1={k_:np.array(v_,float)+([0,0,SH_] if k_.split('_')[0] in('upperarm','lowerarm') else 0) for k_,v_ in H.items()};H0Z=H['upperarm_l'][2];u_=np.abs(X[:,0]);kz=sm((u_-9.5)/8.5)*np.maximum(sm((X[:,2]-86)/19),sm((u_-18)/4))*(1-.62*sm((X[:,2]-H0Z+1)/9))
T_=tri(F);fn=np.cross(X[T_[:,1]]-X[T_[:,0]],X[T_[:,2]]-X[T_[:,0]]);vn=np.zeros_like(X);[np.add.at(vn,T_[:,i],fn)for i in range(3)];vn=nz(vn);d_,i_=KT.query(X);vn*=np.where((vn*N[i_]).sum(1)<0,-1,1)[:,None]
rl=foldj.relief(X+np.c_[0*u_,0*u_,SH_*kz],H1,CY);X=X+vn*(rl*GEO*(~col))[:,None];X,_=collide(X)
np.savez('drape.npz',V=X,W=W)
d,i=KT.query(X);h=((X-C[i])*N[i]).sum(1)
for z in range(82,130,6):m=(np.abs(X[:,2]-z)<2)&~sl;print('z',z,'air %.1f median %.1f most'%(np.median(h[m]),h[m].max()))
m=sl;print('sleeves air median %.1f most %.1f'%(np.median(h[m]),h[m].max()))
