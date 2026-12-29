"""Jopay's things: the creature bag at her left hip, its white strap from the right shoulder, two thick rubber bands (ballers) at the right wrist"""
import pickle,sys,numpy as np
from clothj import *
from scipy.interpolate import splprep,splev
def resample(C,n):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];t=np.linspace(0,s[-1],n);return np.stack([np.interp(t,s,C[:,k]) for k in range(3)],1),s[-1]
def shell(V,F):T=tri(F);return V,T
BAGC=np.array([28.4,.8,84.6]);ROLL=np.radians(20.);RB=np.array([[np.cos(ROLL),0,-np.sin(ROLL)],[0,1.,0],[np.sin(ROLL),0,np.cos(ROLL)]])      # beside her hip, face ahead. It hangs from the strap, so its top leans to where the strap pulls, and its belly rests on her hip
bagp=lambda p:np.asarray(p,float)@RB.T+BAGC
A1=bagp([-5.6,-4.0,8.6]);A2=bagp([-5.0,6.0,8.8])      # where the strap goes into the wool: both ends at the side next to her, one before and one behind the ear
C0=np.array([3.,1.2,107.])
def section(TV,TT,a,b,n=90,side=1):
    """tight line from a to b over the tee: the cut of a plane through the middle, hollows are bridged"""
    u,v=nz(a-C0),nz(b-C0);w=np.arccos(u@v);t=np.linspace(0,1,n);D=(np.sin((1-t)*w)[:,None]*u+np.sin(t*w)[:,None]*v)/np.sin(w);h=ray(TV,TT,np.tile(C0,(n,1)),D,'far');h=np.where(np.isfinite(h),h,np.nan);k=np.isfinite(h);h=np.interp(t,t[k],h[k]);P=C0+D*h[:,None]
    e1=u;e2=nz(v-u*(u@v));Q=np.c_[(P-C0)@e1,(P-C0)@e2];return P,Q,e1,e2,D
def hullline(Q):
    from scipy.spatial import ConvexHull
    A=np.r_[Q,[[0,0]]];i=ConvexHull(A).vertices;i=sorted(j for j in i if j<len(Q));i=sorted(set(i)|{0,len(Q)-1});return Q[i]
def strap(P):
    TV,TF=P['tank'][:2];TF=TF[(TF<NT_).all(1)];TT=tri(TF);SVs=np.r_[TV,P['upper'][0]];ST=np.r_[TT,tri(P['upper'][1])+len(TV)]
    sh=np.array([-10.4,2.2,0]);z=ray(SVs,ST,np.array([[sh[0],sh[1],150.]]),np.array([[0,0,-1.]]),'near')[0];S=np.array([sh[0],sh[1],150-z]);print('shoulder',S.round(1))
    out=[]
    for e in(np.array([13.,-9.5,100.]),np.array([13.4,10.,101.])):      # places where the strap leaves the shirt
        Pp,Q,e1,e2,D=section(SVs,ST,S,e);L=hullline(Q);out.append(C0+L@np.stack([e1,e2]));
    f=np.r_[out[0],[A1-[0,0,0]]];b=out[1]
    side=[];      # behind: round the left side of the shirt to the back of the bag
    b=np.r_[b,[A2]]
    C=np.r_[f[::-1],b[1:]];C,L=resample(C,400);from scipy import ndimage as nd
    for _ in range(3):
        G=nd.gaussian_filter1d(C,9,axis=0,mode='nearest');G[0],G[-1]=C[0],C[-1];C=G
    C,L=resample(C,84);print('strap length',round(L,1));n=len(C)
    K=cKDTree(SVs[np.unique(ST)]);fnv=np.zeros_like(SVs);fn=np.cross(SVs[ST[:,1]]-SVs[ST[:,0]],SVs[ST[:,2]]-SVs[ST[:,0]]);[np.add.at(fnv,ST[:,i],fn) for i in range(3)];fnv=nz(fnv)
    def lift(X,gap,it=10,fade=None):
        for _ in range(it):
            q,nn_,ed=near(X,SVs,ST);d=((X-q)*nn_).sum(1);l=np.linalg.norm(X-q,axis=1);m=(d<gap)&(l<5);X=X+nn_*np.where(m,gap-d,0)[:,None]
        return X
    X=C.copy()
    for _ in range(12):
        X=lift(X,.32,1);Y=X.copy();Y[1:-1]=.5*X[1:-1]+.25*(X[2:]+X[:-2]);X=Y
    X=lift(X,.32,4);T=nz(np.gradient(X,axis=0));q,N,_=near(X,SVs,ST);far=sm((np.linalg.norm(X-q,axis=1)-1.)/4.)[:,None];ax=nz(X-np.array([1.,1.2,0])*[1,1,1]-[0,0,1]*X*1.0+0);N=nz(N*(1-far)+nz((X-[2,1.2,0])*[1,1,0])*far)
    for _ in range(16):N[1:-1]=nz(N[1:-1]*2+N[2:]+N[:-2])
    N=nz(N-T*(N*T).sum(1)[:,None]);Wd=np.cross(T,N);hw=1.75;th=.17
    # flat band with round edges: 5 points above, 3 below
    pr=[(-1,.0),(-.93,1.),(-.45,1.15),(0,1.2),(.45,1.15),(.93,1.),(1,.0),(.6,-1.),(-.6,-1.)];m=len(pr);V=[]
    for a,h in pr:
        Z=X+Wd*(a*hw)
        if abs(a)>.05:
            Z=lift(Z,.32,5);
            for _ in range(3):Z[1:-1]=.6*Z[1:-1]+.2*(Z[2:]+Z[:-2])
            Z=lift(Z,.30,2)
        V.append(Z+N*(th*h))
    V=np.stack(V,1).reshape(-1,3);i,j=np.meshgrid(np.arange(n-1),np.arange(m),indexing='ij');i,j=i.ravel(),j.ravel();F=np.c_[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j]
    nn_=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);
    if (nn_*(V[F].mean(1)-X[i])).sum()<0:F=F[:,::-1];flip=1
    else:flip=0
    arc=np.array([0,.42,1.3,2.1,2.9,3.8,4.2,5.0,7.0,7.9]);u=np.stack([np.c_[arc[j],i],np.c_[arc[j+1],i],np.c_[arc[j+1],i+1],np.c_[arc[j],i+1]],1)*[1,L/(n-1)];u=u[:,::-1] if flip else u
    return V,F,u,dict(X=X,N=N,W=Wd,n=n,m=m,L=L)
