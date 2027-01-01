"""fine pointed locks on top of the hair net: they cross the edge of the hair, lie on the skin with their ends and break the one long rim. The sculpt cannot make them, it rounds everything thinner than 0.3 cm.
each: way round the head or x, height; half width. Quads, closed, root inside the hair"""
import pickle,numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as PC
from scipy import ndimage as nd
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);YC=-2.
def front(x,z,y=-14.):return np.degrees(np.arctan2(x,-(y-YC)))
L=[]
def A(P,w,**k):L.append(('x',P,w,k))
def R(P,w,**k):L.append(('a',P,w,k))
# front, traced from the sheet (x,z): long locks from the part to a pointed end, slim ones between them, skin between the ends
A([(-3.9,147.9),(-5.9,145),(-7.5,141.8),(-8.8,138.6),(-9.7,135.6),(-10.2,132.4)],1.25,lay=.05)
A([(-3.1,147.9),(-4.7,145),(-6.0,142),(-7.3,139.2),(-8.5,136.8),(-9.2,134.6)],1.25,lay=.20)
A([(-2.3,147.9),(-3.5,145),(-4.6,142.4),(-5.9,139.9),(-7.3,138),(-8.5,136.5)],1.2,lay=.05)
A([(-1.5,147.9),(-2.4,145),(-3.3,142.6),(-4.4,140.2),(-5.9,138.3),(-7.4,137.0)],1.15,lay=.22)
A([(-.8,147.9),(-1.35,145),(-1.95,142.6),(-2.9,140.4),(-4.3,138.6),(-6.1,137.2)],1.05,lay=.06)
A([(-.3,147.7),(-.65,145),(-.95,143.0),(-1.55,141.0),(-2.7,139.2),(-4.3,137.7)],.72,lay=.20)
A([(-1.9,144.6),(-2.7,142),(-3.7,140),(-5.0,138.3)],.34,lay=.26)
A([(1.5,147.0),(2.6,144.6),(3.05,142.4),(3.0,140.7),(2.6,139.4),(1.9,138.3)],.55,lay=.04)      # the black tuft
A([(1.0,147.4),(1.95,145),(2.4,142.6),(2.3,140.6),(1.8,139),(.9,137.7)],.68,lay=.14)
A([(.5,147.6),(1.15,145),(1.5,142.6),(1.4,140.5),(.6,138.6),(-.6,137.2)],.66,lay=.24)
A([(4.4,147.9),(6.8,145),(8.4,141.8),(9.5,138.6),(10.1,135.4),(10.3,132.0)],1.25,lay=.05)
A([(3.6,147.9),(5.7,145),(7.2,142),(8.4,139),(9.3,136.4),(9.8,134.0)],1.25,lay=.20)
A([(2.9,147.9),(4.7,145),(5.9,142.2),(7.0,139.7),(8.1,137.8),(9.0,136.0)],1.2,lay=.05)
A([(2.2,147.9),(3.8,145),(4.8,142.6),(5.8,140.2),(7.0,138.3),(8.2,137.0)],1.15,lay=.22)
A([(1.7,147.9),(3.1,145),(3.9,142.8),(4.7,140.8),(5.8,139.0),(7.3,137.3)],1.0,lay=.08)
A([(4.9,144.2),(6.0,141.6),(7.1,139.4),(8.2,137.6)],.38,lay=.26)
# the sides: on over the ear and behind it in one flow with the front, every end at its own height
for g,j in((1,0),(-1,1)):
    R([(g*40,145.5),(g*52,142.4),(g*62,139.0),(g*69,135.8),(g*73,132.6),(g*74,129.6+j)],.92,lay=.0)
    R([(g*52,145.5),(g*66,142.0),(g*78,138.4),(g*87,134.8),(g*92,131.4),(g*94,128.6-j)],1.0,lay=.16)
    R([(g*64,145.5),(g*79,142.0),(g*90,138.0),(g*98,133.8),(g*102,130.6),(g*104,127.8)],1.05,lay=.0)
    R([(g*78,145.5),(g*92,141.6),(g*102,137.0),(g*108,133.0),(g*111,129.6),(g*112,126.9+j)],1.05,lay=.18)
    R([(g*92,145.5),(g*105,141.0),(g*114,136.0),(g*118,132.0),(g*120,128.8),(g*120,126.6)],1.05,lay=.02)
    R([(g*72,140.6),(g*83,137.4),(g*92,134.2),(g*98,130.6),(g*101,127.2)],.36,lay=.2)
