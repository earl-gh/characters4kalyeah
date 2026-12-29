"""weights and small cloth tools, shared by all parts"""
from fit import *
import collections
def lowpass(a,k):f=np.fft.rfft(a);f[k+1:]=0;return np.fft.irfft(f,len(a))
NM=names;IX={n:i for i,n in enumerate(NM)}
def W(d,n):      # weights: name -> array, at most four, sum one
    k=list(d);A=np.stack([np.broadcast_to(d[a],n) for a in k],1).astype(float);A[A<1e-3]=0;o=np.argsort(-A,1)[:,:4];w=np.take_along_axis(A,o,1);w/=w.sum(1)[:,None];wi=np.array([IX[a] for a in k])[o]
    if w.shape[1]<4:p=4-w.shape[1];w=np.c_[w,np.zeros((n,p))];wi=np.c_[wi,np.zeros((n,p),int)]
    return wi,w
SPN=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05'];SPZ=np.array([H[b][2] for b in SPN])
def spine(z):
    d={};z=np.asarray(z,float)
    for i,b in enumerate(SPN):lo=SPZ[i-1] if i else -1e9;hi=SPZ[i+1] if i<5 else 1e9;d[b]=np.where(z<=SPZ[i],1 if i==0 else np.clip((z-lo)/(SPZ[i]-lo),0,1),1 if i==5 else np.clip((hi-z)/(hi-SPZ[i]),0,1))
    return d
def torsoW(V,arm=1.,hip=1.,lift=1.):
    x,y,z=V.T;d=spine(z);n=len(V);rest=np.ones(n)
    for q,s in(('l',1),('r',-1)):
        X=x*s;c=sm((X-6)/8)*sm((z-107)/9)*.72*arm;u=sm((X-11.5)/5)*sm((z-101)/10)*(.30+.32*sm((X-14.5)/3.5))*arm*.72*(1-.55*sm((z-111)/6)*lift);t=sm((X+3)/6)*sm((79-z)/17)*(.55+.45*sm((-y+3)/9))*hip
        d['clavicle_'+q]=c*(1-u);d['upperarm_'+q]=u;d['thigh_'+q]=t;rest=rest-np.minimum(c*(1-u)+u+t,1)
    for b in SPN:d[b]=d[b]*np.clip(rest,0,1)
    return W(d,n)
def lip(V,F,loop,ins,d1=.22,d2=.9):
    """the edge of a cloth turns inward: two more rows. ins gives for each edge point the way into the inside"""
    n=len(V);L=len(loop);a=V[loop]+ins*d1;t=np.zeros_like(a);nb=collections.defaultdict(list)
    for f in F:
        for u,v in zip(f,np.roll(f,-1)):nb[u].append(v);nb[v].append(u)
    S=set(loop);back=np.array([np.mean([V[j] for j in nb[i] if j not in S] or [V[i]],0) for i in loop]);b=back+(V[loop]-back)*max(0,1-d2/np.linalg.norm(V[loop]-back,axis=1).mean())+ins*d1*1.6
    V2=np.r_[V,a,b];A=np.arange(L);G=np.r_[np.c_[loop,np.roll(loop,-1),n+np.roll(A,-1),n+A],np.c_[n+A,n+np.roll(A,-1),n+L+np.roll(A,-1),n+L+A]];return V2,np.r_[F,G]
def orient(V,F,out_):      # all faces look to the outside
    c=V[F].mean(1);n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);s=(n*out_(c)).sum(1)<0;F=F.copy();F[s]=F[s][:,::-1];return F
