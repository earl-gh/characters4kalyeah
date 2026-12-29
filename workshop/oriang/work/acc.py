"""worn things of Oriang, made the way of the prop skill: checked sash from the right shoulder to the left hip, plum collar, strap of the black bag.
Sash: a real folded cloth, laid along its own old path, with pleats that run along it. It has a front, a back and round rims, and lies on the shirt everywhere"""
from cloth import *
INFO={}
INFO={}
from scipy.interpolate import CubicSpline
FY,BY=-12.5,11.5
# both edges of the sash, read from the old model: x, y, z. Upper edge, then lower edge
PU=np.array([(-6.4,1.8,118),(-5.2,-8,112.8),(-1.0,-11,106.6),(3.8,FY,101.4),(9.6,FY,95.6),(14.6,-9,92.4),(17.3,-1,91.),(15.2,8,91.8),(9.2,BY,94.8),(3.4,BY,99.),(-1.8,BY,104.6),(-5.3,10,110.6),(-6.8,6.5,115.6)],float)
PL=np.array([(-12.6,1.6,115.4),(-11.0,-7.5,110.4),(-7.6,-11,104.),(-3.4,FY,96.4),(1.6,FY,88.),(7.2,-12.4,79.4),(15.2,-6.5,71.6),(16.4,3.4,70.6),(11.0,10.5,74.6),(4.8,BY,83.),(-1.4,BY,91.4),(-7.2,BY,101.),(-11.4,7.5,110.6)],float)
def cen(p):return np.c_[p[:,0]*.25,.6+p[:,1]*.18,np.minimum(p[:,2]-3*sm((p[:,2]-106)/9),110.5)]
def loopc(P,n):
    Q=np.r_[P,P[:1]];t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1)**.5)];return CubicSpline(t,Q,bc_type='periodic')(np.linspace(0,t[-1],n,False))
def ringsm(R,k,it=1):
    for _ in range(it):R=.25*np.roll(R,1,0)+.5*R+.25*np.roll(R,-1,0)
    return R
def sash(CL,P,path=None):
    """path: line of the bag strap. The sash lies over it in front and behind and rises a little there [the user decided this]"""
    SV,ST=CL;N=132;M=22;q=np.linspace(0,1,M+1);lo,hi=loopc(PL,N),loopc(PU,N);X=lo[:,None]*(1-q[None,:,None])+hi[:,None]*q[None,:,None];p=X.reshape(-1,3);c=cen(p);d=nz(p-c)
    Rs=ray(SV,ST,c,d,'near');Rs=np.where(np.isfinite(Rs)&(Rs>5),Rs,np.nan).reshape(N,M+1);Rg=ray(OV,OT[GY],c,d,'far').reshape(N,M+1)
    for j in range(M+1):Rs[:,j]=fillring(Rs[:,j])
    Rs=ringsm(Rs,0,3);Rs[:,1:-1]=.25*Rs[:,:-2]+.5*Rs[:,1:-1]+.25*Rs[:,2:];ex=np.where(np.isfinite(Rg),np.clip(Rg-Rs,.3,3.),np.nan)
    for j in range(M+1):ex[:,j]=fillring(ex[:,j]) if np.isfinite(ex[:,j]).sum()>3 else .5
    ex=ringsm(ex,0,8)
    for _ in range(4):ex[:,1:-1]=.25*ex[:,:-2]+.5*ex[:,1:-1]+.25*ex[:,2:]
    w=np.linalg.norm(hi-lo,axis=1)[:,None];a=np.linspace(0,2*np.pi,N,False)[:,None];print('sash width',w[::12,0].round(1),'over the shirt',ex.mean().round(2))
    ph=2*np.pi*(q[None]*4.4+.20*np.sin(a+.6)+.09*np.sin(3*a+1)+.20*np.sin(np.pi*q[None]*1.3+a));f=np.sin(ph);pl=(np.sign(f)*np.abs(f)**.8)*np.clip(w/15,.40,1)*.42*np.sin(np.pi*np.clip(q[None],.05,.95))**.5
    e=np.minimum(q,1-q)[None]*w;h=np.maximum(.62+ex*.75+pl,.62);h=.45+(h-.45)*sm((e+.35)/1.6)
    c,d=c.reshape(N,M+1,3),d.reshape(N,M+1,3);lo_=np.full_like(h,.12)
    if path is not None:
        q4=c+d*Rs[...,None];e_=cKDTree(path).query(q4.reshape(-1,3))[0].reshape(N,M+1);up=sm((2.6-e_)/1.6);h=np.maximum(h,h*(1-up)+np.maximum(h,1.15)*up);lo_=lo_+.68*up
    O=c+d*(Rs+h)[...,None];I_=c+d*(Rs+lo_)[...,None];ax=nz(O[:,-1]-O[:,0])
    ri=(O[:,-1]+I_[:,-1])/2+ax*.16;le=(O[:,0]+I_[:,0])/2-ax*.16;S=np.concatenate([O,ri[:,None],I_[:,::-1][:,::2],le[:,None]],1);K=S.shape[1];V=S.reshape(-1,3)
    F=np.array([[i*K+j,i*K+(j+1)%K,((i+1)%N)*K+(j+1)%K,((i+1)%N)*K+j] for i in range(N) for j in range(K)]);f=F[M//2];n=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if n@d[0,M//2]<0:F=F[:,::-1]
    INFO['sash']=dict(N=N,M=M,K=K,w=w[:,0]);return V,F
def collar(CL,NV):
    """rim of the plum shirt inside the neck of the cream shirt: rows from under the cream rim up to a rolled edge"""
    SV,ST=CL;n=44;rim=NV;t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[rim,rim[:1]],axis=0),axis=1))];rim=CubicSpline(t,np.r_[rim,rim[:1]],bc_type='periodic')(np.linspace(0,t[-1],n,False));c=rim.mean(0);d=nz((rim-c)*[1,1,0]);V=[]
    for k,(dr,dz) in enumerate(((-.95,-.60),(-.62,-.30),(-.48,.05),(-.55,.55),(-.80,.92),(-1.08,1.0),(-1.30,.78),(-1.36,.1),(-1.32,-1.2))):V.append(rim+d*dr+[0,0,dz])
    for k,(o_,g_) in enumerate(((1.9,1.15),(.7,.85))):      # its lower rows lie under the cream cloth, so no skin shows between the two shirts
        p_=rim+d*o_;p_[:,2]-=o_*.5
        for _ in range(3):q_,n_,e_=near(p_,SV,ST);p_=q_.copy();
        V[k]=q_-n_*g_
    V[2]=rim+d*-.42+[0,0,-.42]
    V=np.array(V).reshape(-1,3);F=np.array(grid(9,n));f=F[n*3];nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn[1]*0+nn[2]<0:F=F[:,::-1]
    return V,F
