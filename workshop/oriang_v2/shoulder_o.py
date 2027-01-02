"""Her shoulders: joint in and up, a full round shoulder on top, along the line of the sheet. One smooth field for joints, skin, shirt, sash and strap, so the layers keep their order. lift(Q) changes the loaded parts.pkl
The joints stood as wide as on a hero of 165 cm and the cloth fell straight from the neck, so the arms seemed to hang on the chest."""
import numpy as np
sm=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
JS,JE=np.array([-1.7,0,1.25]),np.array([-.8,0,.75])      # way of the shoulder joint and of elbow and hand, left side
# top line of the shirt on the sheet, mean of both sides, front and back (shtrace.py)
TX=np.array([8.,10.,12.,13.5,15.,16.5,18.,19.5,21.,22.5,24.]);TZ=np.array([0,0,115.3,114.3,113.4,112.3,110.1,108.1,106.3,104.7,102.9])
def field(H):
    U,E=np.array(H['upperarm_l']),np.array(H['lowerarm_l']);L=E-U;ll=L@L;sl=L[0]/-L[2]
    def f(P,top=None):
        P=np.asarray(P,float);s=np.where(P[:,0]<0,-1.,1.);p=P*np.c_[s,np.ones(len(P)),np.ones(len(P))];x,z=p[:,0],p[:,2]
        xa=U[0]+(U[2]-z)*sl;w=sm((x-(xa-11))/5)*sm((x-5.5)/7.5);t=np.clip((p-U)@L/ll,0,1)[:,None];d=(JS*(1-t)+JE*t)*w[:,None];d[:,0]*=sm((x-10)/4.5)      # sash and strap beside the neck keep their place
        if top is not None:q=p+d;d[:,2]+=np.interp(q[:,0],*top)*sm((q[:,2]-101.5)/9.)*sm((q[:,0]-7)/5)
        return P+d*np.c_[s,np.ones(len(P)),np.ones(len(P))]
    return f
def closer(Q,H,rep=True):
    """the sleeve comes closer to the arm toward its hem, as on the finished heroes. On her it stood off more and more, like a cape"""
    for q,s in(('l',1),('r',-1)):
        U,E=np.array(H['upperarm_'+q],float),np.array(H['lowerarm_'+q],float);L=np.linalg.norm(E-U);ax=(E-U)/L;up=np.array([0,0,1.])-ax*ax[2];up/=np.linalg.norm(up)
        for k in('tank','psl_'+q):
            a=list(Q['P'][k]);V=np.asarray(a[0],float);g=V-U;t=g@ax/L;c=np.outer(t*L,ax);d=g-c;r=np.linalg.norm(d,axis=1);h=d@up/np.maximum(r,1e-6);m=(V[:,0]*s>U[0]*s)&(r<16)&(t<1.2)
            lim=(FULL if k=='tank' else FULL-.75);R=np.interp(t,TT,lim*L/22.);k_=sm((h+.15)/.6)*sm((t-.12)/.2)*m
            if k!='tank':k_=k_*(1-sm((t-.58)/.14))
            n=np.where(r>R,R+(r-R)*.25,r);sh=(n-r)*k_
            if k=='tank':      # the turned in edge goes the same way as the cloth over it, so the lining never comes out
                NT=Q['NT'];from scipy.spatial import cKDTree as K_;D_,i_=K_(V[:NT]).query(V[NT:],k=4);w_=1/(D_+.05)**2;sh[NT:]=(sh[:NT][i_]*w_).sum(1)/w_.sum(1)
            V=V+d/np.maximum(r,1e-6)[:,None]*sh[:,None];print('  ',k,q,'closer to the arm by up to',(-sh).max().round(2));a[0]=V;Q['P'][k]=tuple(a)
        for k in('arm_'+q,'chest'):      # skin inside the shirt at the armpit, never seen: a little slimmer, so a raised arm stays inside
            a=list(Q['P'][k]);V=np.asarray(a[0],float);g=V-U;t=g@ax/L;d=g-np.outer(t*L,ax);r=np.linalg.norm(d,axis=1);h=d@up/np.maximum(r,1e-6)
            k_=(.16+.46*sm((.1-h)/.6))*sm((.35-h)/.6)*(1-sm((t-.6)/.25))*sm((V[:,0]*s-8)/4)*(1-sm((r-5.)/3.));a[0]=V-d*k_[:,None];Q['P'][k]=tuple(a)
