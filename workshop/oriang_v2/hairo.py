"""Oriang's hair: a chin long bob with a middle part, soft bangs to both sides and wavy ends that flip out. Drawn over the sheet: q are dots of t/shh.png (portrait left, back view right). The depth comes from the original hair.  python3 hairo.py OUT | OUT paint"""
import sys,os;sys.path.insert(0,'../../sk/scripts/wear')
from hairsculpt import *
from scipy.interpolate import PchipInterpolator as PC
C0=V(-.3,-2.,134.);YC=-2.;TOPZ=151.5
_z=[108,114,118,121,124,128,131,134,137,140,143,146,148,150,150.8,TOPZ]      # the outline of the sheet less the thickness of the locks; from the side a round head, the nape comes in
AR=[10,11,11.6,12.4,13.8,15.6,16.0,15.7,14.3,13.6,13.0,11.5,9.8,6.9,4.6,.05]
AL=[10,11,11.5,12.3,13.7,15.5,16.0,15.6,14.1,13.6,12.9,11.4,9.6,6.7,4.4,.05]
YF=[-6,-6.3,-6.7,-7.,-7.7,-10.2,-12.1,-14.0,-14.8,-15.3,-15.0,-13.5,-11.4,-7.8,-5.6,-2.05]
YB=[8.4,9.2,10.2,11.1,12.2,13.9,15.2,16.0,16.1,15.3,13.7,11.5,9.2,5.6,3.3,-1.95]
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
    y=np.interp(k,[0,.5,1],[-12.4,-3.,8.0]);z=np.interp(k,[0,.5,1],[148.9,152.,148.9]);r=nz(V(-.35,y,z)-C0);return C0+r*(env(r)+h)
def mk(pts,w,h,k):
    P=[np.asarray(p,float) for p in pts];t=k.pop('tip',.7);P[-1]=P[-1]+nz(P[-1]-P[-2])*t;o=nz(P[0]-(C0 if P[0][2]>139 else V(0,YC,P[0][2])))
    return Mass(P,w,h or w*.46,**{'n':2,'N0':90,'prof':WIDE,'soft':2.2,'out':tuple(o),'split':.6,'fan':.7,'groove':1.,'short':(.76,.95),**k})
WIDE=([0,.08,.25,.5,.72,.88,1],[.30,.55,.9,1.,.86,.5,0.]);LONG=([0,.06,.2,.45,.68,.85,1],[.30,.5,.85,1.,.9,.56,0.]);FULL=([0,.08,.3,.55,.72,.86,.95,1],[.6,.9,1.,1.,.82,.58,.32,0.]);CAP=([0,.06,.2,.5,.74,.9,1],[.95,1.,1.05,1.,.86,.5,0.])
H0=(-.75,-.05,.15,.1,-.1)
def hv(hs,up,n):q=np.linspace(0,1,n);return np.interp(q,np.linspace(0,1,len(hs)),hs)+up
import json as _j
_HV=pickle.load(open('hd.pkl','rb')) if os.path.exists('hd.pkl') else None
def ear(x,z):
    q=_HV;d=(q[:,0]-x)**2+(q[:,2]-z)**2;m=(d<1.1**2)&(q[:,1]<4);return float(q[m,1].min()) if m.any() else -4.
def face_y(x,z):      # the skin as seen from the front
    q=_HV;d=(q[:,0]-x)**2+(q[:,2]-z)**2;k=np.argsort(np.where(q[:,1]<-3.5,d,1e9))[:3];return float(q[k,1].min()) if d[k[0]]<2.2 else 9.
def F(P,w,h=None,hs=H0,up=0.,back=False,lift=.75,**k):
    v=hv(hs,up,len(P));c=qb if back else qf;Q=[on(*c(*p[:2]),v[i],p[2] if len(p)>2 else None,back) for i,p in enumerate(P)]
    if not back:Q=[V(q[0],min(q[1],face_y(q[0],q[2])-lift),q[2]) if len(p)<3 else q for q,p in zip(Q,P)]      # a lock lies on the forehead, never in it
    return mk(Q,w,h,k)
B=lambda P,w,h=None,**k:F(P,w,h,**{'back':True,**k})
def S_(P,w,h=None,hs=H0,up=0.,**k):
    """P: root on the part (k,), then (way, height); three numbers are a free place"""
    if len(P[0])==1:
        a=nz(pt(P[0][0])-C0);b=nz(sp(*P[1])-C0);w_=np.arccos(a@b);X=[nz(np.sin((1-e)*w_)*a+np.sin(e*w_)*b) for e in (.33,.66)];P=[P[0]]+[('d',x) for x in X]+list(P[1:])
    v=hv(hs,up,len(P));return mk([C0+p[1]*(env(p[1])+v[i]) if p[0]=='d' else pt(p[0],v[i]) if len(p)==1 else V(*p) if len(p)==3 else sp(*p,v[i]) for i,p in enumerate(P)],w,h,k)