def orient2(V,F):
    """one direction for all faces, by neighbours. The first face (front waist) looks to the front"""
    E=collections.defaultdict(list);F=np.array(F)
    for i,f in enumerate(F):
        for x,y in zip(f,np.roll(f,-1)):E[tuple(sorted((x,y)))].append((i,x,y))
    fl=np.zeros(len(F),int);st=[0];fl[0]=1
    while st:
        i=st.pop();f=F[i][::fl[i]]
        for x,y in zip(f,np.roll(f,-1)):
            for k,u,v in E[tuple(sorted((x,y)))]:
                if k!=i and fl[k]==0:fl[k]=-1 if (u,v)==(x,y) else 1;st.append(k)
    assert (fl!=0).all();F=np.array([f[::s] for f,s in zip(F,fl)]);n=np.cross(V[F[0,2]]-V[F[0,0]],V[F[0,3]]-V[F[0,1]]);return F if n[1]<0 else F[:,::-1]
def tri(F):F=np.asarray(F);t=F[:,:3];q=F[F[:,3]>=0][:,[0,2,3]];return np.r_[t,q]
def near(P,V,T,k=24):
    """nearest point on a surface: point, outside direction, true when it lies on the open edge"""
    A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]];fn=nz(np.cross(B-A,C-A));vn=np.zeros_like(V);[np.add.at(vn,T[:,i],fn) for i in range(3)];vn=nz(vn)
    E=collections.Counter(tuple(sorted(e)) for f in T for e in zip(f,np.roll(f,-1)));bd=np.zeros(len(V),bool);bd[np.unique([e for e,c in E.items() if c==1] or [[0]])]=any(c==1 for c in E.values())
    ix=cKDTree((A+B+C)/3).query(P,k=k)[1];p=P[:,None];a,b,c=A[ix],B[ix],C[ix];ab,ac,ap=b-a,c-a,p-a;d1=(ab*ap).sum(-1);d2=(ac*ap).sum(-1);bp=p-b;d3=(ab*bp).sum(-1);d4=(ac*bp).sum(-1);cp=p-c;d5=(ab*cp).sum(-1);d6=(ac*cp).sum(-1);va=d3*d6-d5*d4;vb=d5*d2-d1*d6;vc=d1*d4-d3*d2;s_=va+vb+vc+1e-12;v=vb/s_;w=vc/s_
    e=lambda n,d:n/np.where(np.abs(d)<1e-12,1e-12,d)
    for m,vv,ww in(((va<=0)&(d4-d3>=0)&(d5-d6>=0),1-e(d4-d3,(d4-d3)+(d5-d6)),e(d4-d3,(d4-d3)+(d5-d6))),((vb<=0)&(d2>=0)&(d6<=0),0*v,e(d2,d2-d6)),((vc<=0)&(d1>=0)&(d3<=0),e(d1,d1-d3),0*v),((d6>=0)&(d5<=d6),0*v,0*v+1),((d3>=0)&(d4<=d3),0*v+1,0*v),((d1<=0)&(d2<=0),0*v,0*v)):v=np.where(m,vv,v);w=np.where(m,ww,w)
    Q=a+v[...,None]*ab+w[...,None]*ac;d=np.linalg.norm(P[:,None]-Q,axis=-1);j=d.argmin(1);r=np.arange(len(P));t=T[ix[r,j]];b3=np.stack([1-v[r,j]-w[r,j],v[r,j],w[r,j]],1);return Q[r,j],nz((vn[t]*b3[...,None]).sum(1)),(b3*bd[t]).sum(1)>.98
def tuck(V,F,cl,gap,mask,it=8,side=-1,reach=6,soft=False):
    """side -1: keep under the cloth, side 1: keep above it"""
    G=nbr(F,len(V));V=V.copy();CV,CT=cl
    for i in range(it):
        q,n,ed=near(V,CV,CT);d=((V-q)*n).sum(1);l=np.linalg.norm(V-q,axis=1);need=(gap-side*d);m=mask&(need>1e-4)&(l<reach)&~ed;D=np.where(m[:,None],n*side*need[:,None],0)
        if not m.any():break
        if soft:
            V=V+D
            if i<it-2:V=V+.3*(G@V-V)*mask[:,None]
            continue
        if i<it-2:        # the push fades out over the neighbours, the shape itself stays
            E=D
            for _ in range(3):E=np.where(m[:,None],D,(G@E)*.9)
            D=E*mask[:,None]
        V=V+D
    return V
