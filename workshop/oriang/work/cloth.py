"""clothes of Oriang as clean nets of quads on the surface of the ORIGINAL clothes: cream shirt, plum sleeves and collar, pants with rolled cuffs, two skirts.
Every rim is folded in, every cloth has an inside where a camera can look"""
from wearq import *
from stick import stick
from lp import loops
C0=OV[OT].mean(1);LB=np.load('lab.npz');CR,GY=LB['cream'],LB['gray'];TT=lambda k:OT[k]
def rays(T,o,d,m='far'):return ray(OV,T,np.asarray(o,float),np.asarray(d,float),m)
def fillring(r):
    k=np.isfinite(r);n=len(r);return np.interp(np.arange(n),np.where(k)[0],r[k],period=n) if k.sum()>2 else np.full(n,np.nan)
def fillcol(R):
    for j in range(R.shape[1]):
        k=np.isfinite(R[:,j])
        if k.any():R[:,j]=np.interp(np.arange(len(R)),np.where(k)[0],R[k,j])
    return R
def grid(nr,n,base=0,close=True):
    return [[base+r*n+j,base+r*n+(j+1)%n,base+(r+1)*n+(j+1)%n,base+(r+1)*n+j] for r in range(nr-1) for j in range(n if close else n-1)]
def weld(P):
    V=[];F=[];W0=[];W1=[];o=0
    for p in P:V.append(p[0]);F.append(np.where(p[1]>=0,p[1]+o,-1));W0.append(p[2]);W1.append(p[3]);o+=len(p[0])
    return np.concatenate(V),np.concatenate(F),np.concatenate(W0),np.concatenate(W1)
# ---------------- shirt: the net of the tee with real sleeves and hems, moved to this body and pulled onto the old cream cloth
def shirt():
    V,F,wi,ww,_=part('shirt');W0=V.copy();V=move(V,wi,ww)
    for q,s in(('l',1),('r',-1)):pass
    x,y,z=V.T;az=np.arctan2(x,-(y-0));hem=np.interp(np.abs(az),[0,np.pi/2,np.pi],[70.6,71.2,72.6]);z0=V[:,2].min();core=sm((17-np.abs(x))/2.5)*sm((104-z)/3)
    V[:,2]=z+core*(np.interp(z,[z0,101],[0,1])*(z*0+101)+(1-np.interp(z,[z0,101],[0,1]))*hem-z)
    T=tri(F);G=nbr(F,len(V));n=np.zeros_like(V);k=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);[np.add.at(n,T[:,i],k) for i in range(3)];n=nz(n)
    # inside rows of the hems look the other way: they follow the outside
    U=[H['upperarm_l'],H['upperarm_r']];E_=[H['lowerarm_l'],H['lowerarm_r']];ref=np.c_[0*x,0*x,np.minimum(V[:,2],110)]
    for u,e in zip(U,E_):
        d=nz(e-u);t=(V-u)@d;m=(np.sign(V[:,0])==np.sign(u[0]))&(np.abs(V[:,0])>17);ref[m]=u+t[m,None]*d
    inner=((V-ref)*n).sum(1)<0;L=loops(F);inn=np.zeros(len(V),bool)
    for l in L:inn[l]=True
    for _ in range(2):inn|=(G@inn.astype(float)>0)&inner
    c=V[np.where(F>=0,F,F[:,:1])].mean(1);cut=np.zeros(len(F),bool)
    for u,e in zip(U,E_):d=nz(e-u);cut|=(np.sign(c[:,0])==np.sign(u[0]))&(np.abs(c[:,0])>17)&((c-u)@d>12.9)      # the closed end of the template sleeve goes, a real opening comes
    ci=np.where(cut)[0];pv=collections.defaultdict(list)
    for k,f in enumerate(ci):
        for a in F[f]:
            if a>=0:pv[a].append(k)
    ij=np.array([(l[0],b) for l in pv.values() for b in l]);cc=__import__('scipy.sparse.csgraph',fromlist=['x']).connected_components(sp.coo_matrix((np.ones(len(ij)),(ij[:,0],ij[:,1])),(len(ci),len(ci))),directed=False)[1];big=np.argsort(-np.bincount(cc))[:2];cut[ci[~np.isin(cc,big)]]=False
    F=F[~cut]
    for _ in range(6):      # no single face stays hanging at the new opening
        E=collections.Counter(tuple(sorted(e)) for f in F for e in zip([a for a in f if a>=0],np.roll([a for a in f if a>=0],-1)));cf=V[np.where(F>=0,F,F[:,:1])].mean(1);b=np.array([sum(E[tuple(sorted(e))]==1 for e in zip([a for a in f if a>=0],np.roll([a for a in f if a>=0],-1))) for f in F]);k=(b>=2)&(np.maximum((cf-U[0])@nz(E_[0]-U[0]),(cf-U[1])@nz(E_[1]-U[1]))>11.3)
        if not k.any():break
        F=F[~k]
    us=np.unique(F[F>=0]);mp=np.full(len(V)+1,-1);mp[us]=np.arange(len(us));F=np.where(F>=0,mp[F],-1);V,wi,ww,inn=V[us],wi[us],ww[us],inn[us];L=loops(F);inn[:]=False
    for l in L:
        if len(l) in(22,42):inn[l]=True
    print('shirt',len(V),'inner',inn.sum(),[ (len(l),V[l].mean(0).round(0).tolist()) for l in L])
    return V,F,wi,ww,inn