PNT=([0,.08,.3,.50,.66,.82,1],[.45,.75,1.,.90,.58,.26,.0])      # locks of the fringe end in a point
E0=(-.75,-.05,.1,.05,-.1);FK=dict(prof=PNT,split=.34,fan=.95,tip=1.9,short=(.78,1.),soft=2.)
_F=F
def cut(q,t):      # only the root part of a lock: the fringe you see is made of the long locks of hairwisp.py, this is the hair under it
    q=[np.array(p[:2],float) for p in q];l=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(q,q[1:])])];u=np.linspace(0,l[-1]*t,5);return [tuple(np.interp(x,l,[p[i] for p in q]) for i in(0,1)) for x in u]
def F(q,*a,**k):
    if k.get('prof') is PNT:q=cut(q,.60);k={**k,'tip':.5}      # the ends stop over the brow, so the eyes stay free when the head goes down in a run
    return _F([(p[0],p[1]-.13*max(p[1]-370,0),*p[2:]) for p in q],*a,**k)
FR=[  # bangs, her right: drawn along the locks of the sheet
 F([(566,140),(440,235),(335,360),(250,480),(165,540,-5.0),(115,610,-2.2),(105,700,-.8)],2.0,.95,up=.35,seed=1,n=2,split=.62),
 F([(568,146),(450,260),(375,370),(328,455),(300,528)],1.5,.55,up=.05,seed=2,n=4,hs=E0,lift=.45,**FK),
 F([(572,150),(510,255),(450,350),(388,420),(312,482)],1.45,.55,up=.25,seed=3,n=4,hs=E0,lift=.45,**FK),
 F([(574,155),(560,270),(532,355),(470,425),(372,472)],1.15,.5,up=.12,seed=4,n=3,hs=E0,lift=.5,**FK),
 F([(570,160),(562,250),(548,320),(508,385),(440,440)],.85,.45,up=.2,seed=7,n=2,hs=E0,lift=.45,**FK),
 # her left: the short tuft over the middle, then the sweep to the side
 F([(586,155),(628,250),(640,330),(618,405),(556,466)],1.0,.5,up=.25,seed=6,n=3,hs=E0,lift=.5,**{**FK,'fan':.95}),
 F([(590,155),(650,250),(662,330),(650,395),(604,462)],.75,.42,up=.1,seed=12,n=2,hs=E0,lift=.5,**FK),
 F([(588,150),(660,265),(695,360),(745,435),(838,488)],1.35,.55,up=.18,seed=8,n=4,hs=E0,lift=.5,**FK),
 F([(592,146),(690,240),(765,345),(815,432),(852,522)],1.5,.55,up=.05,seed=13,n=4,hs=E0,lift=.45,**FK),
 F([(594,143),(710,240),(805,355),(880,455),(950,512,-6.4),(1002,478,-5.8)],1.9,.9,up=.45,seed=9,n=3,split=.6),
 F([(596,140),(760,215),(880,330),(950,420),(1012,510,-4.2),(1040,600,-1.6)],2.1,.95,up=.05,seed=10,n=2),
]
def side(g,y,z):
    q=_HV;z=min(z,133.6);m=(np.abs(q[:,1]-y)<1.1)&(np.abs(q[:,2]-z)<1.3)&(q[:,0]*g>0);return g*float(np.abs(q[m,0]).max())
def lock(g,az,Y,seed,w=1.,h=.55,**k):      # roots inside the big hair, then flat down the side of the head
    P=[sp(g*az[0],az[1],-1.2)]+[(side(g,y,z)+g*q,y,z) for y,z,q in Y];return mk([V(*p) for p in P],w,h,{'n':2,'tip':.3,'seed':seed,'prof':LONG,'out':(g,-.25,0.),'soft':2.6,**k})
