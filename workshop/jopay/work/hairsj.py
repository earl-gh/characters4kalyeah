"""Jopay: shaggy shoulder length black hair with the parting on her left. Big smooth masses from the parting and the crown, split near the ends only.
All numbers are cm of the model, read from the sheet with a cm ruler (cmgrid.py). HERO=site/jopay.json SKIN=site/a.png python3 hairsj.py OUT ; then: python3 hairsj.py OUT paint"""
import sys,os;sys.path.insert(0,'wear')
from hairsculpt import *
D=json.load(open(os.environ.get('HERO','site/jopay.json')));fl=lambda k,t:np.frombuffer(base64.b64decode(D[k]),t);v_=fl('v',np.float32).reshape(-1,3).astype(float);n_=fl('nn',np.float32).reshape(-1,3).copy();q_=np.array(D['part']);T_=fl('T',np.uint16).reshape(-1,3).astype(int)
C0=V(0,1.3,145.);GAP=1.15      # the masses stand this much over the body below
# the body of the hair: outline of the sheet from the front, depth of a normal head at the back
ZW=[112,116,120,123,126,130,134,138,142,146,150,153,156,158.7,161.3,163.7,165.4,166.5]
WR=[13.6,14.6,15.9,16.6,17.2,17.7,18.1,18.5,18.8,18.9,18.7,18.2,17.2,15.2,12.6,9.2,5.6,.4]      # her right
WL=[13.6,14.6,15.7,16.5,17.0,17.6,18.1,18.4,18.6,18.6,18.3,17.7,16.5,15.2,13.7,10.6,5.2,.4]
YB=[15.2,16.0,16.8,17.3,17.9,18.7,19.3,19.7,19.9,19.8,19.3,18.6,17.4,15.9,13.7,10.9,7.6,1.8]
YF=[7.,8.,9.2,10.,10.6,11.4,12.4,13.6,15.4,17.4,18.6,18.7,17.6,16.0,13.6,10.4,6.6,-.6]      # to the front, plus is forward
def inside(p):
    x,y,z=p[...,0],p[...,1]-C0[1]*0,p[...,2];w=np.where(x>0,np.interp(z,ZW,WL),np.interp(z,ZW,WR))-GAP;d=np.where(y>0,np.interp(z,ZW,YB),np.interp(z,ZW,YF))-GAP;return ((np.abs(x)/np.maximum(w,.05))**2.25+(np.abs(y)/np.maximum(d,.05))**2.25<1)&(z>112.5)&(z<166.5-GAP)
def ray_(d):
    a=np.zeros(d.shape[:-1]);b=a+46.
    for r in np.linspace(3,46,87):k=~inside(C0+d*r)&(b>45);b=np.where(k,r,b)
    a=np.maximum(b-.6,0)
    for _ in range(14):m=(a+b)/2;i=inside(C0+d*m[...,None]);a=np.where(i,m,a);b=np.where(i,b,m)
    return (a+b)/2
_a=np.arange(0,361,3);_e=np.arange(-90,91,3);_t=ray_(way(_a[:,None],_e[None]));_t=nd.gaussian_filter(_t,(1.3,1.0),mode=('wrap','nearest'))
def f_(d):
    d=nz(np.asarray(d,float))
    if d.ndim==1:return f_(d[None])[0]
    return nd.map_coordinates(_t,[(np.degrees(np.arctan2(d[...,0],-d[...,1]))%360)/3,(np.degrees(np.arcsin(d[...,2].clip(-1,1)))+90)/3],order=1,mode='nearest')
s=Skull.of(C0+way(np.repeat(np.arange(0,360,15),10),np.tile(np.arange(-45,90,14)[:10],24))*18.,C0);s.f=f_;s.c=C0
H_=lambda p:np.linalg.norm(p-C0,axis=-1)-f_(p-C0)
def F(x,z,h):
    """a place on the front, seen as on the sheet"""
    y=np.linspace(6,-26,161);k=np.where(H_(np.stack([np.full(161,x),y,np.full(161,z)],1))>=h)[0];k=k[y[k]<2];return V(x,y[k[0]] if len(k) else 2.,z)
def B(x,z,h):
    y=np.linspace(0,30,151);k=np.where(H_(np.stack([np.full(151,x),y,np.full(151,z)],1))>=h)[0];return V(x,y[k[0]] if len(k) else 0.,z)
