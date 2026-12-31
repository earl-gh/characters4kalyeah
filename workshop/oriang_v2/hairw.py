"""weights of the hair sculpt: three chains (left, back, right), four bones each. Close to the skull it stays with the head"""
import numpy as np,scipy.sparse as sp
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def weights(V,T,CHN,IX):
    n=len(V);D=np.zeros((n,13));x,y,z=V.T;az=np.degrees(np.arctan2(x,y-1.5));a=np.abs(az)      # 0 behind, 90 beside, 180 in front
    b=1-sm((a-18)/52);L=(1-b)*(x>0);R_=(1-b)*(x<=0);side=dict(l=L,b=b,r=R_)
    # how far a point hangs free: under the ears all of it. The fringe over the brow belongs to the head
    zz=np.array([p[2] for p in CHN['b']]);free=sm((153.-z)/11.)*(1-sm((a-112)/12)*sm((z-130.5)/2.5))
    free=free*(1-.8*sm((a-98)/12)*sm((15.2-np.hypot(x,y))/1.4))      # the lock before the ear lies on the cheek, it does not swing through the ear
    u=np.interp(-z,-zz,np.arange(5));      # place along the chain
    for ci,c in enumerate('lbr'):
        for k in range(4):w=np.clip(1-np.abs(u-(k+.5)),0,1);w=np.where((k==0)&(u<.5),1,w);w=np.where((k==3)&(u>3.5),1,w);D[:,1+ci*4+k]=side[c]*w
    D/=np.maximum(D.sum(1),1e-9)[:,None];D*=free[:,None];D[:,0]=1-free
    # points of one place are one point, neighbours share softly
    k=np.unique(np.round(V,3),axis=0,return_inverse=True)[1].ravel();m=k.max()+1;c=np.bincount(k);E=np.zeros((m,13));np.add.at(E,k,D);E/=c[:,None];t=k[T];e=np.r_[t[:,:2],t[:,1:],t[:,[2,0]]];A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(m,m)).tocsr();A.data[:]=1;A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(6):E=.5*E+.5*(A@E)
    D=E[k];ids=np.array([IX['head']]+[IX[f'hair_{c}_0{q+1}'] for c in 'lbr' for q in range(4)]);o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);return ids[o],w/w.sum(1)[:,None]
