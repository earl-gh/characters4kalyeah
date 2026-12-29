"""the rope of the kit: a cord round the waist with a flat knot in front"""
import numpy as np
from scipy.spatial import cKDTree
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
ZR=81.6;on=None
def orient(V,F,out_):      # all faces look to the outside
    c=V[F].mean(1);n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);s=(n*out_(c)).sum(1)<0;F=F.copy();F[s]=F[s][:,::-1];return F
def tubeuv(n,m,rep,L0=0):return np.c_[np.tile(np.arange(n),m)*rep/n+L0,np.repeat(np.arange(m),n)/m]
def rope():
    """a tight cord round the waist, two strands, a flat knot in front with two ends"""
    n=96;a=np.arange(n)*2*np.pi/n;z=ZR+.35*np.cos(a)*-1;c=on(a,z,-.42);P=[];
    def tube(C,r,m=8,cl=True,ph=0,tw=0):
        n=len(C);t=nz(np.roll(C,-1,0)-np.roll(C,1,0)) if cl else nz(np.gradient(C,axis=0));u=nz(np.cross(t,[0,0,1.])+1e-6);v=np.cross(t,u);r=np.broadcast_to(r,n);V=np.concatenate([C+np.outer(np.cos(x)*r,1*np.ones(1))*u+np.outer(np.sin(x)*r,np.ones(1))*v for x in 2*np.pi*np.arange(m)/m]);F=[[j*n+i,j*n+(i+1)%n,((j+1)%m)*n+(i+1)%n,((j+1)%m)*n+i] for j in range(m) for i in range(n if cl else n-1)];UV=np.c_[np.tile(np.arange(n)/n,m),np.repeat(np.arange(m)/m,n)];return V,orient(V,np.array(F),lambda c_:c_-C[cKDTree(C).query(c_)[1]]),UV
    V,F,_=tube(c,.62);VV=[V];FF=[F];UU=[tubeuv(n,8,60)];k0=c[0]+[0,-.75,0]
    def add(C,r,cl=False):V,F,_=tube(np.array(C),r,8,cl);FF.append(F+sum(len(v) for v in VV));VV.append(V);UU.append(tubeuv(len(C),8,4.2*len(C)/12))
    t=np.linspace(0,2*np.pi,20,False);add(np.c_[1.25*np.cos(t),0*t-.15*np.cos(2*t),.95*np.sin(t)]+k0,.52,True)
    for s,l,b in((1,8.2,1.7),(-1,7.2,-1.9)):
        t=np.linspace(0,1,12);C=np.c_[b*t**.8+.5*s,-.35-.0*t,-l*t]+k0;ot=on(np.arctan2(C[:,0],12.),C[:,2],1.05);C[:,1]=np.minimum(ot[:,1],C[:,1]*0+ot[:,1]);add(C,np.r_[np.full(9,.42),.62,.62,.5])
    V=np.concatenate(VV);F=np.concatenate(FF);wi=ww=None;global ROPEUV;ROPEUV=np.concatenate(UU);return V,F,wi,ww