CURL=[]      # the side of the head round the ear, closed: temple and sideburn before it, a sweep that rests on it, hair right behind it
for g,j in((-1,0),(1,40)):
    Q=lambda P,w,h,q,**k:mk([V(g*a,b,c) for a,b,c in P],w,h,{'n':3,'tip':.5,'seed':q+j,'prof':LONG,'out':(g,-.3,0.),'soft':2.6,'split':.5,'fan':.6,**k})
    CURL+=[Q([(8.6,-11.6,143.0),(9.2,-11.0,140.0),(9.7,-9.7,137.2),(10.3,-8.0,134.4),(10.85,-6.9,131.8),(11.0,-6.5,129.2),(11.3,-6.2,127.6)],1.7,.75,5),
     Q([(9.9,-8.6,143.2),(11.0,-7.6,140.2),(11.3,-6.6,137.2),(11.3,-6.0,134.6),(11.4,-5.7,132.2),(11.7,-5.5,130.0)],1.7,.8,6),
     Q([(10.4,-9.4,142.6),(11.6,-8.0,139.4),(12.6,-5.6,136.9),(13.5,-3.0,135.6),(14.4,-.2,133.9),(14.9,1.8,130.6),(14.7,2.8,127.0)],1.9,1.0,7,out=(g,-.1,.5)),
     Q([(11.0,-6.0,141.4),(12.2,-4.0,138.4),(13.1,-1.2,136.2),(13.7,1.4,133.0),(13.7,2.8,129.0),(13.0,3.2,125.0)],2.0,1.1,8,out=(g,.1,.4)),
     Q([(10.6,1.4,138.0),(11.3,1.9,134.0),(11.5,2.1,130.0),(11.0,2.2,126.0),(10.2,2.5,122.6),(9.7,2.5,120.4)],2.4,1.5,9,out=(g,-.2,0.)),
     Q([(10.2,3.4,137.0),(10.8,3.9,132.0),(10.6,4.2,127.0),(9.7,4.2,123.0),(9.2,3.8,120.0)],2.6,1.5,10,out=(g,.3,0.))]
EB=dict(n=2,tip=.4,prof=LONG,soft=2.4,split=.6,fan=.6)      # the red lock before each ear, waved as on the sheet
CURL+=[mk([V(*p) for p in P],.95,.45,dict(EB,seed=q,out=(g,-.35,0.))) for g,q,P in((-1,11,[(-10.2,-9.6,141.5),(-10.2,-8.3,137.8),(-10.6,-6.7,135.0),(-10.7,-6.9,132.0),(-11.3,-6.5,129.8),(-12.6,-5.2,128.2),(-13.6,-5.0,126.6),(-13.2,-5.7,124.6)]),
   (1,51,[(10.0,-9.6,141.5),(10.0,-8.4,137.8),(10.5,-6.7,135.),(10.7,-7.0,132.),(11.0,-6.7,129.8),(12.0,-5.5,128.),(12.9,-5.0,126.4),(12.4,-5.7,124.4)]))]
SI=[]      # from the part over both sides, above the ear and behind it down into the wave. Wide and flat, one lies on the next
for g in(1,-1):
    j=0 if g>0 else 50;k_=dict(prof=CAP,fan=.5,groove=.5)
    for q,(a,w,up,Z,A_) in enumerate((      # start on the part, half width, height over the next one, way down
      (.0,1.7,.30,(146.,142.,139.,137.,134.),(30,46,62,76,88)),(.08,1.8,.0,(146.3,141.4,137.4,133.6,129.6),(46,62,78,92,101)),(.18,1.8,.38,(146.5,141.2,136.6,131.4,127.4),(56,72,88,102,109)),
      (.28,1.9,.02,(146.5,141,135.8,130.2,125.4),(67,82,96,107,113)),(.40,1.9,.36,(146.5,141,135.4,129.8,124.8),(80,92,104,112,118)),(.52,1.9,.05,(146.5,141,135,129.6,124.4),(93,103,111,120,124)),
      (.64,1.9,.36,(146.5,141,135,129.6,124.2),(106,113,120,127,128)),(.76,1.9,.04,(146.5,141,135,129.6,124.),(118,125,130,135,133)),(.90,2.3,.16,(144.,139.5,135,130,126.),(140,143,145,144,142)))):
        SI.append(S_([(a,)]+[(g*x,z) for x,z in zip(A_,Z)],w,.78,seed=19+j+q,n=3,up=up,prof=CAP,fan=.7,groove=1.3,split=.55))
