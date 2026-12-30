"""Oriang's hair: a chin long bob with a middle part, soft bangs to both sides and wavy ends that flip out. Drawn over the sheet: q are dots of t/shh.png (portrait left, back view right). The depth comes from the original hair.  python3 hairo.py OUT | OUT paint"""
import sys,os;sys.path.insert(0,'../../sk/scripts/wear')
from hairsculpt import *
from scipy.interpolate import PchipInterpolator as PC
C0=V(-.3,-2.,134.);YC=-2.;TOPZ=152.1
_z=[108,114,118,121,124,128,131,134,137,140,143,146,148,150,151.4,TOPZ]
AR=[10,11,12.4,14.2,16.4,18.4,18.8,18.2,16.7,15.6,15.0,13.9,12.6,10.4,7.2,.05]
AL=[10,11,12.4,14.0,16.0,17.8,18.1,17.5,16.1,15.0,14.3,13.2,11.9,9.8,6.9,.05]
YF=[-6,-6.5,-7,-7.5,-9,-11.5,-13.4,-15.2,-16.8,-17.8,-18.1,-17.2,-15.2,-11.8,-8.6,-2.05]
YB=[10,11.4,13.,14.2,15.0,15.5,15.3,14.5,13.9,13.5,12.7,11.3,9.8,7.5,4.9,-1.95]
_f=[PC(_z,q) for q in(AR,AL,YF,YB)];E_=2.15
def sec(z,h=0.):
    z=np.clip(z,108,TOPZ);r,l,f,b=(q(z) for q in _f);k=1+h/16.;return r*k,l*k,(YC-f)*k,(b-YC)*k
def inside(p):
    r,l,f,b=sec(p[...,2]);a=np.where(p[...,0]<0,r,l);d=np.where(p[...,1]<YC,f,b);g=(np.abs(p[...,0])/np.maximum(a,.05))**E_+(np.abs(p[...,1]-YC)/np.maximum(d,.05))**E_;return (g<1)&(p[...,2]<TOPZ-.05)
def env(d):
    d=nz(np.asarray(d,float));a=np.zeros(d.shape[:-1]);b=a+40.
    for _ in range(24):m=(a+b)/2;i=inside(C0+d*m[...,None]);a=np.where(i,m,a);b=np.where(i,b,m)
    return (a+b)/2
DEPTH=1.0;s=Skull(C0,lambda d:env(d)-DEPTH)
qf=lambda X,Y:(X*.03367-19.82,153.31-Y*.03367)
qb=lambda X,Y:((1735-X)/24.84,152-(Y-47)/24.84)
def on(x,z,h=0.,y=None,back=False):
    if y is None:
        zz=min(z,TOPZ-.3);r,l,f,b=sec(zz,h);a=r if x<0 else l;q=min(abs(x)/a,.985);k=(1-q**E_)**(1/E_);y=YC+(b if back else -f)*k
    return V(x,y,z)
def sp(az,z,h=0.):
    a=np.radians(az);u=V(np.sin(a),-np.cos(a));r,l,f,b=sec(z,h);k=((abs(u[0])/(l if u[0]>0 else r))**E_+(abs(u[1])/(b if u[1]>0 else f))**E_)**(-1/E_);return V(u[0]*k,YC+u[1]*k,z)
def pt(k,h=0.):
    """the part over the middle of the head: 0 in front over the bangs, 1 the whorl behind"""
    y=np.interp(k,[0,.5,1],[-13.6,-3.,8.4]);z=np.interp(k,[0,.5,1],[148.9,152.,148.9]);r=nz(V(-.35,y,z)-C0);return C0+r*(env(r)+h)
def mk(pts,w,h,k):
    P=[np.asarray(p,float) for p in pts];t=k.pop('tip',.7);P[-1]=P[-1]+nz(P[-1]-P[-2])*t;o=nz(P[0]-(C0 if P[0][2]>139 else V(0,YC,P[0][2])))
    return Mass(P,w,h or w*.46,**{'n':2,'N0':90,'prof':WIDE,'soft':2.2,'out':tuple(o),'split':.6,'fan':.7,'groove':1.,'short':(.76,.95),**k})