def bodyW(V,F,lab,ne,arm,B_,HW_):
    """weights of the upper body: spine by height, collar bones, neck, and the arm along its own axis. Rings shared with head and arms take the same weights"""
    n=len(V);nb=len(NM);D=np.zeros((n,nb));d=spine(V[:,2])
    nk=sm((V[:,2]-113.5)/8)*sm(1-(np.hypot(V[:,0],V[:,1]-.3)-6)/6)
    for b in SPN:D[:,IX[b]]=d[b]
    D*=(1-nk)[:,None];D[:,IX['neck_01']]+=nk
    for q,s in(('l',1),('r',-1)):
        U,E_=H['upperarm_'+q],H['lowerarm_'+q];u=nz(E_-U);X=(V-U)@u;c=sm((V[:,0]*s-5.5)/8)*sm((V[:,2]-103)/9)*.66*(1-nk);D*=(1-c)[:,None];D[:,IX['clavicle_'+q]]+=c
        a=sm((X+3.6)/9.5)*sm((V[:,0]*s-10.5)/4.);D*=(1-a)[:,None];D[:,IX['upperarm_'+q]]+=a
    G=nbr(F,n)
    for _ in range(3):D=.5*D+.5*(G@D)
    ih,ib=ne[1],ne[0];D[ib]=0
    for c in range(4):np.add.at(D,(ib,np.array([IX.get(bn[i],0) for i in HW_[0][ih][:,c]])),HW_[1][ih][:,c])
    # soft change from the ring of the neck
    fx=np.zeros(n,bool);fx[ib]=True
    for _ in range(4):
        E=.5*D+.5*(G@D);k=sm((V[:,2]-111)/5)[:,None];D=np.where(fx[:,None],D,D*(1-k)+E*k)
    o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);return o,w/w.sum(1)[:,None]
def dense(wi,ww):
    D=np.zeros((len(wi),len(NM)));[np.add.at(D,(np.arange(len(wi)),wi[:,c]),ww[:,c]) for c in range(4)];return D
def top4(D):o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);return o,w/w.sum(1)[:,None]
def ride(V,F,SV,SW,k,it=5):
    """a cloth takes the bones of the skin under it, even over the neighbours. k 1 = all from the skin"""
    d,i=cKDTree(SV).query(V,k=4);w=1/(d+.3)**2;w/=w.sum(1)[:,None];M=(SW[i]*w[...,None]).sum(1);G=nbr(F,len(V))
    for _ in range(it):M=.5*M+.5*(G@M)
    return M*k[:,None]

def orient2t(V,F):
    """as orient2, faces may be triangles (-1 last). The face most in front looks to the front"""
    E=collections.defaultdict(list);F=np.array(F);L=[[int(a) for a in f if a>=0] for f in F]
    for i,f in enumerate(L):
        for x,y in zip(f,f[1:]+f[:1]):E[(min(x,y),max(x,y))].append((i,x,y))
    fl=np.zeros(len(F),int);nf=0
    while (fl==0).any():
        s0=np.where(fl==0)[0];c=np.array([V[L[i]].mean(0) for i in s0]);s=s0[np.argmin(c[:,1])];fl[s]=1;st=[s];cc=[s]
        while st:
            i=st.pop();f=L[i][::fl[i]]
            for x,y in zip(f,f[1:]+f[:1]):
                for k,u,v in E[(min(x,y),max(x,y))]:
                    if k!=i and fl[k]==0:fl[k]=-1 if (u,v)==(x,y) else 1;st.append(k);cc.append(k)
        p=V[L[s]];n=np.cross(p[1]-p[0],p[2]-p[0])*fl[s]
        if n[1]>0:fl[cc]*=-1
    return np.array([[*f[::s],*[-1]*(4-len(f))] for f,s in zip(L,fl)])