def arm_axis(q):return H['upperarm_'+q],H['lowerarm_'+q],H['hand_'+q]
# ---------------- plum sleeves: bunched up at the elbow
def sleeves(armW,SHl):
    out={};N=32;an=np.arange(N)*2*np.pi/N;R={}
    ts=np.linspace(.30,1.13,24)
    def frame(q,t):
        U,E,W=arm_axis(q);L=np.linalg.norm(E-U);d1,d2=nz(E-U),nz(W-E);k=sm((t-.88)/.24);c=np.where(t<1,1,0)*(U+d1*L*t)+np.where(t<1,0,1)*(E+d2*L*(t-1));d=nz(d1*(1-k)+d2*k);s=1 if q=='l' else -1;a=nz(np.cross(d,[0,1,0]))*s;b=nz(np.cross(d,a))*s;return c,d,a,b
    for q,T in(('l',TT(COMP==9)),('r',TT(COMP==10))):
        r=[]
        for t in ts:
            c,d,a,b=frame(q,t);D=np.outer(np.cos(an),a)+np.outer(np.sin(an),b);r.append(rays(T,np.tile(c,(N,1)),D))
        R[q]=np.array(r)
    M=np.nanmean([R['l'],R['r']],0);M=np.where((M>4)&(M<10),M,np.nan);
    for i in range(len(M)):
        if np.isfinite(M[i]).sum()>8:M[i]=fillring(M[i])
    M=fillcol(M);M=np.array([lowpass(m,3) for m in M])
    for _ in range(2):M[1:-1]=.25*M[:-2]+.5*M[1:-1]+.25*M[2:]
    print('sleeve radius',M.mean(1).round(1).tolist())
    nr=64;tt=np.linspace(ts[0],ts[-1],nr)
    for q in 'lr':
        s=1 if q=='l' else -1;V=[]
        rr=np.array([[np.interp(t,ts,M[:,j]) for j in range(N)] for t in tt])
        # soft rolls of pushed up cloth: they lean, meet and split like in the picture, more near the elbow
        u=(tt-ts[0])/(ts[-1]-ts[0]);A=.46*sm((u-.15)/.4)*(1-.35*sm((u-.93)/.07));ph=2*np.pi*(u[:,None]**1.25*4.3+.62*np.sin(an[None]+.9*s)+.20*np.sin(2*an[None]+1.9*s+2*u[:,None]));w=np.sin(ph);fold=(np.sign(w)*np.abs(w)**.8)*A[:,None]*(.58+.42*np.sin(an[None]*2+1.3*s+5.*u[:,None]))
        rr=np.maximum(rr,5.0)+fold+.1+.35*sm((u[:,None]-.35)/.3)*sm((.98-u[:,None])/.2)
        for i,t in enumerate(tt):
            c,d,a,b=frame(q,t);V.append(c+(np.outer(np.cos(an),a)+np.outer(np.sin(an),b))*rr[i][:,None])
        # both ends turn inside, the cuff grips the forearm
        c,d,a,b=frame(q,tt[-1]);D=np.outer(np.cos(an),a)+np.outer(np.sin(an),b);e=rr[-1][:,None]
        for k,(dr,dt) in enumerate(((-.35,.32),(-.85,.25),(-1.0,-.6),(-1.0,-2.6))):V.append(c+D*(e+dr)+d*dt)
        V=np.array(V);n0=len(V);V=V.reshape(-1,3);F=np.array(grid(n0,N));f=F[0];nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]);c=frame(q,tt[0])[0]
        if nn@(V[f[0]]-c)<0:F=F[:,::-1]
        SV,SW=armW[q];M_=ride(V,F,SV,SW,np.ones(len(V)),3);out['sleeve_'+q]=(V,F,*top4(M_))
    return out