TT=np.array([.1,.3,.45,.6,.8]);FULL=np.array([5.2,4.75,4.55,4.5,4.5])
def topline(V,xs):return np.array([max(V[np.abs(V[:,0]-x)<.35][:,2].max(),V[np.abs(V[:,0]+x)<.35][:,2].max()) for x in xs])
def under(Q,H):
    """hidden skin at the armpit lies about 2.5 cm under the shirt, and the turned in edge of the sleeve takes the bones of the cloth over it"""
    from scipy.spatial import cKDTree as K_
    a=list(Q['P']['tank']);V=np.asarray(a[0],float);F=np.asarray(a[1]);NT=Q['NT'];F=F[(F<NT).all(1)];n=np.zeros((NT,3))
    for i,j,k in((0,1,2),(0,2,3)):
        m=np.cross(V[F[:,j]]-V[F[:,i]],V[F[:,k]]-V[F[:,i]])
        for c in range(4):np.add.at(n,F[:,c],m)
    n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];T=K_(V[:NT])
    if (n[:,0]*V[:NT,0]).sum()<0:n=-n
    U,E=np.array(H['upperarm_l'],float),np.array(H['lowerarm_l'],float);ax=(E-U)/((E-U)@(E-U))
    for k in('chest','arm_l','arm_r'):
        b=list(Q['P'][k]);X=np.asarray(b[0],float);X0=X.copy();M=np.c_[np.where(X[:,0]<0,-1.,1.),np.ones((len(X),2))];p=X*M;t=(p-U)@ax
        w=sm((p[:,0]-7.5)/3)*sm((p[:,2]-86)/4)*sm((109-p[:,2])/4)*(1-sm((t-.5)/.14))
        for _ in range(5):
            d,i=T.query(X,k=6);q=1/(d+.2)**2;q/=q.sum(1)[:,None];N=(n[i]*q[...,None]).sum(1);N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];dep=(((V[i]-X[:,None])*N[:,None]).sum(2)*q).sum(1);X=X-N*(np.clip(2.9-dep,0,2.4)*w*.7)[:,None]
        print('  ',k,'armpit skin deeper by up to',np.linalg.norm(X-X0,axis=1).max().round(2));b[0]=X;Q['P'][k]=tuple(b)
    WI,WW=np.array(a[2])[:NT],np.array(a[3],float)[:NT];nb=max(int(WI.max()),max(int(np.max(Q['P'][k][2])) for k in('chest','arm_l','arm_r','psl_l','psl_r')))+1;DS=np.zeros((NT,nb))
    for c in range(4):np.add.at(DS,(np.arange(NT),WI[:,c]),WW[:,c])
    for k in('chest','arm_l','arm_r'):
        b=list(Q['P'][k]);X=np.asarray(b[0],float);p=X*np.c_[np.where(X[:,0]<0,-1.,1.),np.ones((len(X),2))];t=(p-U)@ax;D=np.zeros((len(X),nb));wi,ww=np.array(b[2]),np.array(b[3],float)
        for c in range(4):np.add.at(D,(np.arange(len(X)),wi[:,c]),ww[:,c])
        m=sm((p[:,0]-9)/3)*sm((114-p[:,2])/3)*(1-sm((t-.22)/.25))
        d,i=T.query(X,k=5);q=1/(d+.3)**2;q/=q.sum(1)[:,None];S=(DS[i]*q[...,None]).sum(1);D=D*(1-m)[:,None]+S*m[:,None]
        o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);w/=w.sum(1)[:,None];wi[:]=o;b[2]=wi;b[3]=w.astype(np.asarray(b[3]).dtype);Q['P'][k]=tuple(b)
    wi,ww=np.array(a[2]),np.array(a[3]);s=np.where(np.abs(V[NT:,0])>15)[0]+NT;i=T.query(V[s])[1];wi[s],ww[s]=wi[i],ww[i];
    ns=n[i];c=V[s]-V[i];h=-(c*ns).sum(1);deep=h>np.median(h);V[s]-=ns*np.where(deep,np.clip(1.0-h,0,.7),0)[:,None];a[0]=V;print('   lining of the sleeves deeper at',deep.sum(),'points, was',np.round([h[~deep].mean(),h[deep].mean()],2))
    for q in'lr':      # the purple sleeve is a tube on the arm: arm bones only, no ribs, so it never tears at the armpit
        b=list(Q['P']['psl_'+q]);wi_,ww_=np.array(b[2]),np.array(b[3],float);nm=list(Q['names']);ok=np.array([('arm' in x or 'hand' in x) and x.endswith('_'+q) for x in nm]);g=np.where(ok[wi_],ww_,0);z=g.sum(1)<.05;g[z]=0;wi_[z,0]=nm.index('upperarm_'+q);g[z,0]=1;b[2],b[3]=wi_,(g/g.sum(1)[:,None]).astype(np.asarray(b[3]).dtype);Q['P']['psl_'+q]=tuple(b)
    a[2],a[3]=wi,ww;Q['P']['tank']=tuple(a)