def A(a,z,h):
    """a place by the way around (0 front, 90 her left, 180 back) and the height"""
    r=np.linspace(.5,34,336);d=way(a,0);p=V(0,C0[1],z)+d*r[:,None];k=np.where(H_(p)>=h)[0];return p[k[0]] if len(k) else p[-1]
# ---- nothing goes into the body: shirt, neck, shoulders, strap
bk=np.isin(q_,['tank','arm_l','arm_r','strap_b','chest'])|((q_=='head')&(v_[:,2]<133)&(v_[:,1]>-6)&(abs(v_[:,0])<9));BT=cKDTree(v_[bk]);BV,BN=v_[bk],n_[bk]
def clear_(P,gap):
    P=np.array(P,float)
    for _ in range(40):
        d,i=BT.query(P,5);a=np.einsum('ijk,ijk->ij',P[:,None]-BV[i],BN[i]).min(1);b=(a<gap)&(d[:,0]<4.)&(P[:,2]<131)
        if not b.any():break
        P[b]+=.12*nz(P[b]*V(1,1,0)-V(0,0,0)+V(0,0,3))
    for k in range(2):P[1:-1,k]=np.where(P[1:-1,2]<131,(P[:-2,k]+2*P[1:-1,k]+P[2:,k])/4,P[1:-1,k])
    return P
