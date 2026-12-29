"""closes Jopay's body inside the clothes: a tube from the ribs to the top of the legs, the soles of the feet"""
from clothj import *
from lp import loops
def caps(P):
    V,F,wi,ww=P['leg'][:4];VV=[];FF=[];WI=[];WW=[];o=0
    for l in loops(F):
        if len(l)<40:continue
        l=np.array(l);n=len(l);p=V[l];d=np.linalg.norm(p[:,None]-p[None],axis=2);i,j=np.unravel_index(d.argmax(),d.shape);l=np.roll(l,-i);p=V[l];a=1;b=n-1;f=[[0,1,n-1,-1]];ax=nz(p[(j-i)%n]-p[0])
        while b-a>1:      # both sides walk to the heel together
            if b-a==2:f.append([a,a+1,b,-1]);break
            f.append([a,a+1,b-1,b]);a+=1;b-=1
        f=np.array(f);k=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])[:,2].sum()
        if k>0:f=np.array([[x for x in g[::-1] if x>=0]+[-1]*int((g<0).sum()) for g in f])
        VV.append(p);FF.append(np.where(f>=0,f+o,-1));WI.append(wi[l]);WW.append(ww[l]);o+=n
    return np.concatenate(VV),np.concatenate(FF),np.concatenate(WI),np.concatenate(WW)
def hips(P,SHN,NT):
    U,L=P['upper'],P['leg'];tu=[l for l in loops(U[1]) if len(l)==30][0];tl=max([l for l in loops(L[1])],key=lambda l:L[0][l][:,2].mean());M=len(tl);N=len(tu)
    def order(l,V):
        l=np.array(l);k=np.where(V[l][:,1]<V[l][:,1].mean())[0];k=k[np.argmin(np.abs(V[l][k,0]))];l=np.roll(l,-k);return l if V[l[len(l)//4],0]>0 else np.roll(l[::-1],1)
    tu,tl=order(tu,U[0]),order(tl,L[0]);A,B=U[0][tu],L[0][tl];ta=lambda P:(lambda a:(a-a[0])%(2*np.pi))(np.arctan2(P[:,0],-(P[:,1]-P[:,1].mean())));K=11
    at=lambda t:np.stack([np.interp(t,np.r_[ta(A),2*np.pi],np.r_[A[:,k],A[0,k]]) for k in range(3)],1);A2=at(np.maximum.accumulate(ta(B)));V=[*B];row=[np.arange(M)]
    for r in range(1,K):t=r/K;row.append(np.arange(len(V),len(V)+M));V+=list(B*(1-t)+A2*t)
    ia=np.arange(len(V),len(V)+N);V+=list(A);V=np.array(V,float);F=[[row[r][j],row[r][(j+1)%M],row[r+1][(j+1)%M],row[r+1][j]] for r in range(K-1) for j in range(M)]
    # the last row: more columns above than below
    i=j=0;pa,pb=np.r_[ta(A),2*np.pi],np.r_[np.maximum.accumulate(ta(B)),2*np.pi];lo=row[-1]
    while i<N or j<M:
        if i<N and j<M and abs(pa[i+1]-pb[j+1])<.12:F.append([lo[j],lo[(j+1)%M],ia[(i+1)%N],ia[i]]);i+=1;j+=1
        elif j>=M or (i<N and pa[i+1]<pb[j+1]):F.append([lo[j%M],ia[(i+1)%N],ia[i],-1]);i+=1
        else:F.append([lo[j],lo[(j+1)%M],ia[i%N],-1]);j+=1
    F=np.array(F);fx=np.zeros(len(V),bool);fx[row[0]]=True;fx[ia]=True;G=nbr(F,len(V));c0=V[F[:,:3]].mean(1);n0=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if (n0*(c0-[0,1,0])*[1,1,0]).sum()<0:F=np.array([[x for x in f[::-1] if x>=0]+[-1]*int((f<0).sum()) for f in F])
    T=P['tank'];cl=(T[0][:NT],tri(T[1][(T[1]<NT).all(1)]));Y=P['shorts'];ys=(Y[0],tri(Y[1][:SHN['waist']]));free=~fx
    for it in range(8):
        V=np.where(fx[:,None],V,V+.5*(G@V-V));V=tuck(V,F,cl,1.6,free&(V[:,2]>80),4,-1,9.);V=tuck(V,F,ys,1.3,free&(V[:,2]<90),4,-1,9.)
    V=np.where(fx[:,None],V,V+.35*(G@V-V));D=dense(*torsoW(V,0.,1.));D[row[0]]=dense(L[2],L[3])[tl];D[ia]=dense(U[2],U[3])[tu]
    for _ in range(14):D=np.where(fx[:,None],D,.5*D+.5*(G@D))
    return V,F,*top4(D)