def ribbon(C,U,w,t,closed=False):
    """a flat strap with rounded rims: path C, outside direction U"""
    T=nz(np.gradient(C,axis=0));U=nz(U-(U*T).sum(1)[:,None]*T);B=np.cross(T,U);sec=[(-.5,0),(-.46,.38),(-.36,.5),(0,.54),(.36,.5),(.46,.38),(.5,0),(.44,-.4),(0,-.45),(-.44,-.4)];V=np.stack([C+B*(x*w)+U*(y*t) for x,y in sec],1);n,K=V.shape[:2];V=V.reshape(-1,3);F=[[i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j] for i in range(n-1) for j in range(K)]
    a=len(V);V=np.r_[V,C[:1],C[-1:]];F+=[[a,(j+1)%K,j,-1] for j in range(K)]+[[a+1,(n-1)*K+j,(n-1)*K+(j+1)%K,-1] for j in range(K)];F=np.array(F);f=F[3];nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@U[0]<0:F=np.array([[x for x in g[::-1] if x>=0]+[-1]*int((g<0).sum()) for g in F])
    return V,F,K
BAGA=-np.radians(106.)      # the bag hangs behind the right hip, the berry pouch keeps its place in front of it
def strap(CL,SS,bagtop):
    """from the bag over the left shoulder. It lies on the shirt all the way and runs under the sash in front and behind [the user decided this, the sheet shows it over the sash behind]"""
    SV,ST=CL;V2,T2=SS;pf,pb=bagtop;from scipy.interpolate import CubicSpline
    # a pulled strap is the shortest way: two fixed places on the shoulder and the two ends at the bag, between them it is a rubber band that slides on the cloth
    A0,A1=np.array([9.5,-1.6,117.2]),np.array([9.8,5.6,116.2]);WF=np.array([[3.0,-13,100.8],[-1.6,-13.5,93.5]]);WB=np.array([[1.2,13.5,97.5],[-5.,13.5,88.]])
    P1=np.array([pf,[pf[0]+.6,pf[1]-1.0,pf[2]+2.],[-9.8,-13.,84.5],WF[1],WF[0],[7.2,-8,111.5],A0,[9.8,2.,118.],A1,[7.6,9.5,111.],WB[0],WB[1],[-11.5,12.,80.],[pb[0]-.2,pb[1]+.4,pb[2]+1.6],pb]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P1,axis=0),axis=1))];cs=CubicSpline(t,P1);u=np.linspace(0,t[-1],160);C=cs(u);cen=np.array([0,.6,0])
    hold=np.zeros(len(C));hold[[0,1,2,-1,-2,-3]]=1
    for a_ in(A0,(A0+A1)/2+[0,0,1],A1):hold[np.linalg.norm(C-a_,axis=1).argmin()]=1
    for w_ in(*WF,*WB):hold[np.linalg.norm(C-w_,axis=1).argmin()]=.25
    home=C.copy();back0=C[:,1]>2;half=sm((C[:,1]-1)/3)
    for it in range(14):
        for _ in range(12):
            C[1:-1]+=.5*(1-hold[1:-1,None])*((C[:-2]+C[2:])/2-C[1:-1])
            C+=.05*(hold==.25)[:,None]*(home-C)
        c0=np.c_[C[:,0]*.25,cen[1]+C[:,1]*.18,np.minimum(C[:,2]-3*sm((C[:,2]-108)/8),111.)];d=nz(C-c0);rS=ray(SV,ST,c0,d,'near');rA=ray(V2,T2,c0,d,'far');rr=np.linalg.norm(C-c0,axis=1);on=sm((C[:,2]-77.5)/4.)*np.isfinite(rS);r=np.where(np.isfinite(rS),rS,0)+.30      # on the shirt it lies flat, toward the bag it hangs free
        r=np.maximum(r,rr)*(1-on)+r*on;h=r.copy()
        for _ in range(12):h=np.maximum(r,np.r_[h[:1],.25*h[:-2]+.5*h[1:-1]+.25*h[2:],h[-1:]])      # a tight strap bridges hollows
        C=c0+d*h[:,None]
    for _ in range(9):C[1:-1]=.25*C[:-2]+.5*C[1:-1]+.25*C[2:]
    U=d
    U=nz(U*[1,1,1]);return (*ribbon(C,U,1.6,.42),C)
