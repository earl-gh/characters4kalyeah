"""fine pointed locks on top of the hair net: they cross the edge of the hair, lie on the skin with their ends and break the one long rim. The sculpt cannot make them, it rounds everything thinner than 0.3 cm.
each: way round the head or x, height; half width. Quads, closed, root inside the hair"""
import pickle,numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as PC
from scipy import ndimage as nd
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);YC=-2.
def front(x,z,y=-14.):return np.degrees(np.arctan2(x,-(y-YC)))
L=[]
sm_=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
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
# the back and the long ends, traced from the back view of the sheet (t/b.png left: 23.8 dots a cm, middle 500, top z 151): each lock swings in its own S and ends in a thin flick
B_Y=[100,200,300,400,500,600,700,800,860];B_W=[300,345,375,415,425,395,375,325,300];B_Z=[113,115,118,121,124,128,131,134,137,140,143,146,149];B_D=[10.8,11.4,12.1,13.,14.1,15.7,16.9,17.8,17.9,17.1,15.6,13.5,10.5]
def bk(X,Y):
    z=151-Y/23.8;a=np.interp(Y,B_Y,B_W)/23.8;q=np.clip((500-X)/23.8/a,-.985,.985);y=np.interp(z,B_Z,B_D)*(1-abs(q)**2.15)**(1/2.15);x=q*a;return np.degrees(np.arctan2(x,-y)),z,np.hypot(x,y)
un=lambda o:[(a,z,r) for a,(_,z,r) in zip(np.degrees(np.unwrap(np.radians([q[0] for q in o]))),o)]      # no jump at the middle of the back
def B(P,w,**k):
    P=[(P[0][0]+(500-P[0][0])*.62,P[0][1]+(25-P[0][1])*.62),(P[0][0]+(500-P[0][0])*.26,P[0][1]+(25-P[0][1])*.34)]+list(P)      # every long lock comes from near the crown
    L.append(('b',un([bk(*p) for p in P]),w*1.62,dict(flick=1.,**k)))
def SD(P,w,**k):      # sides: way round, height; the same form of the head
    o=[];P=[(P[0][0]*.86,min(P[0][1]+4.5,146.5))]+list(P)
    for a_,z in P:
        Y=(151-z)*23.8;a=np.interp(Y,B_Y,B_W)/23.8;d=np.interp(z,B_Z,B_D);s,c=np.sin(np.radians(a_)),np.cos(np.radians(a_));o.append((a_,z,((abs(s)/a)**2.15+(abs(c)/d)**2.15)**(-1/2.15)))
    L.append(('b',o,w,dict(flick=1.,**k)))
for m in(0,1):      # the outer flips of the outline
    Q=[(185,210),(135,330),(92,430),(80,510),(108,590),(146,645),(150,682),(132,705),(105,706),(74,688)] if m==0 else [(185,205),(140,325),(98,420),(84,500),(110,590),(160,655),(166,698),(146,724),(114,725),(80,706)];g=1 if m==0 else -1
    L.append(('b',[(g*a_,151-Y/23.8,(500-X)/23.8-.5) for a_,(X,Y) in zip((104,101,99,98,98,97,96,95,94,93),Q)],1.45,dict(flick=0.,lay=.0,fat=.85)))