WIDE=([0,.08,.25,.5,.72,.88,1],[.30,.55,.9,1.,.86,.5,0.]);LONG=([0,.06,.2,.45,.68,.85,1],[.30,.5,.85,1.,.9,.56,0.]);FULL=([0,.08,.3,.55,.72,.86,.95,1],[.6,.9,1.,1.,.80,.50,.24,0.]);CAP=([0,.06,.2,.5,.74,.9,1],[.95,1.,1.05,1.,.86,.5,0.])
H0=(-.75,-.05,.15,.1,-.1)
def hv(hs,up,n):q=np.linspace(0,1,n);return np.interp(q,np.linspace(0,1,len(hs)),hs)+up
import json as _j
_HV=pickle.load(open('hd.pkl','rb')) if os.path.exists('hd.pkl') else None
def ear(x,z):
    q=_HV;d=(q[:,0]-x)**2+(q[:,2]-z)**2;m=(d<1.1**2)&(q[:,1]<4);return float(q[m,1].min()) if m.any() else -4.
def F(P,w,h=None,hs=H0,up=0.,back=False,**k):
    if not back and k.get('seed') not in(5,11):P=[(p[0],p[1]-38*min(max((p[1]-330)/150,0),1),*p[2:]) for p in P]   # the fringe leaves the brows free
    if k.get('seed') in(5,11):P=[(p[0],p[1],ear(*qf(*p[:2]))-(.55 if i else -.6)) for i,p in enumerate(P)]
    v=hv(hs,up,len(P));c=qb if back else qf;return mk([on(*c(*p[:2]),v[i],p[2] if len(p)>2 else None,back) for i,p in enumerate(P)],w,h,k)
B=lambda P,w,h=None,**k:F(P,w,h,**{'back':True,**k})
def S_(P,w,h=None,hs=H0,up=0.,**k):
    """P: root on the part (k,), then (way, height); three numbers are a free place"""
    if len(P[0])==1:
        a=nz(pt(P[0][0])-C0);b=nz(sp(*P[1])-C0);w_=np.arccos(a@b);X=[nz(np.sin((1-e)*w_)*a+np.sin(e*w_)*b) for e in (.33,.66)];P=[P[0]]+[('d',x) for x in X]+list(P[1:])
    v=hv(hs,up,len(P));return mk([C0+p[1]*(env(p[1])+v[i]) if p[0]=='d' else pt(p[0],v[i]) if len(p)==1 else V(*p) if len(p)==3 else sp(*p,v[i]) for i,p in enumerate(P)],w,h,k)
FR=[  # bangs, her right
 F([(566,140),(440,235),(335,360),(240,470),(150,560,-8.2),(112,640,-7.6),(122,715,-7.4)],2.0,.95,up=.35,seed=1,n=2,split=.62),
 F([(570,146),(460,270),(380,380),(325,480),(300,600)],1.9,.85,up=.0,seed=2,n=2,hs=(-.75,-.05,-.2,-1.0,-2.0)),
 F([(574,150),(520,265),(455,365),(390,435),(318,492)],1.8,.85,up=.45,seed=3,n=2,hs=(-.8,-.05,.0,-.5,-1.1)),
 F([(578,152),(566,270),(530,365),(470,425),(395,478)],1.3,.75,up=.25,seed=4,n=2,hs=(-.8,-.1,-.1,-.6,-1.2)),
 # her left
 F([(582,152),(612,250),(632,345),(612,420),(562,468)],1.25,.75,up=.5,seed=6,n=2,hs=(-.8,-.1,-.1,-.6,-1.1),fan=.6),
 F([(588,148),(655,265),(705,375),(765,450),(838,492)],1.7,.85,up=.2,seed=8,n=2,hs=(-.8,-.05,.0,-.5,-1.0)),
 F([(592,144),(705,240),(800,355),(875,455),(948,515,-9.6),(1004,478,-9.8)],2.0,.95,up=.5,seed=9,n=3,split=.6),
 F([(596,140),(760,215),(880,330),(950,420),(1010,500,-7.8),(1030,590,-6.6)],2.1,.95,up=.05,seed=10,n=2),
]
def side(g,y,z):
    q=_HV;z=min(z,133.6);m=(np.abs(q[:,1]-y)<1.1)&(np.abs(q[:,2]-z)<1.3)&(q[:,0]*g>0);return g*float(np.abs(q[m,0]).max())
def lock(g,Y,seed):      # from under the bangs down the side of the head, just before the ear, the end curls out
    P=[(side(g,y,z)+g*h,y,z) for y,z,h in Y];return mk([V(*p) for p in P],1.0,.6,{'n':2,'tip':.3,'seed':seed,'prof':LONG,'out':(g,-.25,0.)})