def build(P,CL,H_,NECK):
    V,F=sash(CL,P);M=dense(*P['shirt'][2:4]);A=ride(V,F,P['shirt'][0],M,np.ones(len(V)),6);A/=A.sum(1)[:,None];P['sash']=(V,F,*top4(A))
    V,F=collar(CL,NECK);A=ride(V,F,np.r_[P['shirt'][0],P['chest'][0]],np.r_[M,dense(*P['chest'][2:4])],np.ones(len(V)),4);A/=A.sum(1)[:,None];P['collar']=(V,F,*top4(A))
    # where the bag hangs
    b=BAGA;o=np.array([np.sin(b),-np.cos(b),0]);side=np.array([np.cos(b),np.sin(b),0]);r=float(np.nanmax([ray(P['skirt2'][0],tri(P['skirt2'][1]),np.array([[0,-1.,z]]),(o+side*x)[None]/np.linalg.norm(o+side*x),'far')[0] for z in(66,70) for x in(-.2,0,.2)]));cb=np.array([0,-1.,68.6])+o*(r+2.5);INFO['bag']=dict(c=cb,o=o,side=side);print('bag at',cb.round(1),'side',side.round(2))
    top=cb+[0,0,6.4];pf,pb=top+side*4.75,top-side*4.75
    if pf[1]>pb[1]:pf,pb=pb,pf
    V,F,K,C=strap(CL,(P['sash'][0],tri(P['sash'][1])),(pf,pb));V1,F1=sash(CL,P,C);P['sash']=(V1,F1,*P['sash'][2:]);INFO['strap']=dict(K=K,n=len(C),C=C)
    A=ride(V,F,np.r_[P['shirt'][0]],M,np.ones(len(V)),8);A/=A.sum(1)[:,None]
    k=sm((86-V[:,2])/12)[:,None];Q=np.zeros_like(A);Q[:,IX['bag_01']]=1;A=A*(1-k)+Q*k;P['strap']=(V,F,*top4(A))
    b0=INFO['bag']['c']+[0,0,6.4];H_['bag_root']=b0+[0,0,3.];H_['bag_01']=b0;H_['bag_02']=INFO['bag']['c']-[0,0,2.]