B([(235,215),(190,320),(150,410),(140,490),(175,570),(215,640),(225,700),(190,745),(130,757)],1.35,lay=.35)
B([(310,240),(255,350),(225,440),(245,520),(300,590),(335,655),(315,712),(250,690)],1.35,lay=.65)
B([(270,260),(236,380),(232,480),(272,575),(312,665),(312,750),(262,812),(192,822)],1.3,lay=.0)
B([(390,330),(365,420),(385,500),(430,580),(450,660),(435,730),(370,765),(290,750)],1.5,lay=.45)
B([(440,380),(430,480),(465,580),(488,680),(480,770),(425,830),(335,828)],1.4,lay=.15)
B([(350,260),(310,360),(300,460),(335,560),(385,650),(390,730),(350,800),(270,812)],1.2,lay=.2)
B([(760,215),(815,320),(850,410),(860,490),(825,570),(775,640),(765,700),(800,750),(850,768)],1.35,lay=.35)
B([(700,240),(760,340),(790,430),(775,510),(725,580),(690,650),(700,715),(760,735)],1.35,lay=.65)
B([(720,260),(735,400),(730,520),(745,620),(720,720),(705,790),(745,830),(790,815)],1.3,lay=.0)
B([(600,330),(630,420),(615,500),(565,580),(545,650),(570,720),(630,733),(680,705)],1.45,lay=.45)
B([(555,380),(575,470),(548,575),(524,665),(532,755),(580,815),(648,824)],1.3,lay=.12)
B([(650,260),(690,360),(695,460),(655,560),(610,650),(610,730),(650,800),(735,833)],1.2,lay=.2)
B([(500,400),(490,500),(500,620),(498,740),(520,838)],.95,lay=-.35)
for g,Ps in((-1,(([(9.6,2.5,134),(9.0,2.2,128),(7.8,1.6,123.5),(7.6,1.2,120.5),(8.5,.8,118.2),(10.6,.2,117.7)],1.35),([(8.4,4,132),(7.4,3.4,126),(6.3,3,121.5),(5.9,2.6,118.6),(6.6,2.2,116.9),(8.1,1.7,116.5)],1.2),([(12.,2,135),(12.8,1.5,129),(11.5,1.2,124.5),(10.6,.8,121),(11.5,.2,118.9),(13.9,-.6,118.9)],1.45))),
     (1,(([(9.6,2.5,134),(9.3,2.2,128),(8.3,1.6,123.5),(8.2,1.2,120.),(9.3,.8,117.6),(11.2,.2,117.0)],1.35),([(8.4,4,132),(7.6,3.4,126),(6.7,3,121.5),(6.5,2.6,118.9),(7.3,2.2,117.3),(8.9,1.7,117.1)],1.2),([(12.,2,135),(12.9,1.5,129),(12.,1.2,124.9),(11.3,.8,121.6),(12.4,.2,119.6),(15.,-.6,120.2)],1.45)))):      # the short ends beside the neck, as the front view of the sheet has them
    for P_,w_ in Ps:L.append(('b',[(np.degrees(np.arctan2(g*x,-(y-YC))),z,np.hypot(x,y-YC)) for x,y,z in P_],w_,dict(flick=0.,fat=.6,free=1)))
for g in(1,-1):
    j=0 if g>0 else .8
    SD([(g*84,142),(g*94,137.4),(g*103,132.5),(g*109,128.5),(g*110,124.6),(g*105,121.6-j),(g*97,120.6-j)],1.2,lay=.15)
    SD([(g*98,142),(g*108,137),(g*115,132),(g*121,127.4),(g*121,122.6+j),(g*115,119.4+j),(g*106,118.6+j)],1.25,lay=.4)
    SD([(g*110,138),(g*120,131),(g*127,125),(g*126,120),(g*117,117.3-j*.5),(g*107,117.6-j*.5)],1.15,lay=-.2)
for P_ in([(330,420),(300,520),(310,620),(345,700),(330,770),(262,785)],[(455,470),(430,560),(440,650),(455,730),(420,800),(350,812)],[(205,330),(190,440),(215,540),(240,620),(245,690),(205,775),(150,785)],[(665,430),(690,520),(675,610),(650,690),(670,760),(735,782)],[(550,500),(575,580),(560,660),(548,740),(590,800),(655,808)],[(800,330),(815,440),(790,540),(760,620),(752,700),(785,775),(842,792)]):B(P_,.95,lay=.18)
def U(P,w,**k):
    k['lay']=k['lay']*.5
    L.append(('b',un([bk(*p) for p in P]),w*1.3,dict(flick=0.,fat=.26,up=1,**k)))
