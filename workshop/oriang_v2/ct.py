"""tools for cloth and body, taken over from the fourth hero: nets, weights, edges, contact. Heights and widths are put on Oriang's own"""
from fit import *
import collections
from lp import loops
from scipy.interpolate import RegularGridInterpolator as RG,PchipInterpolator as PC,CubicSpline
R_=lambda T,o,d,m="near":ray(OV,T,np.atleast_2d(o),np.atleast_2d(d),m)
NM=names;IX={n:i for i,n in enumerate(NM)}
def lowpass(a,k):f=np.fft.rfft(a);f[k+1:]=0;return np.fft.irfft(f,len(a))
def W(d,n):      # weights: name -> array, at most four, sum one
    k=list(d);A=np.stack([np.broadcast_to(d[a],n) for a in k],1).astype(float);A[A<1e-3]=0;o=np.argsort(-A,1)[:,:4];w=np.take_along_axis(A,o,1);w/=w.sum(1)[:,None];wi=np.array([IX[a] for a in k])[o]
    if w.shape[1]<4:p=4-w.shape[1];w=np.c_[w,np.zeros((n,p))];wi=np.c_[wi,np.zeros((n,p),int)]
    return wi,w
SPN=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05'];SPZ=np.array([H[b][2] for b in SPN])
def spine(z):
    d={};z=np.asarray(z,float)
    for i,b in enumerate(SPN):lo=SPZ[i-1] if i else -1e9;hi=SPZ[i+1] if i<5 else 1e9;d[b]=np.where(z<=SPZ[i],1 if i==0 else np.clip((z-lo)/(SPZ[i]-lo),0,1),1 if i==5 else np.clip((hi-z)/(hi-SPZ[i]),0,1))
    return d
UZ=16.9;UX=18.2/15.7      # the shoulder of the fourth hero sits 16.9 higher and 1.16 wider
def torsoW(V,arm=1.,hip=1.,lift=1.):
    x,y,z=V.T;d=spine(z);n=len(V);rest=np.ones(n)
    for q,s in(('l',1),('r',-1)):
        X=x*s*UX;zz=z+UZ;c=sm((X-8)/9)*sm((zz-116)/10)*.72*arm;u=sm((X-15)/6)*sm((zz-109)/11)*(.30+.32*sm((X-18.5)/4))*arm*.72*(1-.55*sm((zz-121)/7)*lift);t=sm((X+3.5)/7)*sm((83-z)/17)*(.55+.45*sm((-y+4)/11))*hip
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
def curve(P,t):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))];return CubicSpline(s,np.r_[P,P[:1]],bc_type='periodic')(np.asarray(t)%1*s[-1])
def orient2(V,F,want):
    E=collections.defaultdict(list)
    for i,f in enumerate(F):
        for x,y in zip(f,np.roll(f,-1)):E[tuple(sorted((x,y)))].append((i,x,y))
    fl=np.zeros(len(F),int);st=[0];fl[0]=1
    while st:
        i=st.pop();f=F[i][::fl[i]]
        for x,y in zip(f,np.roll(f,-1)):
            for k,u,v in E[tuple(sorted((x,y)))]:
                if k!=i and fl[k]==0:fl[k]=-1 if (u,v)==(x,y) else 1;st.append(k)
    assert (fl!=0).all();F=np.array([f[::s] for f,s in zip(F,fl)]);c=V[F].mean(1);n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);return F if (n*want(c)).sum()>0 else F[:,::-1]
def radii(TV,TT,zs,cy,n=96,cap=24):
    a=np.arange(n)*2*np.pi/n;R=[]
    for z in zs:
        d=np.c_[np.sin(a),-np.cos(a),0*a];o=np.c_[0*a,np.full(n,cy),np.full(n,z)];r=ray(TV,TT,o,d,'near');r[r>cap]=np.nan;k=np.isfinite(r);r=np.interp(a,a[k],r[k],period=2*np.pi);r=(r+r[(-np.arange(n))%n])/2;f=np.fft.rfft(r);f[6:]=0;R.append(np.fft.irfft(f,n))
    R=np.array(R)
    for _ in range(3):R[1:-1]=.25*R[:-2]+.5*R[1:-1]+.25*R[2:]
    return a,R