LONG=([0,.08,.25,.5,.70,.84,.94,1],[.45,.72,1.,1.,.95,.74,.42,0.])
def M(P,w,h=None,n=2,**k):
    P=clear_(P,(h or .5*w)*.9+.55);m=P[len(P)//2];return Mass(list(P),w,h or w*.42,**{'out':tuple(nz(P[1]-C0)),'N0':76,'prof':LONG,'split':.76,'short':(.84,.96),'n':n,'fan':.55,'groove':.75,'soft':2.6,'root':.5,**k})
R_=np.random.default_rng(11);J=lambda q:R_.uniform(-q,q)
K=lambda h=0.:B(4.4,160.3,h)      # the crown
PA=lambda t,h=.1:F(np.interp(t,[0,1],[8.1,8.4]),np.interp(t,[0,1],[155.5,162.6]),h)        # the parting: 0 at the hairline, 1 on top
_hd=v_[np.isin(q_,['head','scalp'])]
def E_(a,z,o):
    """a place o cm out of the skin of the head, by the way around and the height"""
    b=np.degrees(np.arctan2(_hd[:,0],-(_hd[:,1]-1.5)));k=(abs((b-a+180)%360-180)<9)&(abs(_hd[:,2]-z)<1.8);r=np.hypot(_hd[k,0],_hd[k,1]-1.5).max();return V(0,1.5,z)+way(a,0)*(r+o)
# ---- 1 the long layer: from crown and parting to the shoulders. It is even and closes every gap
def fall(a,ze,w,th=1.1,h=.0,out=.0,az0=None,z0=161.,zr=(156,150,143,136,129),sw=0.,tail=11.,**k):
    """one mass from the top at the way around a down to the height ze. Over the last tail cm it swings out by out cm, softly"""
    a0=a if az0 is None else az0;zs=[z for z in zr if z>ze+7]+[ze+6,ze+3,ze];Q=[A(a0+(a-a0)*.35,z0,h-.9)];
    for i,z in enumerate(zs):u=(i+1)/len(zs);t=np.clip((ze+tail-z)/tail,0,1);Q.append(A(a0+(a-a0)*min(1,.45+.75*u)+sw*t**1.6,z,h+out*t**1.9))
    return M(Q,w,th,**k)
LAY=[]
zend=lambda a:np.interp(abs(a-180),[0,25,50,80,110,135],[116.4,118.2,120.4,121.2,119.6,118.6])
for i,a in enumerate((71,84,97,110,125,140,155,170,185,200,215,230,245,258,271,286)):LAY.append(fall(a,zend(a)+(.5,-.3,.3,-.5)[i%4],3.3,1.15,h=-1.2,out=.25,n=1,seed=100+i))
# ---- 2 the big masses that a player sees. Back, from the crown to the points on the shirt
BIG=[M([K(-.5),B(7.6,157,.1),B(11.4,148,.2),B(12.6,138,.2),B(13.0,128.,.3),B(12.0,121,.3),B(10.2,117.2,.5)],3.6,1.2,n=1,seed=1),
 M([K(-.5),B(5.2,156,.1),B(6.4,147,.25),B(7.2,137,.25),B(7.2,127,.25),B(6.0,119.5,.3),B(4.4,115.2,.4)],3.6,1.2,n=1,seed=2),
 M([K(-.5),B(2.6,156,.1),B(.6,146,.25),B(.4,136,.3),B(.9,126,.25),B(.7,118,.25),B(-.2,113.4,.3)],3.6,1.25,n=2,seed=3),
 M([K(-.5),B(-.4,156.5,.1),B(-5.4,147,.25),B(-6.4,137,.25),B(-6.4,127,.25),B(-5.4,119,.3),B(-3.7,115.2,.4)],3.6,1.2,n=1,seed=4),
 M([K(-.5),B(-3.5,158,.1),B(-10.7,149,.2),B(-12.6,139,.2),B(-13.,129,.3),B(-11.8,121.5,.3),B(-9.2,117.2,.5)],3.7,1.2,n=1,seed=5)]
# over them the shorter layer of the cut: it lies on the long one and ends in soft points on the back of the head
BIG+=[M([K(-.2),B(6.8,156.5,.8),B(10.6,149,1.15),B(11.9,141,1.35),B(11.4,134,1.45),B(9.9,129.8,1.5)],2.9,.95,n=1,seed=11,groove=.6),
 M([K(-.2),B(3.8,156.5,.8),B(4.4,148,1.2),B(4.4,140,1.4),B(3.4,133.,1.45),B(1.6,128.6,1.5)],3.1,.95,n=1,seed=12,groove=.6),
 M([K(-.2),B(-.6,156.5,.8),B(-3.4,148.5,1.2),B(-4.6,140,1.4),B(-4.2,133.5,1.45),B(-2.4,129.6,1.5)],3.0,.95,n=1,seed=13,groove=.6),
 M([K(-.2),B(-4.2,158,.8),B(-10.2,150.5,1.1),B(-12.6,142,1.35),B(-12.4,135,1.45),B(-10.9,130.6,1.5)],3.0,.95,n=1,seed=14,groove=.6)]
T3=lambda a,z,o,h0=.2,d=6.:[A(a,z+9,h0),A(a,z+5.6,h0+o*.24),A(a,z+2.6,h0+o*.62),A(a,z-.3,h0+o*1.28)]      # the last part of a side mass: it leaves the outline in one soft curve
SIDE_L=[M([F(8.4,163.,-.6),F(12.2,160.6,.3),A(64,154.5,.5)]+T3(80,141.2,3.4,.45),3.0,1.05,n=1,seed=21),
 M([F(8.4,163.,-.5),A(62,160,.0),A(94,152,.2),A(100,146,.25)]+T3(97,132.2,3.2,.25),3.1,1.1,n=1,seed=22),
 M([K(-.5),A(118,157.5,.0),A(124,149,.1),A(121,141,.1)]+T3(108,125.4,3.5,.1),3.3,1.15,n=1,seed=23),
 M([F(8.4,163.,-.8),A(62,158,-.4),A(82,148,-.3),A(88,138,-.2)]+T3(84,122.6,3.6,-.1),3.0,1.05,n=1,seed=24),
 M([F(8.2,162.6,-.4),F(10.4,157.6,.1),E_(64,151.5,.9),E_(68,146.5,.75),E_(70,142,.8),E_(70,137.5,1.0),V(14.2,-6.6,130.5),V(13.2,-8.5,122.5),V(8.9,-13.6,115.5)],2.35,.95,n=1,seed=25),
 M([F(8.2,161.5,-.3),F(9.2,157.,.35),F(11.2,151.4,.3),F(13.4,146.3,.0),F(14.8,140.,-.3)],1.25,.6,n=0,seed=26),
 M([F(8.4,162.6,-.7),A(56,157,-.3),A(70,147,-.3),A(74,136,-.3),A(71,126,-.1),A(63,118.6,.3)],2.8,1.0,n=1,seed=27)]
SIDE_R=[M([F(8.,163.4,-.6),F(-2,165.0,.0),F(-10.6,161.,.35),A(-68,154.5,.5)]+T3(-82,136.0,3.3,.4),3.4,1.15,n=1,seed=31),
 M([F(8.1,163.2,-.4),F(-1,163.2,.2),F(-9,159.8,.25),F(-14.6,153.,.3),A(-66,145.,.2)]+T3(-72,127.4,2.9,.1),3.2,1.05,n=1,seed=32),
 M([K(-.5),A(-120,160,.0),A(-104,152,.1),A(-98,146,.15)]+T3(-96,130.2,4.0,.2),3.4,1.15,n=1,seed=33),
 M([K(-.5),A(-128,157.5,-.1),A(-122,148,.05),A(-118,138,.05)]+T3(-106,122.4,3.6,.0),3.3,1.15,n=1,seed=34),
 M([F(4.,164.2,-.8),F(-9,160.6,-.35),E_(-64,151.5,.9),E_(-68,146.5,.75),E_(-70,142,.8),E_(-70,137.5,1.0),V(-14.2,-6.6,130.5),V(-13.2,-8.5,122.5),V(-8.8,-13.7,115.4)],2.35,.95,n=1,seed=35),
 M([F(0.,165.,-.8),A(-60,157,-.5),A(-78,146,-.4),A(-80,134,-.3),A(-78,125,.0),A(-72,118.3,.3)],2.9,1.0,n=1,seed=36)]
# over the top: from the parting back over the head, on both sides of the crown
_T=lambda x,y,h:s.at(nz(V(x,y,165.)-C0),h)
TOP=[M([_T(7.6,-7.,-.7),_T(1.5,-4.5,.2),_T(-5.5,-1.,.35),A(-112,158,.3),A(-112,149,.35),A(-111,141,.4),A(-109,134.5,.9)],3.3,1.05,n=1,seed=81),
 M([_T(7.6,-4.5,-.7),_T(2.5,-1.,.25),_T(-3.5,4.,.35),A(-134,157,.3),A(-134,149,.4),A(-133,142,.6),A(-131,136,1.0)],3.2,1.05,n=1,seed=82),
 M([_T(8.,-7.,-.7),_T(11.,-2.5,.25),A(100,158.5,.3),A(108,150,.3),A(110,143,.4),A(109,137.5,.9)],3.1,1.05,n=1,seed=83),
 M([_T(7.6,-9.5,-.7),_T(.5,-8.8,.15),_T(-7.,-5.5,.3),A(-92,157,.35),A(-94,149,.35),A(-94,142,.5)],3.1,1.,n=1,seed=84),
 M([_T(6.6,-2.,-.7),_T(4.6,2.5,.1),K(.2),B(4.9,155.5,.2),B(5.6,149,.1)],2.6,.9,n=1,seed=85)]
# ---- 3 the fringe: one wide sweep from the parting over her right brow, with two loose points
FR=[M([F(8.1,163.,-.5),F(1.,161.6,.4),F(-6.4,157.2,.5),F(-12.,150.8,.5),F(-14.3,145.4,.4),F(-15.1,140.4,.3)],3.0,1.0,n=2,seed=41,split=.8),
 M([F(8.2,162.4,-.4),F(3.2,159.2,.5),F(-3.2,154.3,.6),F(-8.6,149.1,.6),F(-12.2,145.2,.5),F(-13.6,142.4,.3)],2.6,.95,n=2,seed=42,split=.8),
 M([F(8.3,161.6,-.3),F(5.,157.2,.4),F(.8,152.6,.5),F(-4.2,148.4,.5),F(-8.2,145.4,.4),F(-10.4,143.8,.2)],2.0,.8,n=1,seed=43,split=.8),
 M([F(8.3,160.6,-.3),F(6.4,155.8,.35),F(3.,150.9,.45),F(-.6,147.,.45),F(-4.3,143.6,.3)],1.55,.7,n=1,seed=44,split=.74),
 M([F(8.4,159.4,-.3),F(8.,155.4,.25),F(6.4,151.2,.35),F(3.3,147.2,.3)],.85,.5,n=0,seed=45,N0=60)]
# ---- 4 inside, at the neck: dark hair behind neck and jaw, so nobody looks into an empty hood
NECK=[]
for i,a in enumerate((-128,-150,-172,166,144,122)):
    d=way(a,0);r=lambda z,o:V(0,2.,z)+d*V(np.interp(z,[116,122,130,140,150],[11.8,10.6,10.2,12.2,14.0])+o,np.interp(z,[116,122,130,140,150],[12.6,11.4,11.0,13.0,14.5])+o,0);NECK.append(M([r(150,0),r(141,0),r(133,.2),r(127,.3),r(123,.4),r(120.6+J(.4),.6)],3.1,1.1,n=1,seed=61+i,groove=.4))
for g in(1,-1):
    for i,(a,x) in enumerate(((100,0),(76,0))):NECK.append(M([A(g*a,150,-3.),A(g*a,142,-2.6),A(g*a,134,-2.6),A(g*a,127,-2.6),A(g*a,121.5,-2.2),A(g*a,118.5,-1.9)],2.7,1.0,n=1,seed=70+i+5*(g<0),groove=.4))
ALL=NECK+LAY+SIDE_R+SIDE_L+TOP+BIG+FR
def line(az):a=(np.asarray(az,float)+180)%360-180;return np.interp(a,[-180,-150,-110,-80,-58,-46,-34,-20,0,20,29,34,40,52,64,90,150,180],[-46,-46,-42,-36,-14,2,14,20,24,29,33,31,22,4,-14,-36,-46,-46])
hd=v_[np.isin(q_,['head'])];sk_=cKDTree(hd[(hd[:,2]>126)&(hd[:,1]<4)&(abs(hd[:,0])<13.2)]);nk=v_[bk];nT=cKDTree(nk)
def trim(G):
    """nothing goes into face, neck or shirt"""
    e=np.full(G.shape[:3],-9.,np.float32);b=(G[...,2]<150)&(G[...,1]<6)&(abs(G[...,0])<14);e[b]=.30-sk_.query(G[b],workers=-1)[0];b=(G[...,2]<131);d=.35-nT.query(G[b],workers=-1)[0];e[b]=np.maximum(e[b],d);return e
BLK=((20,18,19),(37,35,35),(66,64,64),(51,50,51),(9,9,9),(11,11,11))      # near black, a touch warm as on the sheet
LOOK=[[i%3*600,i//3*600,600,600,a,7,235,141] for i,a in enumerate((0,40,90,150,180,300))]+[[0,1200,600,600,14,8,110,150],[600,1200,600,600,215,16,170,143],[1200,1200,600,600,-30,30,150,150]]
if __name__=='__main__':
    import trimesh;O=sys.argv[1]
    if len(sys.argv)<3:
        S=Sculpt(s,ALL,trim=None if os.environ.get('NOTRIM') else trim,step=float(os.environ.get('STEP',.22)),line=line,base=.45);S.skin=np.where((S.G[...,1]<1.5)&(abs(S.G[...,0])>10.5)&(S.G[...,2]<153),9.,S.skin);t=S.high();l=reduce(t,int(os.environ.get('TRIS',19000)),None);S.G=None;S.s=None
        for n,x in(('hi',(np.array(t.vertices),np.array(t.faces))),('lo',(np.array(l.vertices),np.array(l.faces))),('S',S)):pickle.dump(x,open(f'{O}_{n}.pkl','wb'))
    else:
        S=pickle.load(open(O+'_S.pkl','rb'));v,f=pickle.load(open(O+'_lo.pkl','rb'));SZ=int(os.environ.get('SIZE',2048));v,n,u,i=unwrap(trimesh.Trimesh(v,f,process=False),SZ);b=bake(S,v,n,u,i,SZ);paint(S,b,O,BLK,.3,(104,112,126),hairs=.06);np.savez(O+'_g.npz',v=v,n=n,u=u,i=i)
        Image.open(os.environ.get('SKIN','site/a.png')).convert('RGB').save(O+'_skin.png');uv=fl('uv',np.float32).reshape(-1,2);k=np.isin(q_,['head','scalp','tank','arm_l','arm_r','chest','strap_b','teeth']);e_=lambda x:enc(np.ascontiguousarray(x))
        json.dump(dict(p=e_(v.astype(np.float32)),n=e_(n.astype(np.float32)),u=e_(u.astype(np.float32)),i=e_(i.astype(np.uint32)),hp=e_(v_.astype(np.float32)),hn=e_(n_),hu=e_(uv),hi=e_(T_[k[T_].all(1)].astype(np.uint32)),look=LOOK),open(O+'.json','w'))