def P3(P,w,h=None,**k):return mk([V(*p) for p in P],w,h,{'prof':FULL,'n':2,'split':.66,'fan':.6,'tip':1.1,**k})
FL=[  # the flicks of the outline as drawn on the sheet, and the short ends beside the neck
 P3([(11.8,3.,141),(14.9,1.6,136.4),(17.3,.2,131),(16.6,1.2,126.4),(14.4,2.0,122.8),(14.6,.2,120.9),(16.6,-.4,121.6),(17.7,-.8,123.2)],2.3,1.05,seed=90,n=2),
 P3([(12.4,6.5,137),(14.4,4.4,133.5),(16.2,2.8,130),(14.8,3.8,125),(12.6,5.0,121.2),(12.6,4.2,119.5),(14.2,2.7,119.2),(15.6,1.6,120.5)],2.3,1.0,seed=91),
 P3([(11.2,7,136),(12.8,6.6,131),(12.8,4.6,125.5),(10.2,2.8,121),(9.1,3,118.6),(10.2,2.4,117.3),(11.6,1.9,117.3),(12.6,1.6,118.3)],2.2,1.0,seed=92),
 P3([(9.4,7,134),(10.8,5.2,129.5),(10.2,3.2,124.5),(7.9,2.6,120.6),(6.8,2.,118.2),(7.4,1.5,117.1)],2.0,.95,seed=93),
 P3([(-11.8,3.,141),(-15.0,1.6,136.4),(-17.4,.2,130.8),(-16.8,1.2,126.4),(-14.8,2.0,123.2),(-14.74,.2,121.5),(-16.63,-.6,122.7)],2.3,1.05,seed=94,n=2),
 P3([(-11.72,6.5,137),(-13.99,4.4,133.5),(-15.69,2.8,130),(-13.99,3.8,125),(-11.81,5.0,121),(-12.00,3.4,119.3),(-13.61,2.7,119.0),(-14.93,2.2,120.3)],2.3,1.0,seed=95),
 P3([(-10.58,7,136),(-12.10,5.6,131),(-11.91,4,125.5),(-9.64,3.6,121),(-8.60,3,118.6),(-9.64,2.4,117.3),(-10.96,1.9,117.3),(-11.91,1.6,118.3)],2.2,1.0,seed=96),
 P3([(-8.88,7,134),(-10.21,5.2,129.5),(-9.64,3.2,124.5),(-7.47,2.6,120.6),(-6.52,2.,118.2),(-7.37,1.5,117.3)],2.0,.95,seed=97),
]
TAP=([0,.08,.3,.5,.66,.80,.92,1],[.6,.9,1.,.94,.74,.48,.22,0.])
def crown(k,az,z1,amp,ph,w,seed,up=.3,g=1,wave=.55,**q):
    """a lock of the top layer: out of the whorl, over the round back of the head, in a slow S, the end lifts off and turns"""
    P=[(k,)];Z=np.r_[146.8,np.linspace(143.2,z1+1.2,6)]
    for i,z in enumerate(Z):t=(146.8-z)/(146.8-z1);P.append((np.sign(az)*(180-(180-abs(az))*(.72+.28*min(t*2.,1)))+g*amp*np.sin(ph+t*5.4)*t,z))
    P+=[(az+g*(amp*np.sin(ph+5.6)+2),z1-.6)]
    a=nz(pt(P[0][0])-C0);b=nz(sp(*P[1])-C0);w_=np.arccos(np.clip(a@b,-1,1));X=[nz(np.sin((1-e)*w_)*a+np.sin(e*w_)*b) for e in(.33,.66)];n=len(P)-1;Q=[pt(P[0][0],up-.7)]+[C0+d*(env(d)+up) for d in X]
    for i,p in enumerate(P[1:]):t=i/(n-1);Q.append(sp(*p,up+wave*np.sin(ph*1.3+.6+t*6.)*t+.35*sm((t-.72)/.28)))
    return mk(Q,w,1.05,{'n':3,'prof':TAP,'split':.45,'fan':.8,'seed':seed,'tip':1.2,'N0':110,'soft':2.6,'groove':1.35,'short':(.72,.98),**q})
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
_J=lambda i:.28*np.sin(i*2.4+1.)      # neighbours wave together, only a little apart
BT=[crown(k,a,z,5.5+.8*np.sin(i*1.7),.55+_J(i),w,30+i,up=u*.42,wave=.3,g=1 if a>0 else -1) for i,(k,a,z,m,p,w,u,g) in enumerate((      # own length, swing and height for each, the lower ones first
  (.86,112,128.6,6,.4,2.3,.05,1),(.90,134,127.4,8,1.1,2.3,.10,1),(.95,157,126.2,9,.3,2.3,.05,-1),(1.,180,127.0,8,.9,2.2,.12,1),(.95,-158,125.8,8,.6,2.3,.05,1),(.90,-136,127.8,9,.2,2.3,.12,-1),(.86,-113,128.9,6,.8,2.3,.05,-1),
  (.88,122,133.4,6,.9,1.9,.75,-1),(.93,146,131.6,8,.2,2.0,.80,1),(.98,169,133.0,8,.7,1.9,.85,-1),(.98,-170,131.2,7,.1,1.9,.80,1),(.93,-147,133.2,8,1.0,2.0,.75,-1),(.88,-123,132.2,6,.5,1.9,.75,1),(1.,178,131.0,5,1.4,2.0,.30,1),(.97,152,134.5,5,.2,1.8,.35,1),(.97,-154,134.0,5,.9,1.8,.35,1)))]