def bands(P,H):
    """rubber: a smooth ring with full round edges, a little loose on the arm"""
    AV,AF,ai,aw=P['arm_r'][:4];el,ha=H['lowerarm_r'],H['hand_r'];ax=nz(ha-el);L=np.linalg.norm(ha-el);r={};T=tri(AF);u=nz(np.cross(ax,[0,1,0]));v=np.cross(ax,u);n=36;th=np.arange(n)*2*np.pi/n
    for k,(d,w,gap) in dict(band_w=(9.3,1.62,.10),band_r=(5.35,1.72,.10)).items():      # way above the wrist joint, half width
        c=ha-ax*d;ax0=ax;D=np.outer(np.cos(th),u)+np.outer(np.sin(th),v);cen=[]
        for q_ in(-2.5,0,2.5):      # the arm has its own direction here
            e=c+ax*q_
            for _ in range(4):h=ray(AV,T,np.tile(e,(n,1)),D,'far');e=e+(D*h[:,None]).mean(0)*2
            cen.append(e)
        ax_=nz(cen[2]-cen[0]);c=cen[1];u_=nz(np.cross(ax_,[0,1,0]));v_=np.cross(ax_,u_);D=np.outer(np.cos(th),u_)+np.outer(np.sin(th),v_);R0=[ray(AV,T,np.tile(c+ax_*q_,(n,1)),D,'far') for q_ in(-w*.7,0,w*.7)];ax=ax_
        rr=np.max(R0,0);f=np.fft.rfft(rr);f[3:]=0;rr=np.fft.irfft(f,n);rr=rr+gap;t=.62      # thick: 1.24 cm of rubber
        a=np.linspace(0,2*np.pi,14,False);sp=lambda x,p:np.sign(x)*np.abs(x)**p;V=np.concatenate([c+D*(rr+t+t*sp(np.cos(x),.75))[:,None]+ax*w*sp(np.sin(x),.62) for x in a]);m=len(a);i,j=np.meshgrid(np.arange(m),np.arange(n),indexing='ij');i,j=i.ravel(),j.ravel();F=np.c_[i*n+j,i*n+(j+1)%n,(i+1)%m*n+(j+1)%n,(i+1)%m*n+j];mid=c+D*(rr+t)[:,None]
        nn_=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);fl=(nn_*(V[F].mean(1)-mid[j])).sum()<0
        rm=float((rr+t).mean());U=np.stack([np.c_[j,i],np.c_[j+1,i],np.c_[j+1,i+1],np.c_[j,i+1]],1)*[2*np.pi*rm/n,6.2/m]
        if fl:F=F[:,::-1];U=U[:,::-1]
        ax=ax0;near_=np.linalg.norm(AV-c,axis=1)<w+4;M=dense(ai,aw)[near_&(np.abs((AV-c)@ax)<w)].mean(0);i4,w4=top4(M[None]);r[k]=(V,F,np.tile(i4,(len(V),1)),np.tile(w4,(len(V),1)),U);print(k,'inner radius',rr.min().round(2),rr.max().round(2),[(names[a],round(float(b),2)) for a,b in zip(i4[0],w4[0])])
    return r
def bag():
    z=np.load('bagout/bag.npz');return bagp(z['v']),z['n']@RB.T,z['u'],z['i']
if __name__=='__main__':
    Q=pickle.load(open('parts.pkl','rb'));P=Q['P'];NT_=Q['NT'];H=Q['H'];S=strap(P);B=bands(P,H);b=bag();pickle.dump(dict(strap_b=S,bands=B,bag=b,BAGC=BAGC,RB=RB,A1=A1,A2=A2),open('gearj.pkl','wb'))
    from mj import out
    VV=[];FF=[];C=[];o=0
    L=[(P[k][0],P[k][1],COLV.get(k,(.78,.58,.45))) for k in P]+[(S[0],S[1],(.9,.9,.92)),(B['band_w'][0],B['band_w'][1],(.9,.9,.9)),(B['band_r'][0],B['band_r'][1],(.8,.1,.1)),(b[0],np.c_[b[3],-np.ones(len(b[3]),int)],(.8,.8,.92))]
    for v,f,c in L:VV.append(v);FF.append(np.where(f>=0,f+o,-1));C.append(np.tile(c,(len(v),1)));o+=len(v)
    out('g1.json',np.concatenate(VV),np.concatenate(FF),np.concatenate(C))
    # does the bag go into her?
    bt=b[3];tv=np.concatenate([P[k][0] for k in('tank','shorts','leg')]);kt=cKDTree(b[0]);d,i=kt.query(tv);s=((tv-b[0][i])*b[1][i]).sum(1);print('deepest body point in the bag',np.where(d<4,s,9).min().round(2))