U([(290,140),(232,235),(188,330),(172,430),(195,510)],1.1,lay=.75)
U([(725,140),(780,235),(822,330),(832,430),(805,510)],1.1,lay=.75)
U([(360,270),(330,360),(345,440),(392,520),(447,575)],.95,lay=.8)
U([(640,270),(660,370),(640,450),(592,530),(548,590)],.95,lay=.8)
def build(V,T):
    HV=pickle.load(open('headj.npz','rb')) if False else np.load('headj.npz',allow_pickle=True);h=HV['V'];f=HV['F'];tr=np.r_[f[:,:3],f[f[:,3]>=0][:,[0,2,3]]];r_=np.random.default_rng(3)
    def samp(V,T,n):
        c=V[T];a=np.linalg.norm(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=1);i=r_.choice(len(T),n,p=a/a.sum());u=r_.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);return c[i,0]+(c[i,1]-c[i,0])*u[:,:1]+(c[i,2]-c[i,0])*u[:,1:]
    S=samp(V,T,400000);H=samp(h,tr,250000)
    def polar(P):a=np.arctan2(P[:,0],-(P[:,1]-YC));return np.c_[a*11.,P[:,2]],np.hypot(P[:,0],P[:,1]-YC)
    ks,rs=polar(S);kh,rh=polar(H);KS,KH=cKDTree(ks),cKDTree(kh)
    def rad(K,r,a,z,d=.28):return np.array([r[i].max() if len(i) else np.nan for i in K.query_ball_point(np.c_[np.radians(a)*11.,z],d)])
    LA=[];OV,OF,OT,n0=[],[],[],len(V);N=17;OUT=[];RN=8
    for kind,P,w,k in L:
        P=np.array(P,float);N=17 if kind!='b' else 29;RN=8 if kind!='b' else 6;PR=P[:,2] if kind=='b' else None;P=P[:,:2];t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P*([1,1] if kind=='x' else [.2,1]) if kind!='b' else np.c_[np.sin(np.radians(P[:,0]))*PR,np.cos(np.radians(P[:,0]))*PR,P[:,1]],axis=0),axis=1))];t/=t[-1];u=np.linspace(0,1,N)**(.9 if kind=='b' else 1.);a,z=PC(t,P[:,0])(u),PC(t,P[:,1])(u)
        if kind=='x':
            x=a.copy();y=np.full(N,-14.)
            for _ in range(6):a=front(x,z,y);rr=rad(KH,rh,a,z,.4);y=YC-np.cos(np.radians(a))*np.where(np.isnan(rr),12.,rr)
        H_=rad(KH,rh,a,z,.4);S_=rad(KS,rs,a,z);thick=(.34 if kind!='b' else k.get('fat',.36))*w+.06;th=thick*np.interp(u,[0,.3,.6,.85,1],[.9,1,.8,.45,.2])
        on=np.where(np.isnan(S_),-1,S_)+k.get('lay',0)*min(1,w/.6)+.05*th;sk=np.where(np.isnan(H_),0,H_)+.07+th*.75;R_=np.maximum(on,sk);R_=np.maximum(nd.gaussian_filter1d(R_,2.6,mode='nearest'),sk);fl=nd.maximum_filter1d(np.where(np.isnan(S_),-1,S_),3)+.10+k.get('lay',0)*.5;R_=np.where(u>.22,np.maximum(R_,fl),R_);R_=np.maximum(nd.gaussian_filter1d(R_,.9,mode='nearest'),sk);R_=R_-(.55+th[0])*np.exp(-(u/.20)**2)+k.get('out',0.)*np.clip((u-.6)/.4,0,1)**2*1.6      # the root goes into the hair
        if kind=='b':      # its own way in the air over the head, never under the hair below it
            R0=PC(t,PR)(u);ly=k.get('lay',0);R_=np.maximum(R0+ly+.0,sk);hi=np.where(u>.24,np.where(np.isnan(S_),0,S_)+.12+max(ly,0)*.6,0);R_=R_+np.maximum(hi-R_,0)*sm_((z-121.5)/5.)*(0 if k.get('free') else 1)*(1-sm_((u-.55)/.3)*(not k.get('up')));R_=nd.gaussian_filter1d(R_,1.1,mode='nearest');rt=np.where(np.isnan(S_[0]),R_[0],S_[0])-(3.2 if k.get('up') else 1.);f_=sm_(u/(.42 if k.get('up') else .30));R_=rt*(1-f_)+R_*f_+k.get('flick',0)*1.7*np.clip((u-.72)/.28,0,1)**1.6
        q=np.radians(a);C=np.c_[np.sin(q)*R_,YC-np.cos(q)*R_,z];tg=nz(np.gradient(C,axis=0));o=nz(np.c_[np.sin(q),-np.cos(q),0*q]);o=nz(o-tg*(o*tg).sum(1)[:,None]);b=np.cross(tg,o)
        if kind=='b':      # the flat side turns along with the lock, also where the end curls up
            for i in range(1,N):b[i]=nz(b[i-1]-tg[i]*(b[i-1]@tg[i]))
            o=np.cross(b,tg)
        W=w*(PC([0,.18,.42,.64,.82,.94,1],[.45,.85,1,.90,.52,.20,0.]) if kind!='b' else PC([0,.12,.24,.42,.66,.82,.93,1],[.04,.30,.70,1,.97,.76,.42,0.]))(u);OUT.append((kind,C,b,o,np.maximum(W,.04),np.maximum(th,.04),w))
        ring=np.array([(1,-.15),(.72,.55),(.3,.88),(-.2,1.),(-.65,.66),(-1,-.1),(-.5,-.7),(.5,-.7)]) if RN==8 else np.array([(1,-.15),(.5,.8),(-.3,1.),(-1,-.1),(-.5,-.75),(.5,-.75)]);X=np.concatenate([C[i]+b[i]*W[i]*ring[:,:1]+o[i]*th[i]*min(1,W[i]/w*2.2+.15)*ring[:,1:] for i in range(N-1)]+[C[-1:]])
        LA.append(np.c_[np.r_[np.repeat(u[:-1],RN),1.],np.r_[np.repeat(W[:-1],RN)*np.tile(ring[:,0],N-1),0.],np.full((N-1)*RN+1,len(OUT)-1)])
        F=[[i*RN+j,i*RN+(j+1)%RN,i*RN+RN+(j+1)%RN,i*RN+RN+j] for i in range(N-2) for j in range(RN)];F+=[[(N-2)*RN+j,(N-2)*RN+(j+1)%RN,(N-1)*RN,-1] for j in range(RN)];F+=[[3,2,1,0],[7,4,3,0],[7,6,5,4]] if RN==8 else [[3,2,1,0],[5,4,3,0]];F=np.array(F)
        tri=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];c=X[tri]
        if (np.cross(c[:,0],c[:,1])*c[:,2]).sum()<0:F=np.array([f[::-1] if f[3]>=0 else [f[2],f[1],f[0],-1] for f in F]);tri=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
        OV.append(X);OF.append(np.where(F>=0,F+n0,-1));OT.append(tri+n0);n0+=len(X)
    pickle.dump((OUT,np.concatenate(OV),np.concatenate(OT)-len(V),np.concatenate(LA)),open('t/locks.pkl','wb'));print('fine locks',len(L),'quads',sum(map(len,OF)));return np.concatenate(OV),np.concatenate(OF),np.concatenate(OT)
def add(O):
    """onto the net just made"""
    z=np.load(O+'_q.npz');q,F=z['V'],z['F'];_,T=pickle.load(open(O+'_lo.pkl','rb'));v,f,t=build(q,T);q=np.r_[q,v];F=np.r_[F,f];np.savez(O+'_q.npz',V=q,F=F);pickle.dump((q,np.r_[T,t]),open(O+'_lo.pkl','wb'));pickle.dump({'P':{'hair':(q,F)}},open('t/hq.pkl','wb'))
if __name__=='__main__':
    import sys;add(sys.argv[1])
