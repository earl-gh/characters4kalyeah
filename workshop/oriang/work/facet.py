"""small helpers of the face"""
import numpy as np
def rows():return np.array([int(q.split(',')[1]) if ',' in q else -1 for q in map(str,np.load('../n43/base.npz')['htag'])])
def teeth(HD):
    """one calm band behind the lips"""
    V=HD['V'];tg=np.array([str(t) for t in HD['tag']]);R=rows();i=np.where((tg=='mouth')&(R==3))[0];x=V[i,0];hw=np.abs(x).max()-.25;n,m=21,5;X=np.linspace(-hw,hw,n);o=np.argsort(x);y=np.polyval(np.polyfit(x,V[i,1],4),X)+.45;z=np.polyval(np.polyfit(x,V[i,2],4),X);h=.42*np.sqrt(np.maximum(1-(X/hw)**2,.05))+.12
    P=np.concatenate([np.c_[X,y+.10*(2*k/(m-1)-1)**2,z+h*(1-2*k/(m-1))] for k in range(m)]);F=np.array([[k*n+j,(k+1)*n+j,(k+1)*n+j+1,k*n+j+1] for k in range(m-1) for j in range(n-1)]);a=P[F[0]]
    if np.cross(a[1]-a[0],a[2]-a[0])[1]>0:F=F[:,::-1]
    return P,F,np.c_[P[:,0],P[:,2]][F]