def ribbon(az,z1,g,amp,ph,w,seed,z0=141.,h=.15,flick=1.,rev=1,**k):
    """one wavy lock: comes out from under the top layer, swings in an S and ends in a full flick away from the middle of the back"""
    n=9;P=[];z1=z1+(2.6 if seed<115 else .8);flick=flick*.12;h=min(h,.1)-.75      # only the body under the long locks of hairwisp.py
    for i in range(n):
        q=i/(n-1);z=z0+(z1+1.6-z0)*q;P.append(sp(az+g*amp*np.sin(ph+q*7.2)*(.25+.75*q),z,h+np.interp(q,[0,.2,.45,1],[-1.7,-.5,0,0])+.85*np.sin(ph+1.3+q*7.2)*q))
    e=az+g*amp*np.sin(ph+7.2)
    for d,z,r in((3,.45,.1),(7,-.15,.45),(11,.0,1.4),(15,.9,2.7)):P.append(sp(e-g*d*flick*rev,z1+z*abs(flick),h+r*abs(flick)))
    return mk(P,w*.90,1.1,{'n':3,'groove':1.35,'prof':TAP,'split':.50,'fan':.8,'seed':seed,'tip':1.1,'N0':110,'soft':3.2,**k})
RB=[ribbon(a,z,g,7.+np.sin(i*1.9),.45+_J(i+3),w,100+i,z0=t,h=h,flick=f,rev=r) for i,(a,z,g,m,p,w,t,h,f,r) in enumerate((      # every lock has its own length, swing, height and flick
  (110,121.4,1,5,.3,2.2,137,.1,1.1,1),(121,119.6,1,8,1.0,2.2,138,.65,1.3,1),(133,118.6,1,9,.1,2.3,138,.05,1.0,1),(145,117.2,1,9,.8,2.2,138,.7,1.2,1),(157,116.2,1,8,.3,2.3,138,.0,.9,-1),(169,117.6,1,8,1.1,2.1,138,.7,1.3,1),
  (-111,120.8,-1,5,.5,2.2,137,.1,1.,1),(-122,119.2,-1,8,.1,2.2,138,.65,1.1,1),(-134,117.8,-1,9,.9,2.3,138,.05,1.3,1),(-146,118.4,-1,9,.2,2.2,138,.7,.9,-1),(-158,116.0,-1,8,.7,2.3,138,.0,1.2,1),(-170,117.0,-1,8,.1,2.1,138,.7,1.1,1)))]
RB+=[ribbon(180,118.2,1,3,.4,2.5,115,z0=141,h=-.25,flick=.5),ribbon(-149,118.6,-1,8,.45,2.2,116,z0=139,h=-.35,flick=.6),ribbon(135,118.9,1,8,.3,2.2,117,z0=139,h=-.35,flick=.6)]
RB+=[ribbon(a,z,np.sign(a),2.5,p,3.1,120+i,z0=136,h=-1.15,flick=.22,rev=r) for i,(a,z,p,r) in enumerate((      # behind them straight short ends, they only fill
  (118,118.6,.6,1),(135,116.8,.9,1),(150,116.6,.5,1),(166,114.9,.9,-1),(180,115.6,.6,1),(-120,118.2,.7,1),(-134,117.6,.9,1),(-149,115.6,.5,1),(-163,116.3,.9,-1)))]
def line(az):a=np.abs((np.asarray(az,float)+180)%360-180);return np.interp(a,[0,20,40,55,70,85,95,104,114,130,180],[42,40,33,27,23,18,12,0,-18,-30,-38])
ALL=RB+SI+BT+FR+CURL
if __name__=='__main__':
    import trimesh;O=sys.argv[1]
    if len(sys.argv)<3:
        S=Sculpt(s,ALL,step=float(os.environ.get('STEP',.24)),line=line,base=.45,seam=.17);S.skin=np.where(S.G[...,2]<139.5,9.,S.skin).astype(np.float32);t=S.high();l=reduce(t,int(os.environ.get('TRIS',22000)));S.G=None;S.s=None
        for n,x in(('hi',(np.array(t.vertices),np.array(t.faces))),('lo',(np.array(l.vertices),np.array(l.faces))),('S',S)):pickle.dump(x,open(f'{O}_{n}.pkl','wb'))
    else:
        import hairpaint_o;hairpaint_o.go(O)
