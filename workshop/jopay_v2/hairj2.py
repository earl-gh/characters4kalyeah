"""Jopay: shoulder long layered hair, parted on her left, drawn over the sheet: front masses in the front picture, back masses in the back picture. python3 hairj2.py OUT | OUT paint"""
import sys,os;sys.path.insert(0,'../../kitskill/scripts/wear')
from hairsculpt import *
C0=V(0,1.5,160.);YC=1.
_z=[120,126,134,142,150,156,162,168,174,179,182,184,185.4]
AR=[12.5,14,17.2,19.2,20.3,20.9,21.0,20.4,18.6,15.0,11.0,6.8,.05]      # half width on her right, on her left
AL=[12.5,14,16.8,18.4,19.4,20.0,20.2,19.6,17.9,15.0,11.0,6.5,.05]
YF=[-6.,-6.5,-7,-8.5,-11.5,-15.6,-17.6,-17.9,-16.2,-12.6,-9.,-5.5,.95]
YB=[14.5,16.,17.8,19.6,20.8,21.4,21.5,20.6,18.3,14.6,10.9,7.,1.05]
from scipy.interpolate import PchipInterpolator as PC
_f=[PC(_z,q) for q in(AR,AL,YF,YB)];E_=2.25
def sec(z,h=0.):
    z=np.clip(z,120,185.4);r,l,f,b=(q(z) for q in _f);k=1+h/20.;return r*k,l*k,(YC-f)*k,(b-YC)*k
def inside(p):
    r,l,f,b=sec(p[...,2]);a=np.where(p[...,0]<0,r,l);d=np.where(p[...,1]<YC,f,b);g=(np.abs(p[...,0])/np.maximum(a,.05))**E_+(np.abs(p[...,1]-YC)/np.maximum(d,.05))**E_;return (g<1)&(p[...,2]<185.35)
def env(d):
    d=nz(np.asarray(d,float));a=np.zeros(d.shape[:-1]);b=a+48.
    for _ in range(24):m=(a+b)/2;i=inside(C0+d*m[...,None]);a=np.where(i,m,a);b=np.where(i,b,m)
    return (a+b)/2
DEPTH=1.05;s=Skull(C0,lambda d:env(d)-DEPTH)
H0_=(-.5,-.05,.15,.1,-.1)
def fr(x,z,h=0.,y=None,back=False):
    """a place of the sheet laid on the outside of the hair; h: higher or lower than it"""
    if y is None:
        zz=min(z+0.,185.);r,l,f,b=sec(zz,h);a=r if x<0 else l;q=min(abs(x)/a,.985);k=(1-q**E_)**(1/E_);y=YC+(b if back else -f)*k
    return V(x,y,z)
def bk(X,Y,h=0.,y=None):return fr((797-X)/28.8,185.2-(Y-62)/28.8,h,y,True)
def sp(az,z,h=0.):
    """a place on the side: way round (90 her left) and height"""
    a=np.radians(az);u=V(np.sin(a),-np.cos(a));r,l,f,b=sec(z,h);k=((abs(u[0])/(l if u[0]>0 else r))**E_+(abs(u[1])/(b if u[1]>0 else f))**E_)**(-1/E_);return V(u[0]*k,YC+u[1]*k,z)
def pt(k,h=0.):
    """the part: 0 at the hairline in front, 1 the whorl"""
    x=np.interp(k,[0,.5,1],[8.6,8.0,5.2]);y=np.interp(k,[0,.5,1],[-9.5,.5,11.5]);r=nz(V(x,y,np.interp(k,[0,.5,1],[180.6,183.,179.3]))-C0);return C0+r*(env(r)+h)
