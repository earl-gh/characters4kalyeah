"""closes the body inside the clothes: one tube of quads from the ribs to the ring of the thighs, and the soles of the feet.
Together with upper, arms, legs and head this is one closed body. The hip part is painted as plain undershorts"""
from wearq import *
from lp import loops
def near_i(R,p):return int(np.argmin(np.linalg.norm(R-np.asarray(p),axis=1)))
def hips(P):
    U,L=P['chest'],P['leg'];tu=[l for l in loops(U[1]) if len(l)==30][0];tl=[l for l in loops(L[1]) if len(l)==28][0]
    def order(l,V):
        l=np.array(l);k=np.where(V[l][:,1]<0)[0];k=k[np.argmin(np.abs(V[l][k,0]))];l=np.roll(l,-k);return l if V[l[len(l)//4],0]>0 else np.roll(l[::-1],1)
    tu,tl=order(tu,U[0]),order(tl,L[0]);A,B=U[0][tu],L[0][tl];top=np.r_[np.arange(0,14),np.arange(16,30)]      # columns 14 and 15 end behind
    K=11;M=28;V=[*B];row=[np.arange(M)]
    for r in range(1,K):
        t=r/K;q=B*(1-t)+A[top]*t;row.append(np.arange(len(V),len(V)+M));V+=list(q)
    ia=np.arange(len(V),len(V)+30);V+=list(A);V=np.array(V,float);F=[]
    for r in range(K-1):F+=[[row[r][j],row[r][(j+1)%M],row[r+1][(j+1)%M],row[r+1][j]] for j in range(M)]
    for j in range(M):
        a,b=row[-1][j],row[-1][(j+1)%M]
        if j!=13:F.append([a,b,ia[top[(j+1)%M]],ia[top[j]]]);continue
        c=[ia[k] for k in(13,14,15,16)];m1=len(V);p,q=V[a],V[b];V=np.r_[V,[.55*V[c[1]]+.45*(p*.67+q*.33),.55*V[c[2]]+.45*(p*.33+q*.67)]];F+=[[a,b,m1+1,m1],[a,m1,c[1],c[0]],[m1,m1+1,c[2],c[1]],[m1+1,b,c[3],c[2]]]
    F=np.array(F);fx=np.zeros(len(V),bool);fx[row[0]]=True;fx[ia]=True;G=nbr(F,len(V));z=V[:,2]
    n0=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);c0=V[F].mean(1)
    if (n0*(c0-[0,0,0])*[1,1,0]).sum()<0:F=F[:,::-1]
    T=P['shirt'];cl=(T[0],tri(T[1]));Y=P['pants'];ys=(Y[0],tri(Y[1][:48*8]));free=~fx
    for it in range(8):
        V=np.where(fx[:,None],V,V+.5*(G@V-V));V=tuck(V,F,cl,1.5,free&(V[:,2]>73),4,-1,9.);V=tuck(V,F,ys,1.1,free&(V[:,2]<86),4,-1,9.)
    V=np.where(fx[:,None],V,V+.35*(G@V-V))
    D=dense(*torsoW(V,0.,1.));w=dense(L[2],L[3])[tl];wu=dense(U[2],U[3])[tu];D[row[0]]=w;D[ia]=wu
    for _ in range(14):D=np.where(fx[:,None],D,.5*D+.5*(G@D))
    return V,F,*top4(D)