CURL=[  # thin locks before both ears, they come out from under the bangs
 lock(-1,[(-6.6,140.5,.3),(-5.7,137.2,.35),(-4.7,134,.35),(-4.3,131,.4),(-4.6,128.3,.55),(-5.4,126.3,1.0)],5),
 lock(1,[(-6.6,140.2,.3),(-5.6,136.8,.35),(-4.6,133.6,.35),(-4.2,130.6,.4),(-4.5,128,.55),(-5.3,126,1.0)],11)
]
SI=[]      # from the part over both sides, above the ear and behind it down into the wave. Wide and flat, one lies on the next
for g in(1,-1):
    j=0 if g>0 else 50;k_=dict(prof=CAP,fan=.5,groove=.8)
    SI+=[S_([(.0,),(g*34,146.),(g*52,141.6),(g*72,138.2),(g*88,136.4),(g*99,133)],2.9,.80,seed=19+j,n=2,up=.0,**k_),
     S_([(.14,),(g*58,146.5),(g*74,141),(g*90,136.9),(g*104,131.6),(g*110,127)],3.2,.85,seed=20+j,n=3,up=.18,**k_),
     S_([(.34,),(g*78,146.5),(g*90,141),(g*102,135.6),(g*110,130),(g*116,125)],3.4,.9,seed=21+j,n=3,up=.05,**k_),
     S_([(.54,),(g*97,146.5),(g*105,141),(g*112,135),(g*121,129.6),(g*125,124.5)],3.4,.9,seed=22+j,n=3,up=.2,**k_),
     S_([(.74,),(g*115,146.5),(g*122,141),(g*128,135),(g*134,129.6),(g*132,124.)],3.3,.9,seed=23+j,n=3,up=.05,**k_),
     S_([(.90,),(g*140,144.),(g*143,139.5),(g*145,135),(g*144,130)],3.2,.8,seed=24+j,n=3,up=.06,**k_)]
def P3(P,w,h=None,**k):return mk([V(*p) for p in P],w,h,{'prof':FULL,'n':2,'split':.72,'fan':.5,'tip':.35,**k})
FL=[  # the flicks of the outline as drawn on the sheet, and the short ends beside the neck
 P3([(14.6,1.,141),(17.0,1.4,136),(17.9,1.8,131),(16.6,1.4,126.4),(14.2,.8,122.8),(14.6,.2,120.9),(16.6,-.4,122.0),(17.6,-.8,124.0)],2.3,1.05,seed=90,n=2),
 P3([(12.4,6,137),(14.4,5.4,133.5),(16.2,5,130),(14.8,4.6,125),(12.6,4,121.2),(12.6,3.4,119.5),(14.2,2.7,119.2),(15.6,2.2,120.5)],2.3,1.0,seed=91),
 P3([(11.2,7,136),(12.8,5.6,131),(12.8,4,125.5),(10.2,3.6,121),(9.1,3,118.6),(10.2,2.4,117.3),(11.6,1.9,117.3),(12.6,1.6,118.3)],2.2,1.0,seed=92),
 P3([(9.4,7,134),(10.8,5.2,129.5),(10.2,3.2,124.5),(7.9,2.6,120.6),(6.8,2.,118.2),(7.4,1.5,117.1)],2.0,.95,seed=93),
 P3([(-14.8,1.,141),(-17.4,1.4,136),(-18.8,1.8,130.8),(-17.9,1.4,126.4),(-15.5,.8,123.2),(-15.6,.2,121.5),(-17.6,-.6,122.7)],2.3,1.05,seed=94,n=2),
 P3([(-12.4,6,137),(-14.8,5.4,133.5),(-16.6,5,130),(-14.8,4.6,125),(-12.5,4,121),(-12.7,3.4,119.3),(-14.4,2.7,119.0),(-15.8,2.2,120.3)],2.3,1.0,seed=95),
 P3([(-11.2,7,136),(-12.8,5.6,131),(-12.6,4,125.5),(-10.2,3.6,121),(-9.1,3,118.6),(-10.2,2.4,117.3),(-11.6,1.9,117.3),(-12.6,1.6,118.3)],2.2,1.0,seed=96),
 P3([(-9.4,7,134),(-10.8,5.2,129.5),(-10.2,3.2,124.5),(-7.9,2.6,120.6),(-6.9,2.,118.2),(-7.8,1.5,117.3)],2.0,.95,seed=97),
]
BT=[  # back: short top layer out of the whorl
 B([(1726,118),(1650,200),(1610,320),(1630,450),(1690,590)],3.1,.75,up=.18,seed=31,n=3),
 B([(1736,120),(1742,260),(1752,400),(1738,650)],3.0,.7,up=.12,seed=32,n=3),
 B([(1746,118),(1820,200),(1858,320),(1840,450),(1786,600)],3.1,.75,up=.18,seed=33,n=3),
 B([(1722,115),(1630,165),(1540,270),(1505,400),(1500,540),(1530,680)],3.2,.8,up=.1,seed=34,n=3),
 B([(1750,115),(1842,165),(1932,270),(1967,400),(1970,540),(1940,680)],3.2,.8,up=.1,seed=35,n=3),
]
def ribbon(az,z1,g,amp,ph,w,seed,z0=141.,h=.15,flick=1.,rev=1,**k):
    """one wavy lock: comes out from under the top layer, swings in an S and ends in a full flick away from the middle of the back"""
    n=9;P=[]
    for i in range(n):
        q=i/(n-1);z=z0+(z1+1.6-z0)*q;P.append(sp(az+g*amp*np.sin(ph+q*7.2)*(.25+.75*q),z,h+np.interp(q,[0,.2,.45,1],[-1.7,-.5,0,0])+.45*np.sin(ph+1.3+q*7.2)*q))
    e=az+g*amp*np.sin(ph+7.2)
    for d,z,r in((3,.45,.15),(8,-.05,.7),(14,.35,1.5),(19,1.7,2.3)):P.append(sp(e-g*d*flick*rev,z1+z*abs(flick),h+r*abs(flick)))
    return mk(P,w,.95,{'n':2,'prof':FULL,'split':.70,'fan':.55,'seed':seed,'tip':.3,'N0':110,'soft':3.2,**k})