def sub(Q):
    V=np.asarray(Q['P']['tank'][0]);F_=np.asarray(Q['P']['tank'][1]);F_=F_[(F_<Q['NT']).all(1)&(F_>=0).all(1)];g=np.linspace(0,1,6);a,b=[q.ravel() for q in np.meshgrid(g,g)];W=np.c_[(1-a)*(1-b),a*(1-b),a*b,(1-a)*b];V=(W[None,:,:,None]*V[F_][:,None]).sum(2).reshape(-1,3);V=V[V[:,2]>95];return V
def lift(Q):
    H=Q['H'];f=field(H);V=sub(Q);xs=np.arange(7,25,1.);dz=np.zeros(len(xs));tg=np.interp(xs,TX[2:],TZ[2:])+1.7*np.exp(-((xs-15.5)/3.)**2)
    for _ in range(25):
        e=np.where(xs>=12,tg-topline(f(V,(xs,dz)),xs),0);e[xs<12]=e[xs>=12][0]*sm((xs[xs<12]-7)/5);dz=np.clip(dz+.5*e,-.3,4.4);dz=np.convolve(np.pad(dz,2,'edge'),[.1,.22,.36,.22,.1],'valid')
    print('shoulder: top of the shirt was',topline(V,TX[2:]).round(1),'sheet',TZ[2:],'now',topline(f(V,(xs,dz)),TX[2:]).round(1),'lift',dz.round(1))
    for k,v in list(Q['P'].items()):
        if k in('head','hair','scalp'):continue
        a=list(v);o=np.asarray(a[0],float);a[0]=f(o,(xs,dz));m=np.linalg.norm(a[0]-o,axis=1).max();Q['P'][k]=tuple(a) if isinstance(v,tuple) else a
        if m>.02:print('  ',k,'moved up to',m.round(1))
    for q,s in(('l',1),('r',-1)):
        M=np.array([s,1,1]);U,E=np.array(H['upperarm_'+q],float),np.array(H['lowerarm_'+q],float)
        for n in list(H):
            b=n[:-2]
            if not n.endswith('_'+q):continue
            if b.startswith('upperarm'):t=(np.array(H[n])-U)@(E-U)/((E-U)@(E-U));d=JS*(1-t)+JE*t
            elif b.startswith(('lowerarm','hand','thumb','index','middle','ring','pinky')):d=JE
            else:continue
            H[n]=np.array(H[n],float)+d*M
            if n in Q.get('MP',{}) :
                a,j,R=Q['MP'][n];Q['MP'][n]=(a,np.array(j,float)+d*M,R)
    closer(Q,H);under(Q,H);V=sub(Q);print('   top line in the end',topline(V,TX[2:]).round(1))
    return Q
if __name__=='__main__':
    import pickle;Q=pickle.load(open('parts.pkl','rb'));lift(Q)
    for a,b in(('upperarm_l','lowerarm_l'),('lowerarm_l','hand_l')):print(a,Q['H'][a].round(1),np.linalg.norm(Q['H'][a]-Q['H'][b]).round(1))
    U,E=Q['H']['upperarm_l'],Q['H']['lowerarm_l'];L=np.linalg.norm(E-U);ax=(E-U)/L;up=np.array([0,0,1.])-ax*ax[2];up/=np.linalg.norm(up)
    for k in('tank','psl_l','arm_l','chest'):
        V=np.asarray(Q['P'][k][0]);g=V-U;t=g@ax/L;d=g-np.outer(t*L,ax);r=np.linalg.norm(d,axis=1);o=(d@up>.8*r)&(V[:,0]>6);print(k,'top off the arm axis',[(x.round(1),r[o&(np.abs(t-x)<.07)].min().round(1),r[o&(np.abs(t-x)<.07)].max().round(1)) for x in np.arange(-.2,1.,.1) if (o&(np.abs(t-x)<.07)).any()])