# ---------------- pants
PSH={}
def pants(legW):
    n=48;HW=24;J=8;m=HW+1+J;a=np.arange(n)*2*np.pi/n;T1=TT(COMP==1);V=[];F=[];zz=[79,77,75,73,70.5,68,65.5,63,60.8];rows=[]
    d=np.c_[np.sin(a),-np.cos(a),0*a]
    RR=[fillring(rays(T1,np.c_[0*a,0*a-1,0*a+z],d)) for z in(72,70,68,66,63,60.8)];RR=np.array([lowpass((r+r[(-np.arange(n))%n])/2,5) for r in RR])
    for z in zz:
        r=np.array([np.interp(-z,[-72,-70,-68,-66,-63,-60.8],RR[:,j]) for j in range(n)]);r=np.minimum(r*np.interp(z,[60,72,79],[1,.98,.93]),13.8 if z>70 else 99);rows.append(list(range(len(V),len(V)+n)));V+=list(np.c_[r*d[:,0],-1+r*d[:,1],np.full(n,z)])
    for r in range(len(zz)-1):F+=[[rows[r][j],rows[r][(j+1)%n],rows[r+1][(j+1)%n],rows[r+1][j]] for j in range(n)]
    f0,b0=V[rows[-1][0]].copy(),V[rows[-1][HW]].copy();zc=55.5;c=[]
    for k in range(1,J+1):t=k/(J+1);p=b0+(f0-b0)*t;p[2]=zc+(p[2]-zc)*abs(2*t-1)**2.2;c.append(len(V));V.append(p)
    ae=np.linspace(0,2*np.pi,m,False)-(2*np.pi*HW/m-np.pi)/2;ang=ae
    fr=[]
    Z=np.array([52.,49,46,43,40.5,38,35.5,33,30.5,28,26,24.2,22.6,21.4]);CZ=np.array([22.2,21.7,20.6,19.2,17.8,16.4,15.2])
    for s,q in((1,'l'),(-1,'r')):
        A=[H['foot_'+q],H['calf_'+q],H['thigh_'+q]];sel=T1[C0[COMP==1][:,0]*s>0]
        def ax(z):z=np.asarray(z,float);up=z>A[1][2];t1=(z-A[0][2])/(A[1][2]-A[0][2]);t2=(z-A[1][2])/(A[2][2]-A[1][2]);return np.where(up[:,None],A[1]+(A[2]-A[1])*t2[:,None],A[0]+(A[1]-A[0])*t1[:,None])
        def rad(z):
            o=ax([z])[0];return rays(sel,np.tile(o,(m,1)),np.c_[np.sin(ae)*s,-np.cos(ae),0*ae])
        zs=np.arange(15,56,1.);R=np.array([rad(z) for z in zs]);
        for i in range(len(R)):
            if np.isfinite(R[i]).sum()>m*.5:R[i]=fillring(np.where(R[i]>13.5,np.nan,R[i]))
        R=fillcol(R);R=np.array([lowpass(r,7) for r in R]);
        R[1:-1]=.2*R[:-2]+.6*R[1:-1]+.2*R[2:]
        rz=lambda z:np.array([np.interp(z,zs,R[:,j]) for j in range(m)])
        lo=rz(23.5)
        half=[rows[-1][j%n] for j in range(0,HW+1)] if s==1 else [rows[-1][j%n] for j in range(n,HW-1,-1)];L=half+c;pr=L;rr=[]
        def ring(P):
            nonlocal pr
            i=list(range(len(V),len(V)+m));V.extend(P);F.extend([[pr[j],pr[(j+1)%m],i[(j+1)%m],i[j]] for j in range(m)]);pr=i;rr.append(i)
        at=lambda r,z,dz=0:(lambda o:np.c_[o[:,0]+r*np.sin(ae)*s,o[:,1]-r*np.cos(ae),np.full(m,z)+dz])(np.tile(ax([z])[0],(m,1)))
        for z in Z:u=sm((29.-z)/5.);r_=rz(max(z,23.2));ring(at(r_*(1-u)+np.minimum(r_,lo+.05)*u-.25*u,z))
        # rolled cuff: the cloth goes on down inside, turns at the bottom and comes up outside as a soft roll
        ph=.35*np.sin(ae+1.*s)+.2*np.sin(2*ae+.6*s)
        for z,g in((20.2,-.5),(17.6,-.55),(16.0,-.55)):ring(at(rz(z)*0+np.minimum(rz(z),lo+1.0)+g-.6,z,ph*.4))
        for z,g in((15.0,-.15),(14.7,.35),(15.5,.85),(17.0,1.02),(18.6,.98),(20.2,.95),(21.6,.85),(22.4,.45),(22.3,-.10),(21.2,-.45)):ring(at(np.maximum(np.minimum(rz(min(max(z,16.),20.3)),lo+1.6),lo+.25)+g-.35,z,ph*sm((z-14.)/6)))      # the roll lies outside the leg all the way round
        fr.append(rr)
    V=np.array(V);F=np.array(F);G=nbr(F,len(V));fx=np.zeros(len(V),bool);fx[rows[0]]=True
    for rr in fr:
        for i in rr[2:]:fx[i]=True
    for _ in range(26):V=np.where(fx[:,None],V,V+.45*(G@V-V))
    F=orient2(V,F);x,y,z=V.T
    D=np.zeros((len(V),len(NM)));t=sm((78-z)/18);l=sm((x+3)/6);D[:,IX['pelvis']]=1-t;D[:,IX['thigh_l']]=t*l;D[:,IX['thigh_r']]=t*(1-l)
    M=ride(V,F,legW[0],legW[1],np.ones(len(V)),6);k=sm((58-z)/9)[:,None];M=M/np.maximum(M.sum(1),1e-9)[:,None];D=D*(1-k)+M*k
    # the cuff goes with the shin alone, never with the foot
    for q in 'lr':
        f=D[:,IX['foot_'+q]]+D[:,IX['ball_'+q]];D[:,IX['foot_'+q]]=D[:,IX['ball_'+q]]=0;D[:,IX['calf_twist_01_'+q]]+=f
    PSH.update(cols=m,rings=fr,waist=(len(zz)-1)*n);return V,F,*top4(D)