def orient_front(V,F):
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
def orient(V,F,out_):      # all faces look to the outside
    c=V[F].mean(1);n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);s=(n*out_(c)).sum(1)<0;F=F.copy();F[s]=F[s][:,::-1];return F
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
    nk=sm((V[:,2]-(131-17.9))/9)*sm(1-(np.hypot(V[:,0],V[:,1]-0)-6.3)/6)
    for b in SPN:D[:,IX[b]]=d[b]
    D*=(1-nk)[:,None];D[:,IX['neck_01']]+=nk
    for q,s in(('l',1),('r',-1)):
        U,E_=H['upperarm_'+q],H['lowerarm_'+q];u=nz(E_-U);X=(V-U)@u;c=sm((V[:,0]*s*UX-7.5)/9)*sm((V[:,2]+UZ-112)/10)*.66*(1-nk);D*=(1-c)[:,None];D[:,IX['clavicle_'+q]]+=c
        a=sm((X+4.4)/11.)*sm((V[:,0]*s*UX-13.5)/5.);D*=(1-a)[:,None];D[:,IX['upperarm_'+q]]+=a
    G=nbr(F,n)
    for _ in range(3):D=.5*D+.5*(G@D)
    ih,ib=ne[1],ne[0];D[ib]=0
    for c in range(4):np.add.at(D,(ib,np.array([IX.get(bn[i],0) for i in HW_[0][ih][:,c]])),HW_[1][ih][:,c])
    # soft change from the ring of the neck
    fx=np.zeros(n,bool);fx[ib]=True
    for _ in range(4):
        E=.5*D+.5*(G@D);k=sm((V[:,2]-110)/5)[:,None];D=np.where(fx[:,None],D,D*(1-k)+E*k)
    o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);return o,w/w.sum(1)[:,None]
def dense(wi,ww):
    D=np.zeros((len(wi),len(NM)));[np.add.at(D,(np.arange(len(wi)),wi[:,c]),ww[:,c]) for c in range(4)];return D
def top4(D):o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);return o,w/w.sum(1)[:,None]
def ride(V,F,SV,SW,k,it=5):
    """a cloth takes the bones of the skin under it, even over the neighbours. k 1 = all from the skin"""
    d,i=cKDTree(SV).query(V,k=4);w=1/(d+.3)**2;w/=w.sum(1)[:,None];M=(SW[i]*w[...,None]).sum(1);G=nbr(F,len(V))
    for _ in range(it):M=.5*M+.5*(G@M)
    return M*k[:,None]
def neckjoin(V,F,HV,HF,ne):
    """head and body run into each other in one soft line: the shared ring moves with both"""
    ib,ih=ne;n=len(V);U=np.r_[V,HV];m=np.arange(len(U));m[n+ih]=ib;A=np.concatenate([F,np.where(HF>=0,HF+n,-1)]);A=np.where(A>=0,m[A],-1);G=nbr(A,len(U));z=U[:,2]
    k=sm((z-109)/4)*sm((122.-z)/3)*(1-sm((-U[:,1]-6.5)/2)*sm((z-118.5)/2))*(np.hypot(U[:,0],U[:,1]-0)<11)
    for _ in range(9):U=U+.5*k[:,None]*(G@U-U);U=U-.26*k[:,None]*(G@U-U)
    U=U[m];return U[:n],U[n:]