def build(V,T):
    HV=pickle.load(open('headj.npz','rb')) if False else np.load('headj.npz',allow_pickle=True);h=HV['V'];f=HV['F'];tr=np.r_[f[:,:3],f[f[:,3]>=0][:,[0,2,3]]];r_=np.random.default_rng(3)
    def samp(V,T,n):
        c=V[T];a=np.linalg.norm(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=1);i=r_.choice(len(T),n,p=a/a.sum());u=r_.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);return c[i,0]+(c[i,1]-c[i,0])*u[:,:1]+(c[i,2]-c[i,0])*u[:,1:]
    S=samp(V,T,400000);H=samp(h,tr,250000)
    def polar(P):a=np.arctan2(P[:,0],-(P[:,1]-YC));return np.c_[a*11.,P[:,2]],np.hypot(P[:,0],P[:,1]-YC)
    ks,rs=polar(S);kh,rh=polar(H);KS,KH=cKDTree(ks),cKDTree(kh)
    def rad(K,r,a,z,d=.28):return np.array([r[i].max() if len(i) else np.nan for i in K.query_ball_point(np.c_[np.radians(a)*11.,z],d)])
    OV,OF,OT,n0=[],[],[],len(V);N=17;OUT=[];RN=8
    for kind,P,w,k in L:
        P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P*([1,1] if kind=='x' else [.2,1]),axis=0),axis=1))];t/=t[-1];u=np.linspace(0,1,N);a,z=PC(t,P[:,0])(u),PC(t,P[:,1])(u)
        if kind=='x':
            x=a.copy();y=np.full(N,-14.)
            for _ in range(6):a=front(x,z,y);rr=rad(KH,rh,a,z,.4);y=YC-np.cos(np.radians(a))*np.where(np.isnan(rr),12.,rr)
        H_=rad(KH,rh,a,z,.4);S_=rad(KS,rs,a,z);thick=.34*w+.06;th=thick*np.interp(u,[0,.3,.6,.85,1],[.9,1,.8,.45,.2])
        on=np.where(np.isnan(S_),-1,S_)+k.get('lay',0)*min(1,w/.6)+.05*th;sk=np.where(np.isnan(H_),0,H_)+.07+th*.75;R_=np.maximum(on,sk);R_=np.maximum(nd.gaussian_filter1d(R_,2.6,mode='nearest'),sk);fl=nd.maximum_filter1d(np.where(np.isnan(S_),-1,S_),3)+.10+k.get('lay',0)*.5;R_=np.where(u>.22,np.maximum(R_,fl),R_);R_=np.maximum(nd.gaussian_filter1d(R_,.9,mode='nearest'),sk);R_=R_-(.55+th[0])*np.exp(-(u/.20)**2)+k.get('out',0.)*np.clip((u-.6)/.4,0,1)**2*1.6      # the root goes into the hair
        q=np.radians(a);C=np.c_[np.sin(q)*R_,YC-np.cos(q)*R_,z];tg=nz(np.gradient(C,axis=0));o=nz(np.c_[np.sin(q),-np.cos(q),0*q]);o=nz(o-tg*(o*tg).sum(1)[:,None]);b=np.cross(tg,o);W=w*PC([0,.18,.42,.64,.82,.94,1],[.45,.85,1,.90,.52,.20,0.])(u);OUT.append((kind,C,b,o,np.maximum(W,.04),np.maximum(th,.04),w))
        ring=np.array([(1,-.15),(.72,.55),(.3,.88),(-.2,1.),(-.65,.66),(-1,-.1),(-.5,-.7),(.5,-.7)]);X=np.concatenate([C[i]+b[i]*W[i]*ring[:,:1]+o[i]*th[i]*min(1,W[i]/w*2.2+.15)*ring[:,1:] for i in range(N-1)]+[C[-1:]])
        F=[[i*RN+j,i*RN+(j+1)%RN,i*RN+RN+(j+1)%RN,i*RN+RN+j] for i in range(N-2) for j in range(RN)];F+=[[(N-2)*RN+j,(N-2)*RN+(j+1)%RN,(N-1)*RN,-1] for j in range(RN)];F+=[[3,2,1,0],[7,4,3,0],[7,6,5,4]];F=np.array(F)
        tri=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];c=X[tri]
        if (np.cross(c[:,0],c[:,1])*c[:,2]).sum()<0:F=np.array([f[::-1] if f[3]>=0 else [f[2],f[1],f[0],-1] for f in F]);tri=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
        OV.append(X);OF.append(np.where(F>=0,F+n0,-1));OT.append(tri+n0);n0+=len(X)
    pickle.dump((OUT,np.concatenate(OV),np.concatenate(OT)-len(V)),open('t/locks.pkl','wb'));print('fine locks',len(L),'quads',sum(map(len,OF)));return np.concatenate(OV),np.concatenate(OF),np.concatenate(OT)
def add(O):
    """onto the net just made"""
    z=np.load(O+'_q.npz');q,F=z['V'],z['F'];_,T=pickle.load(open(O+'_lo.pkl','rb'));v,f,t=build(q,T);q=np.r_[q,v];F=np.r_[F,f];np.savez(O+'_q.npz',V=q,F=F);pickle.dump((q,np.r_[T,t]),open(O+'_lo.pkl','wb'));pickle.dump({'P':{'hair':(q,F)}},open('t/hq.pkl','wb'))
if __name__=='__main__':
    import sys;add(sys.argv[1])