# ---------------- skirts: two layers, each with an inside
C8=['f','fl','l','bl','b','br','r','fr']
def skirtW(V):
    a=np.arctan2(V[:,0],-(V[:,1]+1));p=(a/(2*np.pi)*8)%8;i0=np.floor(p).astype(int)%8;f=p-np.floor(p);D=np.zeros((len(V),len(NM)));z=V[:,2];hp=sm((z-73)/5);u=(76.3-z)/12.4;j=np.clip(u,0,2);j0=np.minimum(np.floor(j).astype(int),1);g=sm(np.clip(j-j0,0,1));r=np.arange(len(V))
    for i,w in((i0,1-f),((i0+1)%8,f)):
        for jj,wj in((j0,1-g),(j0+1,g)):
            np.add.at(D,(r,np.array([[IX[f'skirt_{c}_0{k+1}'] for k in range(3)] for c in C8])[i,jj]),w*wj*(1-hp))
    D[:,IX['pelvis']]+=hp;return D
def skirt(k,top,rtop,n,nr,z0,smo=1):
    T=TT(COMP==k);a=np.arange(n)*2*np.pi/n;d=np.c_[np.sin(a),-np.cos(a),0*a];o=lambda z:np.c_[0*a,0*a-1,np.full(n,z)];zs=np.arange(z0,75,.5);R=np.array([rays(T,o(z),d) for z in zs]);ok=np.isfinite(R)&(R>9)
    hem=np.array([zs[ok[:,j]].min() if ok[:,j].any() else np.nan for j in range(n)]);hem=fillring(np.where(hem>z0+14,np.nan,hem));hem=lowpass(hem,14);R[~ok]=np.nan;R=fillcol(R);R=np.array([lowpass(r,26) for r in R])
    for _ in range(smo):R[1:-1]=.25*R[:-2]+.5*R[1:-1]+.25*R[2:]
    ztop=[zs[ok[:,j]].max() for j in range(n)];zt=np.percentile(ztop,10)-.5;V=[];t=np.linspace(0,1,nr)**.95
    for u in t:
        z=top+(hem-top)*u;r=np.array([np.interp(min(z[j],zt),zs,R[:,j]) for j in range(n)]);up=sm((z-zt)/(top-zt+1e-6)) if top>zt else 0*z;r=r*(1-up)+np.minimum(r,rtop(a))*up;V.append(np.c_[r*d[:,0],-1+r*d[:,1],z])
    V=np.array(V);n1=nz(np.cross(np.roll(V,-1,1)-np.roll(V,1,1),np.gradient(V,axis=0)));sg=np.sign((n1*d[None]).sum(-1).mean());n1*=sg
    # rim: rounded edge, then the inside goes up again
    e=V[-1];dn=nz(V[-1]-V[-2]);W=[*V,e+dn*.22-n1[-1]*.18,e+dn*.05-n1[-1]*.42]
    for i in range(nr-2,-1,-3):W.append(V[i]-n1[i]*.42)
    W=np.array(W);nR=len(W);W=W.reshape(-1,3);F=orient2(W,np.array(grid(nR,n)))
    f=F[0];nn=np.cross(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])
    if nn@(W[f[0]]*[1,1,0])<0:F=F[:,::-1]
    print('skirt',k,'hem',hem.min().round(1),hem.max().round(1),'points',len(W),'first inside row',nr+1);return W,F,dict(n=n,nr=nr,rows=nR)