RB=[ribbon(a,z,np.sign(a),m,p,w,100+i,z0=t,h=.1+.3*(i%2),flick=f,rev=r) for i,(a,z,m,p,w,t,f,r) in enumerate((      # every lock has its own length, swing and flick
  (111,121.6,5,.3,2.2,137,1.1,1),(126,118.9,8,.5,2.5,139,1.35,1),(143,117.9,10,.1,2.4,140,.95,1),(158,115.7,8,.7,2.3,140,.8,-1),(173,117.3,9,.2,2.5,139,1.3,1),
  (-113,120.9,5,.5,2.2,137,1.,1),(-127,119.6,8,.1,2.4,139,.8,1),(-141,116.9,9,.7,2.4,140,1.4,1),(-156,118.2,10,.2,2.4,140,.9,-1),(-169,115.8,8,.6,2.3,139,1.2,1)))]
RB+=[ribbon(180,118.2,1,3,.4,2.5,115,z0=141,h=-.25,flick=.5),ribbon(-149,118.6,-1,8,.45,2.2,116,z0=139,h=-.35,flick=.6),ribbon(135,118.9,1,8,.3,2.2,117,z0=139,h=-.35,flick=.6)]
RB+=[ribbon(a,z,np.sign(a),4,p,2.4,120+i,z0=131,h=-1.35,flick=.22,rev=r) for i,(a,z,p,r) in enumerate((      # behind them straight short ends, they only fill
  (118,118.6,.6,1),(135,116.8,.9,1),(150,116.6,.5,1),(166,114.9,.9,-1),(180,115.6,.6,1),(-120,118.2,.7,1),(-134,117.6,.9,1),(-149,115.6,.5,1),(-163,116.3,.9,-1)))]
def line(az):a=np.abs((np.asarray(az,float)+180)%360-180);return np.interp(a,[0,20,40,55,70,85,95,104,114,130,180],[42,40,33,27,23,18,12,0,-18,-30,-38])
ALL=RB+FL+SI+BT+FR+CURL
if __name__=='__main__':
    import trimesh;O=sys.argv[1]
    if len(sys.argv)<3:
        S=Sculpt(s,ALL,step=float(os.environ.get('STEP',.24)),line=line,base=.45,seam=.28);S.skin=np.where(S.G[...,2]<139.5,9.,S.skin).astype(np.float32);t=S.high();l=reduce(t,int(os.environ.get('TRIS',18000)));S.G=None;S.s=None
        for n,x in(('hi',(np.array(t.vertices),np.array(t.faces))),('lo',(np.array(l.vertices),np.array(l.faces))),('S',S)):pickle.dump(x,open(f'{O}_{n}.pkl','wb'))
    else:
        import hairpaint_o;hairpaint_o.go(O)
