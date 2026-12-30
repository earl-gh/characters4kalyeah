"""Jopay: tee, denim shorts with one rolled cuff, rope, and the weights of the upper body. Clean nets on her ORIGINAL clothes"""
from fitj import *
import teej
from teej import radii
from scipy.interpolate import RegularGridInterpolator as RG
OV_=OV;SO=OT[COMP==2];HD=dict(np.load('headj.npz',allow_pickle=True))
R=lambda T,o,d,m='near':ray(OV_,T,np.atleast_2d(o),np.atleast_2d(d),m)
def lowpass(a,k):f=np.fft.rfft(a);f[k+1:]=0;return np.fft.irfft(f,len(a))
CYV=teej.CYT;CY=lambda z:0*np.asarray(z,float)+CYV;_r=None
def rad(a,z):
    """outline of the finished tee below the arms"""
    return _r(np.stack([np.clip(z,82,108),np.mod(a,2*np.pi)],-1))
def on(a,z,off=0):a,z=np.broadcast_arrays(np.asarray(a,float),np.asarray(z,float));r=rad(a,z)+off;return np.stack([np.sin(a)*r,CYV-np.cos(a)*r,z],-1)
def setrad(V,F):
    global _r
    zs=np.arange(82,109,1.);a,Q=radii(V,tri(F),zs,CYV,cap=30);_r=RG((zs,np.r_[a,2*np.pi]),np.c_[Q,Q[:,:1]],bounds_error=False,fill_value=None)
from scipy.interpolate import RBFInterpolator,PchipInterpolator as PC,CubicSpline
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
        X=x*s;c=sm((X-8)/9)*sm((z-116)/10)*.72*arm;u=sm((X-15)/6)*sm((z-109)/11)*(.30+.32*sm((X-18.5)/4))*arm*.72*(1-.55*sm((z-121)/7)*lift);t=sm((X+3.5)/7)*sm((83-z)/17)*(.55+.45*sm((-y+4)/11))*hip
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
import collections
def orient(V,F,out_):      # all faces look to the outside
    c=V[F].mean(1);n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);s=(n*out_(c)).sum(1)<0;F=F.copy();F[s]=F[s][:,::-1];return F
DRAPE=__import__('os').path.exists('drape.npz')
ZR=87.0      # height of the rope
def tank():
    V,F,lab,rg=teej.tee();global NT;a=np.arctan2(V[:,0],-(V[:,1]-CYV));k=np.exp(-((V[:,2]-ZR)/2.0)**2);low=(V[:,2]<104)
    if DRAPE:V=np.load('drape.npz')['V'].copy()      # hung on her body by drapej.py
    else:V[low]=V[low]-np.c_[np.sin(a),-np.cos(a),0*a][low]*(k*1.15)[low][:,None]
    NT=len(V);setrad(V,F);RG_.update(rg)
    OUT_=lambda c:c-np.c_[0*c[:,0],0*c[:,0]+1,np.minimum(c[:,2],110)];F=teej.orient2(V,F,OUT_)      # the way out must be known before the edge turns in
    nrm=np.zeros_like(V);fn=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);[np.add.at(nrm,F[:,i],fn) for i in range(4)];nrm=nz(nrm)
    for l in(rg['collar'],rg['cuff_l'],rg['cuff_r'],rg['hem']):V,F=lip(V,F,l,-nrm[l]*(1.5 if l is rg['collar'] else 1.9),.22,.9 if l is rg['collar'] else 1.5)
    F=teej.orient2(V,F,lambda c:c-np.c_[0*c[:,0],0*c[:,0]+1,np.minimum(c[:,2],110)]);wi,ww=torsoW(V);return V,F,wi,ww