def S_(P,w,h=None,hs=H0_,up=0.,**k):
    """side mass. P: root on the part (k), then (way, height), a tip of three numbers is a free place"""
    if len(P[0])==1:      # over the head on the shortest way
        a=nz(pt(P[0][0])-C0);b=nz(sp(*P[1])-C0);w_=np.arccos(a@b);X=[nz(np.sin((1-e)*w_)*a+np.sin(e*w_)*b) for e in (.33,.66)];P=[P[0]]+[('d',x) for x in X]+list(P[1:])
    q=np.linspace(0,1,len(P));v=np.interp(q,np.linspace(0,1,len(hs)),hs)+up;pts=[C0+p[1]*(env(p[1])+v[i]) if p[0]=='d' else pt(p[0],v[i]) if len(p)==1 else V(*p) if len(p)==3 else sp(*p,v[i]) for i,p in enumerate(P)];m=pts[len(pts)//2];o=nz(m-V(0,YC,min(m[2],166.)));return Mass(pts,w,h or w*.46,**{'n':3,'N0':90,'prof':WIDE,'soft':2.5,'out':tuple(o),'split':.68,'fan':.6,'groove':1.,'short':(.76,.95),**k})
_M=Mass
def Mass(P,w,h=None,tip=1.7,**k):
    P=[np.asarray(p,float) for p in P];P[-1]=P[-1]+nz(P[-1]-P[-2])*tip;return _M(P,w,h,**k)
WIDE=([0,.08,.25,.5,.72,.88,1],[.35,.6,.9,1.,.86,.5,0.]);LONG=([0,.06,.2,.45,.68,.85,1],[.35,.55,.85,1.,.88,.52,0.])
CAP=([0,.08,.25,.5,.74,.9,1],[.85,.92,1.,1.,.84,.46,0.]);H0=(-.5,-.05,.15,.1,-.1)
def M(P,w,h=None,hs=H0,up=0.,back=False,**k):
    q=np.linspace(0,1,len(P));v=np.interp(q,np.linspace(0,1,len(hs)),hs)+up;f=bk if back else fr
    pts=[f(*p[:2],v[i],p[2] if len(p)>2 else None) for i,p in enumerate(P)]
    m=pts[len(pts)//2];o=nz(m-V(0,YC,min(m[2],166.)));return Mass(pts,w,h or w*.46,**{'n':2,'N0':90,'prof':WIDE,'soft':2.5,'out':tuple(o),'split':.6,'fan':.8,'groove':1.,'short':(.76,.95),**k})
FR=[
 M([(7.5,180.3),(1.4,174.6),(-5.4,167.6),(-9.6,163.6)],3.2,.8,up=-.75,seed=9,n=1,tip=.2),  # the big sweep to her right, from the lowest at the part to the outside
 M([(8.9,179.5),(8.6,174),(7.4,169.5),(3.4,163.7)],.8,.5,up=.0,n=1,seed=1,fan=.5),
 M([(8.7,180.3),(7.0,175.5),(3.6,169.5),(-.6,163.8),(-5.0,159.2)],2.0,.95,up=.55,seed=2,n=3,split=.62,fan=.7),
 M([(8.4,180.8),(4.4,176.5),(-1.6,170.4),(-6.6,164.8),(-12.2,159.6)],2.9,1.15,up=.1,seed=3,n=3),
 M([(8.0,181.2),(1.8,178.2),(-5.6,171.6),(-11.6,164.2),(-16.4,155.8)],3.9,1.3,up=.5,seed=4,n=4,split=.8,fan=.35),
 M([(7.6,181.7),(.0,181.),(-8.6,177.2),(-14.6,169.8),(-17.6,161),(-18.4,151.5)],3.1,1.25,up=.1,seed=5,n=3),
]
LF=[
 M([(9.0,179),(9.6,174),(11.7,169,-12.2),(13.8,163,-9.),(14.8,154,-6.6)],1.7,.8,hs=(-.6,-1.1,-1.3,-1.2),seed=19,n=1,fan=.4,tip=.6),  # her left side of the part
 M([(9.6,180.),(11.0,173.5),(13.9,165.5,-9.6),(15.8,157,-7.6),(15.5,148,-6.2),(13.1,138,-6.),(8.8,127.9,-7.6)],2.7,1.1,up=.3,seed=20,n=3,prof=LONG,split=.7,fan=.5),
 M([(10.,180.7),(13.2,176.5),(16.2,167.5),(18.0,157,-5.5),(17.4,146,-4.5),(14.4,132,-5.5)],2.7,1.05,up=-.1,seed=21,n=2,prof=LONG),
]
SD=[  # front locks and flicked layers at both sides
 M([(-14.0,166,-9.),(-15.4,158,-7.6),(-15.5,148,-6.2),(-13.4,138,-6.),(-9.2,128.1,-7.6)],2.7,1.1,up=-.3,seed=30,n=3,prof=LONG,split=.7,fan=.5,hs=(-2.2,-.6,.1,.1,0)),
 M([(-16.2,163,-6.5),(-17.6,154,-5.2),(-17.2,144,-4.5),(-13.2,130.,-5.5)],2.5,.95,seed=31,n=2,prof=LONG,hs=(-2.,-.3,.1,0)),
]
B=lambda P,w,h=None,**k:M(P,w,h,**{'back':True,'hs':(-.15,.0,.15,.1,-.1),**k})
BT=[  # back: top layer out of the whorl
 B([(620,255),(500,270),(380,420),(330,640),(262,850,11.5)],2.4,1.1,up=.55,seed=51,n=2),
 B([(640,268),(530,330),(450,520),(425,780),(400,1055)],2.5,1.15,up=.3,seed=52,n=3),
 B([(648,275),(580,440),(560,680),(620,880),(742,1065)],2.5,1.15,up=.1,seed=53,n=3),
 B([(655,275),(650,400),(665,600),(690,900)],3.1,1.05,up=.35,seed=54,n=2),
 B([(662,272),(745,430),(810,660),(840,900),(790,1195)],3.2,1.35,up=.45,seed=55,n=4),
 B([(672,268),(840,350),(960,560),(1020,820),(962,1095)],3.0,1.3,up=.15,seed=56,n=3),
 B([(680,262),(900,290),(1080,430),(1210,660),(1335,872,11.)],3.2,1.2,up=.15,seed=57,n=3),
]
BM=[  # middle layer
 B([(470,680),(480,900),(470,1080),(378,1268)],2.0,1.05,seed=73,n=2,hs=(-1.8,-.4,.1,.1)),
 B([(560,760),(560,960),(550,1120),(498,1306)],1.6,.9,seed=74,n=1,hs=(-1.8,-.4,0,0)),
 B([(1060,640),(1100,860),(1110,1050),(1132,1275)],1.8,1.,seed=75,n=2,hs=(-1.8,-.4,0,0)),
]
SI=[  # top layer over both sides, out of the part
 S_([(.10,),(46,176),(58,168),(66,160),(72,150)],3.6,1.15,up=.0,prof=CAP,seed=150),
 S_([(.35,),(72,176),(78,168),(83,162),(24.8,-2.5,156.8)],3.7,1.15,up=.35,prof=CAP,seed=151,n=4,split=.74),
 S_([(.6,),(97,176),(102,168),(106,159),(110,149)],4.2,1.2,up=.0,prof=CAP,seed=152,n=4),
 S_([(.85,),(120,176),(125,168),(128,159),(129,148)],3.9,1.2,up=.05,prof=CAP,seed=153),
 S_([(.10,),(-46,176),(-60,168),(-68,159),(-73,148)],4.0,1.2,up=.0,prof=CAP,seed=154,n=4),
 S_([(.34,),(-74,176),(-81,168),(-86,159),(-24.9,-1.5,150.9)],4.5,1.25,up=.35,prof=CAP,seed=155,n=4,split=.76),
 S_([(.60,),(-100,176),(-105,168),(-108,158),(-110,147)],4.3,1.2,up=.0,prof=CAP,seed=156,n=4),
 S_([(.86,),(-124,176),(-127,167),(-129,157),(-129,146)],4.0,1.2,up=.0,prof=CAP,seed=157),
]
def flick(g,a,q,w,seed,top=22.,**k):
    """a layer that leaves the outline in one long bow and ends in a free tip"""
    x,y,z=q;az=lambda e:g*(a+3*e);R=np.hypot(x,y-YC);u=V(x,y-YC,0)/R;P=[sp(az(0),z+top,-1.9),sp(az(.4),z+top*.66,-.9),sp(az(.8),z+top*.40,-.1)];b=sp(az(1),z+top*.18,.35);P+=[b*.55+(V(x,y,z)-u*2.1+V(0,0,top*.18))*.45,V(x,y,z)]
    m=P[2];return Mass(P,w,.46*w,**{'n':2,'N0':90,'prof':WIDE,'soft':3.5,'out':tuple(nz(m-V(0,YC,m[2]))),'split':.6,'fan':.75,'groove':1.,'short':(.74,.92),'seed':seed,**k})
SM=[flick(*q[:4],160+i,q[4]) for i,q in enumerate((  # middle layers, the flicked ends of the outline
  (1,68,(24.4,-5.5,146.4),2.5,22),(1,88,(23.0,1.,143.),2.7,22),(1,106,(23.4,6.,147.),2.6,22),(1,122,(19.6,12.8,143),2.5,22),
  (-1,68,(-25.5,-5,144.2),2.5,22),(-1,88,(-23.6,1.,147.),2.7,20),(-1,106,(-24.2,6.,143.),2.6,22),(-1,122,(-20.4,12.8,142.),2.5,22),
  (1,60,(23.0,-5.,139.2),2.1,20),(1,79,(23.4,-1.,136.6),2.3,20),(1,97,(21.,4.,136.),2.4,20),(1,113,(22.2,9.,138.),2.4,20),
  (-1,60,(-22.6,-5,140.4),2.1,20),(-1,79,(-23.6,-1,135.7),2.3,20),(-1,97,(-21.,4,136.4),2.4,20),(-1,113,(-22.2,9,136.6),2.4,20)))]+[
 *[S_([(g*a,154),(g*(a+1),147),(g*(a+2),140),(g*(a+3),z)],2.6,1.05,hs=(-1.7,-1.0,-.9,-1.),seed=180+i,n=3,prof=LONG) for i,(g,a,z) in enumerate((
  (1,60,132.5),(1,78,133.9),(1,96,132.9),(1,114,131.8),(1,130,130.6),(-1,60,132.6),(-1,78,134.),(-1,96,132.6),(-1,114,131.4),(-1,130,130.3)))],
]
INN=[B([(a,1000),(a+2,1200),(a+4,1400),(a+(805-a)*.06,z)],3.0,1.,hs=(-1.2,-1.5,-1.6,-1.5),seed=200+i,n=2,prof=LONG,tip=.5) for i,(a,z) in enumerate(((330,1560),(450,1600),(570,1630),(690,1660),(805,1680),(920,1660),(1040,1630),(1160,1600),(1280,1560)))]
LOW=[B([(a,900+20*(i%2)),(b,1150),(c,1400),(d,e)],w,1.,hs=(-1.9,-.9,-.5,-.4),seed=90+i,n=2,prof=LONG,split=.66) for i,(a,b,c,d,e,w) in enumerate((
 (360,310,330,442,1625,2.1),(470,430,460,622,1697,2.3),(600,580,630,740,1700,2.2),(760,770,790,792,1755,2.6),(920,940,930,868,1705,2.2),(1060,1080,1090,1016,1652,2.2),(1180,1220,1240,1160,1605,2.0),(1250,1290,1310,1308,1490,1.8),(290,270,280,390,1590,1.8)))]
LOOSE=[M([(4.6,184.2,-4),(2.,185.2,-4),(-1.5,185.6,-4)],.35,.28,n=0,hs=(0,),seed=120),
 M([(-13.,179.6,-6),(-17.,175.9,-6),(-20.6,171,-6),(-21.7,166,-5),(-21.6,160.6,-5)],.36,.28,n=0,hs=(0,),seed=121),
 M([(10,181.4,-6),(13.2,181.2,-6),(15.9,179.0,-6)],.36,.28,n=0,hs=(0,),seed=122)]
def line(az):a=np.abs((np.asarray(az,float)+180)%360-180);return np.interp(a,[0,20,40,55,70,90,110,130,180],[40,34,20,2,-8,-22,-34,-46,-48])
ALL=INN+LOW+BM+SM+SD+BT+SI+FR+LF+LOOSE
def pack(O,v,n=None):pass
if __name__=='__main__':
    import trimesh;O=sys.argv[1]
    if len(sys.argv)<3:
        S=Sculpt(s,ALL,step=float(os.environ.get('STEP',.24)),line=line,base=.5,seam=.3);t=S.high();l=reduce(t,int(os.environ.get('TRIS',19000)));S.G=None;S.s=None
        for n,x in(('hi',(np.array(t.vertices),np.array(t.faces))),('lo',(np.array(l.vertices),np.array(l.faces))),('S',S)):pickle.dump(x,open(f'{O}_{n}.pkl','wb'))
    else:
        S=pickle.load(open(O+'_S.pkl','rb'));v,f=pickle.load(open(O+'_lo.pkl','rb'));SZ=int(os.environ.get('SIZE',2048));v,n,u,i=unwrap(trimesh.Trimesh(v,f,process=False),SZ);b=bake(S,v,n,u,i,SZ);paint(S,b,O,((18,15,14),(34,30,29),(62,56,53),(46,41,39),(10,8,8),(11,9,9)),.3,(96,89,86),.30,.07,hairs=.06);np.savez(O+'_m.npz',v=v,n=n,u=u,i=i)