def tubeuv(n,m,rep,L0=0):return np.c_[np.tile(np.arange(n),m)*rep/n+L0,np.repeat(np.arange(m),n)/m]
def upper(HV,HF,arms,OI,TS_):
    """HV,HF head; arms: q -> (V,F). returns V,F, neck: (ids here, ids head), arm: q -> (ids here, ids arm)"""
    TS=TS_;OV=OI;tr=lambda F:np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
    nl=[l for l in loops(HF) if HV[l][:,2].max()<120][0];k=np.argmin(HV[nl][:,1]);nl=np.roll(nl,-k)
    if HV[nl[1],0]<0:nl=np.r_[nl[:1],nl[1:][::-1]]      # front middle first, then to his left side
    n=len(nl);assert n==14;ty=[3,1,3,1,3,1,3];ty=ty+ty[::-1];N=sum(ty);NV=HV[nl]
    V=[];F=[];lab=[]
    def add(p,l):V.append(np.asarray(p,float));lab.append(l);return len(V)-1
    ne=[add(p,'neck') for p in NV]
    # columns: j=0 front middle, 15 back middle
    j=np.arange(N);a=j*2*np.pi/N;h=N//2;side=lambda j:min(j%N,N-j%N)
    C0,C1=5,10;R0=2;HR=5;TOP=2      # hole from column 5 to 10 and row 2 to 7, then 2 rows over the shoulder
    Rn=R0+HR+TOP
    fz=84+(np.array([99,102.5,106,109.5,113,116.5,120,123.5,126.5,129])-99)*.90;bz=84+(np.array([99,102.5,106.5,110.5,114.5,118.5,122.5,126.5,130,133.])-99)*.90
    sx=np.array([15.3,15.2,15,15,15.5,16.5,17.5,17.5,14.,10.])*.86;sz=84+(np.array([99,102,105,108,112,118,124,128,131.5,134.])-99)*.90
    fy=np.array([-12.5,-12.3,-12,-11.5,-11,-10.3,-9,-7.5,-5.5,-4.5])*.88;by=np.array([12,12,12,12.2,12.4,12.5,12.3,12,11.5,10.5])*.86
    P=np.full((Rn+1,N),-1);
    for r in range(Rn+1):
        for c in range(N):
            s=side(c);sg=1 if c<=h else -1;
            if C0<s<C1 and R0<r<R0+HR:continue
            t=s*np.pi/h;S_,C_=np.sin(t),np.cos(t);w=S_**1.6;mz=fz[r] if C_>0 else bz[r];my=fy[r] if C_>0 else by[r];y0=.3
            x=sx[r]*np.abs(S_)**.75;y=y0+(my-y0)*np.abs(C_)**.75;z=mz*(1-w)+sz[r]*w
            P[r,c]=add([x*sg,y,z],'grid')
    for r in range(Rn):
        for c in range(N):
            d=(c+1)%N;s,e=sorted((side(c),side(d)))
            if C0<=s and e<=C1 and R0<=r<R0+HR:continue
            F.append([P[r,c],P[r,d],P[r+1,d],P[r+1,c]])
    # from 30 columns to the 14 points of the neck, only quads
    c=0
    for i,t in enumerate(ty):
        b0,b1=ne[i],ne[(i+1)%n];T=[P[Rn,(c+x)%N] for x in range(t+1)]
        if t==1:F.append([T[0],T[1],b1,b0])
        else:
            m1,m2=(add((V[T[x]]*.45+(V[b0]*(1-f)+V[b1]*f)*.55),'mid') for x,f in((1,.3),(2,.7)));F+=[[m1,m2,b1,b0],[T[0],T[1],m1,b0],[T[1],T[2],m2,m1],[T[2],T[3],b1,m2]]
        c+=t
    arm={}
    for q,s in(('l',1),('r',-1)):
        AV,AF=arms[q];al=loops(AF)[0];cl=[(c if s==1 else (N-c)%N) for c in range(N)];
        hl=[P[R0,cl[c]] for c in range(C0,C1)]+[P[r,cl[C1]] for r in range(R0,R0+HR)]+[P[R0+HR,cl[c]] for c in range(C1,C0,-1)]+[P[r,cl[C0]] for r in range(R0+HR,R0,-1)];hp=np.array([V[i] for i in hl]);A=AV[al]
        nz_=lambda p:(p-p.mean(0))/np.linalg.norm(p-p.mean(0),axis=1).mean();best=min(((np.linalg.norm(nz_(hp)-nz_(np.roll(A[::d],k,0)),axis=1).sum(),k,d) for k in range(20) for d in(1,-1)));al=np.roll(al[::best[2]],best[1]);A=AV[al];print('arm',q,'turn error',round(best[0]/20,2))
        ro=[hl]
        for f in(.27,.52,.76):ro.append([add(hp[i]*(1-f)+A[i]*f,'bridge') for i in range(20)])
        ro.append([add(p,'arm'+q) for p in A]);arm[q]=(np.array(ro[-1]),al)
        for u,v in zip(ro,ro[1:]):F+=[[u[i],u[(i+1)%20],v[(i+1)%20],v[i]] for i in range(20)]
    V=np.array(V);F=np.array(F);lab=np.array(lab)
    # one direction for all faces, by neighbours
    E=collections.defaultdict(list)
    for i,f in enumerate(F):
        for x,y in zip(f,np.roll(f,-1)):E[tuple(sorted((x,y)))].append((i,x,y))
    fl=np.zeros(len(F),int);st=[0];fl[0]=1
    while st:
        i=st.pop();f=F[i][::fl[i]]
        for x,y in zip(f,np.roll(f,-1)):
            for k,u,v in E[tuple(sorted((x,y)))]:
                if k!=i and fl[k]==0:fl[k]=-1 if (u,v)==(x,y) else 1;st.append(k)
    assert (fl!=0).all();F=np.array([f[::s] for f,s in zip(F,fl)]);i=np.where((np.abs(V[F].mean(1)[:,0])<3.5)&(V[F].mean(1)[:,1]<-5))[0][0];n_=np.cross(V[F[i,2]]-V[F[i,0]],V[F[i,3]]-V[F[i,1]])
    if n_[1]>0:F=F[:,::-1]
    G=nbr(F,len(V));fx=np.isin(lab,['neck','arml','armr']);low=np.zeros(len(V),bool);low[P[0]]=True;tt=tr(F);m_=np.array([-1,1,1]);pr=cKDTree(V*m_).query(V)[1]
    def norm(V):
        o=np.zeros_like(V);k=np.cross(V[tt[:,1]]-V[tt[:,0]],V[tt[:,2]]-V[tt[:,0]]);[np.add.at(o,tt[:,i],k) for i in range(3)];return nz(o)
    TN=nz(np.cross(OV[TS[:,1]]-OV[TS[:,0]],OV[TS[:,2]]-OV[TS[:,0]]));tree=cKDTree(OV[TS].mean(1));IT=60
    for it in range(IT):
        L=G@V-V;V=V+np.where(fx[:,None],0,np.where(low[:,None],L*[1,1,0],L))*.5
        n_=norm(V);q=closest(OV,TS,V,40);q2=closest(OV,TS,V*m_,40)*m_;ok=lambda q,mm:((TN[tree.query(q*mm)[1]]*mm*n_).sum(1)>.2)
        o1,o2=ok(q,np.ones(3)),ok(q2,m_);D=((q-V)*o1[:,None]+(q2-V)*o2[:,None])/np.maximum(o1*1.+o2,1)[:,None];V=V+np.where(fx[:,None],0,D)*(.9 if it<IT-1 else 1);V=np.where(fx[:,None],V,(V+V[pr]*m_)/2)
        V[low,2]=84
    return V,F,lab,(np.array(ne),nl),arm
AXJ={q:nz(H['lowerarm_'+q]-H['upperarm_'+q]) for q in 'lr'}