RG_={}
SHN={}
def shorts():
    """waist rows, crotch, two legs. Each leg goes down INSIDE the cuff, turns at the bottom and comes up outside: a real rolled cuff in one net"""
    HW=22;n=2*HW;CJ_=5;a=np.arange(n)*2*np.pi/n;V=[];F=[];zc=67.6;zz=[88,85.5,83.2,81,79,77.2,75.6,74,72.4,71];ip=lambda z,*v:np.interp(-z,[-88,-82,-78,-75,-72,-70],v)
    sg=lambda v,p=2.35:np.sign(v)*np.abs(v)**(2/p);rows=[]
    for z in zz:
        rx,f,b=ip(z,15.6,17.3,18.6,19.4,20.1,20.6),ip(z,10.6,11.9,12.7,12.8,12.4,12.0),ip(z,11.6,13.6,14.6,14.8,14.6,14.2);c,s_=np.cos(a),np.sin(a);rows.append(list(range(len(V),len(V)+n)));V+=list(np.c_[rx*sg(s_),1.-np.where(c>0,f,b)*sg(c),np.full(n,z)-np.where(z<72,.8,0)*np.abs(c)**8])
    for r in range(len(zz)-1):F+=[[rows[r][j],rows[r][(j+1)%n],rows[r+1][(j+1)%n],rows[r+1][j]] for j in range(n)]
    SHN['waist']=len(F);f0,b0=V[rows[-1][0]],V[rows[-1][HW]];c=[]
    for k in range(1,CJ_+1):t=k/(CJ_+1);p=b0+(f0-b0)*t;p[2]=zc+(p[2]-zc)*abs(2*t-1)**2.4;c.append(len(V));V.append(p)
    m=HW+1+CJ_;ae=np.linspace(0,2*np.pi,m,False)-(2*np.pi*HW/m-np.pi)/2;cx,cy=12.5,1.2;ZT=lambda x:63.9+(np.abs(x)-3.2)/18.4*2.3;ZB=lambda x:60.1+(np.abs(x)-3.4)/18.*2.0;SHN['z']=(60.1,63.9)
    vs=np.array([.15,.4,.65,.9]);RC=[]
    for v in vs:
        r_=[]
        for s in(1,-1):
            d=np.c_[np.sin(ae)*s,-np.cos(ae),0*ae];x=cx+9.2*np.sin(ae);z=ZT(x)*(1-v)+ZB(x)*v;h=ray(OV,SO[OV[SO].mean(1)[:,0]*s>0],np.c_[np.full(m,cx*s),np.full(m,cy),z]+d*30,-d,'near');r=30-h;r[(r<5)|(r>13)]=np.nan;r_.append(r)
        r_=np.nanmean(r_,0);k=np.isfinite(r_);r_=np.interp(ae,ae[k],r_[k],period=2*np.pi);RC.append(lowpass(r_,4))
    RC=np.array(RC);print('cuff radius',RC.mean(1).round(1),'front/out/back/in',RC.mean(0)[[0,m//4,m//2,3*m//4]].round(1));RC=np.repeat(RC.mean(0)[None],4,0);rc=lambda v:np.array([np.interp(v,vs,RC[:,j]) for j in range(m)]);SHN['cols']=m;SHN['first']=len(V);SHN['rings']=[]
    for s in(1,-1):
        half=[rows[-1][j%n] for j in range(0,HW+1)] if s==1 else [rows[-1][j%n] for j in range(n,HW-1,-1)];L=half+c;P0=np.array([V[i] for i in L]);pr=L;NL=4;SHN['NL']=NL;rr=[]
        def ring(P):
            nonlocal pr
            q=list(range(len(V),len(V)+m));V.extend(P);F.extend([[pr[j],pr[(j+1)%m],q[(j+1)%m],q[j]] for j in range(m)]);pr=q;rr.append(q)
        at=lambda r_,v,dz=0.:(lambda x,y:np.c_[x*s,y,ZT(x)*(1-v)+ZB(x)*v+dz])(cx+r_*np.sin(ae),cy-r_*np.cos(ae))
        H1=at(rc(.1)-.55,.10)
        for r in range(1,NL+1):
            t=r/NL;e=t**.85;P=P0*(1-t)+H1*t;P[:,:2]=P0[:,:2]*(1-e)+H1[:,:2]*e;P[HW+1:,0]=P0[HW+1:,0]*(1-t**.6)+H1[HW+1:,0]*t**.6;ring(P)
        for v in(.40,.68,.93):ring(at(rc(v)-.85,v))
        ring(at(rc(.9)-.42,1.03));ring(at(rc(.9)+.05,1.0))
        for v in(.86,.60,.34,.10):ring(at(rc(v)+.16+.10*np.sin(np.pi*v)+.05*np.sin(3*ae+s+v),v))
        ring(at(rc(.1)+.02,-.02));ring(at(rc(.1)-.42,.03))
    V=np.array(V);F=np.array(F);G=nbr(F,len(V));fx=np.zeros(len(V),bool);fx[rows[0]]=True
    for rr in SHN['rings']:pass
    nv=(len(V)-SHN['first'])//2
    for q in(0,1):b=SHN['first']+q*nv;fx[b+(NL-1)*m:b+nv]=True
    for _ in range(14):V=np.where(fx[:,None],V,V+.4*(G@V-V))
    F=orient2(V,F)
    from stick import stick
    free=~fx;k=sm((80-V[:,2])/3)*free
    for _ in range(3):
        V=stick(V,F,OV_,SO,k,rounds=4,even=2)
        for _ in range(3):V=np.where((free&(V[:,2]<82))[:,None],V+.35*(G@V-V),V)
    V=stick(V,F,OV_,SO,k,rounds=4,even=2);
    for _ in range(2):V=np.where(free[:,None],V+.3*(G@V-V),V)
    SHN['n0']=len(V)
    x,y,z=V.T;t=sm((83-z)/17);L=sm((x+3.5)/7);wi,ww=W({'pelvis':1-t,'thigh_l':t*L,'thigh_r':t*(1-L)},len(V));return V,F,wi,ww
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
def tubeuv(n,m,rep,L0=0):return np.c_[np.tile(np.arange(n),m)*rep/n+L0,np.repeat(np.arange(m),n)/m]
def rope():
    """a tight cord round the waist, two strands, a flat knot in front with two ends"""
    n=96;a=np.arange(n)*2*np.pi/n;z=ZR+.35*np.cos(a)*-1;c=on(a,z,-.42);P=[];
    def tube(C,r,m=8,cl=True,ph=0,tw=0):
        n=len(C);t=nz(np.roll(C,-1,0)-np.roll(C,1,0)) if cl else nz(np.gradient(C,axis=0));u=nz(np.cross(t,[0,0,1.])+1e-6);v=np.cross(t,u);r=np.broadcast_to(r,n);V=np.concatenate([C+np.outer(np.cos(x)*r,1*np.ones(1))*u+np.outer(np.sin(x)*r,np.ones(1))*v for x in 2*np.pi*np.arange(m)/m]);F=[[j*n+i,j*n+(i+1)%n,((j+1)%m)*n+(i+1)%n,((j+1)%m)*n+i] for j in range(m) for i in range(n if cl else n-1)];UV=np.c_[np.tile(np.arange(n)/n,m),np.repeat(np.arange(m)/m,n)];return V,orient(V,np.array(F),lambda c_:c_-C[cKDTree(C).query(c_)[1]]),UV
    V,F,_=tube(c,.75);VV=[V];FF=[F];UU=[tubeuv(n,8,60)];k0=c[0]+[0,-.75,0]
    def add(C,r,cl=False):V,F,_=tube(np.array(C),r,8,cl);FF.append(F+sum(len(v) for v in VV));VV.append(V);UU.append(tubeuv(len(C),8,4.2*len(C)/12))
    t=np.linspace(0,2*np.pi,20,False);add(np.c_[1.25*np.cos(t),0*t-.15*np.cos(2*t),.95*np.sin(t)]+k0,.52,True)
    for s,l,b in((1,8.2,1.7),(-1,7.2,-1.9)):
        t=np.linspace(0,1,12);C=np.c_[b*t**.8+.5*s,-.35-.0*t,-l*t]+k0;ot=on(np.arctan2(C[:,0],12.),C[:,2],1.05);C[:,1]=np.minimum(ot[:,1],C[:,1]*0+ot[:,1]);add(C,np.r_[np.full(9,.42),.62,.62,.5])
    V=np.concatenate(VV);F=np.concatenate(FF);wi,ww=torsoW(V,0,1.);global ROPEUV;ROPEUV=np.concatenate(UU);return V,F,wi,ww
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
    nk=sm((V[:,2]-131)/9)*sm(1-(np.hypot(V[:,0],V[:,1]-3)-7)/6)
    for b in SPN:D[:,IX[b]]=d[b]
    D*=(1-nk)[:,None];D[:,IX['neck_01']]+=nk
    for q,s in(('l',1),('r',-1)):
        U,E_=H['upperarm_'+q],H['lowerarm_'+q];u=nz(E_-U);X=(V-U)@u;c=sm((V[:,0]*s-7.5)/9)*sm((V[:,2]-112)/10)*.66*(1-nk);D*=(1-c)[:,None];D[:,IX['clavicle_'+q]]+=c
        a=sm((X+4.4)/11.)*sm((V[:,0]*s-13.5)/5.);D*=(1-a)[:,None];D[:,IX['upperarm_'+q]]+=a
    G=nbr(F,n)
    for _ in range(3):D=.5*D+.5*(G@D)
    ih,ib=ne[1],ne[0];D[ib]=0
    for c in range(4):np.add.at(D,(ib,np.array([IX.get(bn[i],0) for i in HW_[0][ih][:,c]])),HW_[1][ih][:,c])
    # soft change from the ring of the neck
    fx=np.zeros(n,bool);fx[ib]=True
    for _ in range(4):
        E=.5*D+.5*(G@D);k=sm((V[:,2]-128)/5)[:,None];D=np.where(fx[:,None],D,D*(1-k)+E*k)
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
    k=sm((z-127)/4)*sm((142.5-z)/3)*(1-sm((-U[:,1]-4.5)/2)*sm((z-139)/2))*(np.hypot(U[:,0],U[:,1]-3)<12.5)
    for _ in range(9):U=U+.5*k[:,None]*(G@U-U);U=U-.26*k[:,None]*(G@U-U)
    U=U[m];return U[:n],U[n:]
def build():
    from stick import stick
    from upperj import upper
    from skin import slimneck
    B_=body();HV=slimneck(HD['V']);HF=HD['F']
    kf_=(np.where(B_['leg'][1]>=0,B_['leg'][0][B_['leg'][1]][...,2],0)<84).all(1)
    V,F,lab,ne,arm=upper(HV,HF,{q:B_['arm_'+q][:2] for q in 'lr'});V,HV=neckjoin(V,F,HV,HF,ne);HD['V']=HV;wi,ww=bodyW(V,F,lab,ne,arm,B_,(HD['wi'],HD['ww']))
    for q in 'lr':
        A=list(B_['arm_'+q]);w2=np.array([[IX.get(bn[i],0) for i in r] for r in A[2]]);D=dense(w2,A[3]);U,E_=H['upperarm_'+q],H['lowerarm_'+q];X=(A[0]-U)@nz(E_-U);s=1 if q=='l' else -1;a=sm((X+4.4)/11.)*sm((A[0][:,0]*s-13.5)/5.);near_=(X<11);DU=np.zeros_like(D);DU[:,IX['clavicle_'+q]]=.66;DU[:,IX['spine_05']]=.34
        D=np.where(near_[:,None],D*a[:,None]+DU*(1-a)[:,None],D);A[2],A[3]=top4(D);B_['arm_'+q]=tuple(A);ib,ia=arm[q];wi[ib],ww[ib]=A[2][ia],A[3][ia]
    P={'upper':(V,F,wi,ww)};SD=dense(wi,ww);SV=np.r_[V,B_['arm_l'][0],B_['arm_r'][0]];SK=np.r_[SD,dense(*B_['arm_l'][2:4]),dense(*B_['arm_r'][2:4])]
    T=tank();TV=T[0];TW_=dense(*torsoW(TV,0.,1.));k=sm((TV[:,2]-97)/9);M=TW_*(1-k)[:,None]+ride(TV,T[1],SV,SK,k);G=nbr(T[1],len(TV))
    for _ in range(4):M=.5*M+.5*(G@M)
    M=M/M.sum(1)[:,None];T=(TV,T[1],*top4(M));TF=T[1][(T[1]<NT).all(1)];cl=(TV[:NT],tri(TF));P['tank']=T
    # the tee lies on the skin of the shoulder, the skin stays under it
    A=list(P['upper']);A[0]=tuck(A[0],A[1],cl,.42,~np.isin(lab,['neck','arml','armr']),8,-1,4.);P['upper']=tuple(A)
    for q in 'lr':
        A=list(B_['arm_'+q]);s=1 if q=='l' else -1;X=(A[0]-H['upperarm_'+q])@AXJ[q];A[0]=tuck(A[0],A[1],cl,.55,X<10.5,6,-1,5.);ib,ia=arm[q];U_=P['upper'][0];U_[ib]=A[0][ia];B_['arm_'+q]=tuple(A)
    Y=list(shorts());Y[0]=tuck(Y[0],Y[1],cl,.75,(Y[0][:,2]>79.5)&(np.arange(len(Y[0]))<SHN['first']),14);P['shorts']=tuple(Y);P['rope']=rope()
    A=list(B_['leg']);nl=(len(P['shorts'][1])-SHN['waist'])//2;ys=(P['shorts'][0],tri(np.concatenate([P['shorts'][1][:SHN['waist']]]+[P['shorts'][1][SHN['waist']+q_*nl:][:SHN['cols']*(SHN['NL']+3)] for q_ in(0,1)])));A[0]=tuck(A[0],A[1],ys,.8,A[0][:,2]>61.5,14,-1,7.);B_['leg']=tuple(A)
    P.update(B_);P['head']=(HV,HF,HD['wi'],HD['ww']);P['_seam']=dict(neck=ne,arm=arm);return P
AXJ={q:nz(H['lowerarm_'+q]-H['upperarm_'+q]) for q in 'lr'}
COLV=dict(tank=(.5,.25,.62),shorts=(.3,.4,.58),rope=(.75,.6,.38),strap=(.9,.72,.2),sole_l=(.5,.3,.6),sole_r=(.5,.3,.6))
def show(P,fn):
    from mj import out
    VV=[];FF=[];C=[];o=0
    for p,q in P.items():VV.append(q[0]);FF.append(np.where(q[1]>=0,q[1]+o,-1));C.append(np.tile(COLV.get(p,(.78,.58,.45)),(len(q[0]),1)));o+=len(q[0])
    out(fn,np.concatenate(VV),np.concatenate(FF),np.concatenate(C))
HIP=(2.3,.94)
def narrow(V):
    """the hip joints of the original sit .77 of a thigh apart, on the first three heroes .44 to .53. Both legs go in as a whole, with sandals and joints, the pelvis and the clothes over it follow in one soft line up to the waist, and the seat is a little less deep"""
    V=np.array(V,float);x,y,z=V.T;u=np.abs(x);A=1-np.log1p(np.exp((1-u/5.5)/.12))*.12;A=np.clip(A,0,1);B=sm((97-z)/23);k=sm((z-63)/8)*sm((97-z)/12)
    return np.c_[x-np.sign(x)*HIP[0]*A*B,1.+(y-1.)*(1-(1-HIP[1])*k),z]
SH_=3.7
ARMB=('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')
def lift(V):
    """the shoulder joints of the original sit at .84 of the torso, on the first three heroes at .86 to .94. The whole arm with sleeve, hand and armpit goes up as one, the side of the chest follows in a soft line, and the top of the shoulder rises less, so it does not look pulled up"""
    V=np.array(V,float);x,y,z=V.T;u=np.abs(x);z0=H0Z;k=sm((u-9.5)/8.5)*np.maximum(sm((z-86)/19),sm((u-18)/4))*(1-.62*sm((z-z0+1)/9))
    return np.c_[x,y,z+SH_*k]
if __name__=='__main__':
    import pickle
    P=build();SEAMS=P.pop('_seam')
    if not DRAPE:pickle.dump(dict(P=P,H={k:np.array(v) for k,v in H.items()},NT=NT,RG=RG_),open('pre.pkl','wb'))
    for k_ in P:P[k_]=(narrow(P[k_][0]),*P[k_][1:])
    H0Z=float(H['upperarm_l'][2])
    for k_ in('tank','upper','arm_l','arm_r'):P[k_]=(lift(P[k_][0]),*P[k_][1:])
    for k_ in H:H[k_]=narrow(np.array(H[k_],float)[None])[0] if k_.split('_')[0] in('thigh','calf','foot','ball','pelvis') else H[k_]
    for k_ in MP:
        if k_.split('_')[0] in('foot','ball','calf','thigh'):MP[k_]=(MP[k_][0],narrow(np.array(MP[k_][1],float)[None])[0],MP[k_][2])
    for k_ in H:
        if k_.split('_')[0] in ARMB:H[k_]=np.array(H[k_],float)+[0,0,SH_]
    for k_ in MP:
        if k_.split('_')[0] in ARMB:MP[k_]=(MP[k_][0],np.array(MP[k_][1],float)+[0,0,SH_],MP[k_][2])
    pickle.dump(dict(P=P,FI=FI,LMAP=LMAP,ROPEUV=ROPEUV,H=H,RH=RH,KH=KH,names=names,MP=MP,SHN=SHN,NT=NT,RG=RG_,SEAMS=SEAMS,HV=HD['V']),open('parts.pkl','wb'));show(P,'c1.json');print({k:len(v[0]) for k,v in P.items()})
