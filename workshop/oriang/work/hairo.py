"""hair of Oriang: chin length, wavy, black that runs out in copper. Part in the middle, fringe with a small opening, ends flick out. Traced from the sheet, sculpted as one solid.
python3 hairo.py          sculpt and net
python3 hairo.py paint    sheet, skin under the hair"""
import sys,pickle;sys.path.insert(0,'../../skill/scripts/wear')
from hairsculpt import *
Q=pickle.load(open('parts.pkl','rb'))['P'];HV,HF=Q['head'][:2];tg=np.load('head.npz')['tag'];C0=V(0,-.4,136.);O='hair/h'
ZS=[114,118,121.3,124.4,129.4,132.9,138.4,143.8,147.5,149.8,151.6,152.3];AA=[15.0,15.4,15.9,16.6,17.5,17.3,15.4,13.2,11.0,9.2,4.6,2.];BB=[10,11.4,12.9,14.1,15.3,15.7,15.4,13.7,11.4,9.4,4.6,2.];FF=[13,13,13,13,14,14.6,15.3,15.0,12.8,10.6,5.2,2.]
def S_(az,z,h=0.):
    """outside of the hair: way round in degrees (0 front, 90 left), height"""
    r=np.radians(az);s,c=np.sin(r),np.cos(r);a=np.interp(z,ZS,AA)+h;f=np.interp(z,ZS,FF)+h;b=np.interp(z,ZS,BB)+h;p=V(np.sign(s)*abs(s)**.92*a,.4-np.sign(c)*abs(c)**.92*(f if c>0 else b),z);return p
R_=np.random.default_rng(5);J=lambda q:R_.uniform(-q,q)
dr=lambda p:nz(np.asarray(p,float)-C0)
# what the masses stand on
pt=[S_(a,z,-1.5) for a in range(0,360,9) for z in(120,123,126,129.4,133,136,139,142,145,147.5,149.8,151.3)]+[V(0,0,150.9)]
s=Skull.of(np.array(pt),C0,.5)
def line(az):a=np.abs((np.asarray(az,float)+180)%360-180);return np.interp(a,[0,20,40,58,72,90,101,110,125,180],[42,40,33,24,17,13,4,-25,-46,-50])
sg_=lambda g,a:g*a
CURT=[];UNDER=[];FR=[]
LONG=([0,.08,.25,.5,.72,.85,.93,1],[.45,.7,.92,1.,1.05,.88,.46,0.])
def lock(g,az,zend,w,h=.9,inn=0.,flick=2.0,turn=5.,yr=None,ph=0.,amp=1.15,n=2,seed=0,z0=150.6,**k):
    """one lock: from the part over the head, down behind the ear, the end turns out and up"""
    yr=np.interp(az,[70,180],[-5.,5.]) if yr is None else yr;P=[V(g*.35,yr,151.0-inn*.6+.10*max(0,4-abs(yr))),V(g*np.sin(np.radians(az))*3.2,yr+(1 if az>90 else -1)*abs(np.cos(np.radians(az)))*2.6,152.0-inn*.7)]
    zz=[z for z in(z0,148.4,145.6,143.,140.4,137.8,135.2,132.6,130.,127.4,124.8,122.4) if z>zend+2.2]
    for z in zz:
        q=sm((150-z)/14);w_=amp*np.sin(2*np.pi*(150-z)/13.5+ph)*sm((145-z)/9);P.append(S_(g*(az+w_*4.2),z,-inn-.35+.62*np.sin(2*np.pi*(150-z)/13.5+ph+1.2)*sm((145-z)/8)))
    t=turn;P.append(S_(g*(az+t*.2),zend+1.5,-inn-.75));P.append(S_(g*(az+t*.55),zend+.15,-inn+flick*.15));P.append(S_(g*(az+t*1.0),zend+.25,-inn+flick*.75));P.append(S_(g*(az+t*1.45),zend+1.7,-inn+flick*1.0))
    return Mass(P,w,h,**{'n':n,'N0':96,'prof':LONG,'split':.84,'short':(.90,.985),'soft':2.0,'fan':.5,'groove':1.5,'seed':seed,'out':tuple(dr(P[0])+V(g*.2,0,.6)),**k})
for g in(1,-1):
    for i,(az,ze,w,fl,tu) in enumerate(((99,121.4,2.7,3.0,8),(115,119.0,2.9,2.6,-9),(131,119.8,2.9,2.6,9),(147,118.0,3.0,2.2,-9),(165,118.8,3.0,2.2,9))):
        CURT.append(lock(g,az+J(1.5),ze+J(.35)+(.5 if g<0 else 0)*(-1)**i,w,(1.15,1.35,1.1,1.35,1.2)[i],flick=fl,turn=tu*g*(1 if i%2 else 1),ph=-.5*i+J(.3)+(g<0)*.5,seed=100+i+20*(g<0),n=2+i%2))
    for i,(az,ze) in enumerate(((104,122.4),(120,120.6),(134,120.8),(148,119.4),(162,119.6),(176,118.8))):UNDER.append(lock(g,az,ze+J(.4),3.3,1.0,inn=1.15,flick=1.2,turn=4.,ph=-.5*i+.7,amp=.7,seed=200+i+20*(g<0),n=1))
    for i,(az,ze,w,p) in enumerate(((107,123.0,1.7,.9),(138,121.2,1.8,-1.),(157,120.6,1.7,.6))):CURT.append(lock(g,az+(4 if g<0 else 0),ze,w,1.0,inn=-.5,flick=2.6,turn=(12,-12,12)[i],ph=p,amp=.95,seed=150+i+20*(g<0),n=1))      # some lie over the others and swing out of step
    # behind the ear, close to the neck: closes the look from the side and from the front
    for i,(x,y,ze,w) in enumerate(((12.0,2.2,122.6,1.3),(11.2,3.4,121.0,1.5),(13.2,3.4,119.8,1.7),(11.4,4.6,118.4,1.7),(9.2,5.6,117.8,1.6),(7.4,6.8,118.0,1.5))):P=[V(g*x*.92,y+.3,138),V(g*(x+.3),y,134),V(g*(x+.5),y+.1,130),V(g*(x+.2),y,126),V(g*(x-.3),y-.2,122.4),V(g*(x+.1),y-.5,ze+.4),V(g*(x+1.4),y-1.1,ze+.1)];UNDER.append(Mass(P,w*1.25,1.0,n=1,N0=70,prof=([0,.1,.5,.8,.93,1],[.7,1,1.05,1.,.6,0]),soft=1.8,split=.85,short=(.9,.98),fan=.5,out=(g,.2,0),seed=230+i+10*(g<0)))
for g in(1,-1):UNDER.append(Mass([V(g*8.6,3.2,141),V(g*11.2,4.3,137),V(g*12.2,4.9,133.4),V(g*12.0,5.4,129),V(g*10.8,5.9,125),V(g*10.2,6.4,121.6)],2.0,1.1,n=1,N0=60,prof=([0,.15,.5,.8,.93,1],[.7,1,1,.95,.6,0]),soft=2.,out=(g,.35,0),split=.8,fan=.4,seed=260+(g<0)))      # no slit behind the ear
UNDER.append(lock(-1,170,119.2,2.8,1.0,inn=.45,flick=1.2,turn=4,ph=.4,amp=.5,seed=262,n=1))
CURT.append(lock(1,179.5,117.7,2.4,1.0,flick=1.6,turn=4,ph=-2.6,seed=140,n=2))
# ---- fringe: way over the forehead, x and z read from the sheet, depth from the skin
k_=(HV[:,1]<-4)&(HV[:,2]>120)&(np.abs(HV[:,0])<12)&~np.char.startswith(np.array([str(t).split("'")[1] if "'" in str(t) else '' for t in tg]),'ball');fr=HV[k_];FT=cKDTree(fr[:,[0,2]])
def face(x,z,h):d,i=FT.query([x,min(z,141.)],8);w=1/(d+.08)**2;y=(fr[i,1]*w).sum()/w.sum();y=y*(1-sm((z-139)/4))+min(S_(np.degrees(np.arctan2(x,14.)),max(z,140),-.9)[1],y+3)*sm((z-139)/4);return V(x,y-h,z)
def fringe(pts,w,h=.7,hs=None,root=(0.,-6.5,151.6),n=2,seed=0,mid=None,**k):
    hs=hs or list(np.linspace(1.5,.75,len(pts)));A=[V(*root)]
    x,z=pts[0];A.append(V((root[0]+x)*.52,-11.6+.10*abs(x),149.6));A+=[face(a,b,c) for (a,b),c in zip(pts,hs)];return Mass(A,w,h,**{'n':n,'N0':80,'prof':([0,.12,.35,.65,.85,.95,1],[.35,.75,1,1.05,.80,.45,0]),'split':.72,'short':(.86,.97),'soft':2.,'fan':.6,'groove':1.4,'seed':seed,'out':(0,-.5,.9),**k})
FR+=[fringe(((-1.7,146.6),(-3.0,142.6),(-4.4,139.6),(-6.4,136.9)),2.0,.9,root=(-.4,-6.6,151.5),seed=400,n=3),
 fringe(((-3.6,146.2),(-5.4,142.2),(-7.2,139.2),(-9.6,136.0)),2.2,.95,root=(-.5,-5.6,151.7),seed=401,n=3),
 fringe(((1.5,146.4),(2.2,143.0),(1.7,140.0),(-.7,137.4)),1.45,.85,hs=[1.5,1.5,1.35,1.0],root=(.4,-6.8,151.5),seed=402,n=2,fan=1.1),
 fringe(((2.7,145.6),(3.0,142.2),(2.8,140.2),(1.9,138.0)),1.05,.7,hs=[1.6,1.6,1.5,1.1],root=(.5,-6.4,151.6),seed=403,n=1),
 fringe(((3.6,146.4),(4.9,142.4),(6.1,139.6),(8.6,136.4)),2.15,.95,root=(.4,-6.0,151.6),seed=404,n=3),
 fringe(((-5.6,146.0),(-8.0,142.0),(-9.8,138.8),(-11.2,135.4)),1.9,.9,root=(-.6,-4.8,151.9),seed=406,n=2),
 fringe(((5.4,146.0),(7.8,142.0),(9.6,138.8),(11.2,135.6)),1.9,.9,root=(.6,-4.8,151.9),seed=407,n=2),
 fringe(((-.5,147.2),(-1.2,144.2),(-2.6,141.2),(-3.4,139.0)),1.0,.7,hs=[1.6,1.6,1.5,1.1],root=(-.3,-7.0,151.4),seed=405,n=1)]
# from the part over the temple and the top of the ear: they close the side and turn out behind it
for g in(1,-1):
    for i,(pp,w,h) in enumerate((
      (((2.4,-8.6,150.9),(6.4,-10.6,147.2),(9.4,-9.6,142.6),(11.6,-7.4,138.8),(13.9,-4.2,136.9),(15.9,-.6,136.2),(17.6,1.6,137.6)),1.8,.9),
      (((2.0,-6.8,151.8),(6.6,-8.4,148.6),(10.4,-7.6,143.8),(12.9,-4.8,139.9),(14.8,-1.4,137.9),(16.6,1.8,135.),(17.4,3.2,131.6),(17.2,3.0,127.4),(17.0,2.0,124.4),(18.6,.6,122.8),(19.6,-.4,123.8)),2.2,1.0),
      (((1.8,-4.6,152.4),(6.4,-5.4,150.0),(10.6,-4.4,145.8),(13.4,-1.6,141.4),(15.4,1.6,137.2),(17.,3.8,132.4),(17.2,4.4,127.4),(16.2,4.,123.4),(16.4,2.8,120.6),(18.2,1.6,120.3)),2.4,1.0),
      (((1.4,-2.0,152.7),(5.8,-2.2,150.9),(10.2,-1.0,147.0),(13.4,1.6,142.),(15.4,4.6,136.6),(16.6,6.4,131.),(16.,7.,125.),(14.8,6.6,120.8),(15.6,5.6,118.8),(17.1,5.2,119.4)),2.5,1.0))):
        P=[V(g*.3,pp[0][1],151.0)]+[V(g*x,y,z) for x,y,z in pp];FR.append(Mass(P,w,h,n=3 if i else 2,N0=96,prof=([0,.10,.3,.65,.84,.94,1],[.4,.75,1,1.05,.95,.58,0]),soft=2.,split=.84,short=(.90,.985),fan=.5,groove=1.5,out=(g*.2,-.3,.9),seed=430+i+10*(g<0)))
    # the copper strand in front of the ear
    P=[V(g*a,b,c) for a,b,c in((8.6,-10.0,140.),(10.5,-8.2,137.2),(11.2,-7.0,134.2),(11.1,-6.2,130.8),(12.0,-5.4,128.),(13.2,-5.0,125.6),(13.3,-4.8,124.2))];FR.append(Mass(P,.60,.42,n=1,N0=70,prof=([0,.12,.4,.75,.93,1],[.5,.9,1,.8,.35,0]),soft=2.,split=.75,fan=.7,groove=.5,out=(g*.6,-.7,0),seed=470+(g<0)))
# hairline: small flat hairs on the real skin, they grow back and out
EDGE=[]
skin=Skin(HV[(HV[:,2]>122)&(HV[:,2]<147)&~np.char.startswith(tg.astype(str),"('ball")],ax=-1.,ear=(-5.6,2.2,125.,137.))
def lay_(P,w,h=None,**k):
    return skin.lay(P,w,h,**k)
HLN=lambda a:np.interp(a,[3,15,28,40,52,62,72],[143.4,143.0,141.8,140.2,138.4,136.9,136.])
for g in(1,-1):
    for i,a in enumerate(np.arange(3,72,4.6)):
        if a<14 or a>58:continue      # the fringe lies there already, a flat hair would only peek out
        t=HLN(a)+.3+J(.12);l=9.;EDGE.append(lay_([(g*(a-3),t-.3,-.10),(g*(a+l*.35),t+.6,.2),(g*(a+l),t+1.4,.5),(g*(a+l*1.9),t+2.,.7)],.8,.3,root=.08,seed=600+i+40*(g<0)))
    for i,(a,z,t) in enumerate(((118,133.,125.),(132,132.5,122.6),(147,132,121.),(163,132,120.4),(177,132,120.2))):EDGE.append(lay_([(g*(a-3),z+2,.2),(g*a,z-1.5,.9),(g*(a+2),(z+t)/2,.9),(g*(a+3),t,.1)],1.8,.6,seed=700+i+20*(g<0)))
ALL=EDGE+UNDER+CURT+FR
ET=cKDTree(HV[(HV[:,1]>-5.6)&(HV[:,1]<2.4)&(HV[:,2]>125.)&(HV[:,2]<137.)&(abs(HV[:,0])>9.9)])
bk=np.concatenate([Q[k][0] for k in('shirt','sash','strap','collar')]);bk=bk[bk[:,2]>100];BT=cKDTree(bk);fa=HV[k_&(HV[:,2]<142.5)];FT3=cKDTree(fa)
def trim(G):
    """ears, shirt and the skin of the face keep their place"""
    e=np.full(G.shape[:3],-9.,np.float32);b=(abs(G[...,0])>8.5)&(G[...,1]<3.4)&(G[...,1]>-7)&(G[...,2]>123.5)&(G[...,2]<138);e[b]=.40-ET.query(G[b],workers=-1)[0]
    b=G[...,2]<122;e[b]=np.maximum(e[b],.45-BT.query(G[b],workers=-1)[0]);return e
if __name__=='__main__':
    import trimesh
    if len(sys.argv)<2:
        S=Sculpt(s,ALL,trim=trim,step=float(os.environ.get('STEP',.24)),line=line,base=.45);t=S.high();l=reduce(t,int(os.environ.get('TRIS',17000)),s);S.G=None;S.s=None
        for n,x in(('hi',(np.array(t.vertices),np.array(t.faces))),('lo',(np.array(l.vertices),np.array(l.faces))),('S',S)):pickle.dump(x,open(f'{O}_{n}.pkl','wb'))
        from mj import out
        v,f=np.array(l.vertices),np.array(l.faces);VV=[HV];FA=[HF];C=[np.tile([.62,.33,.19],(len(HV),1))];C[0][np.char.startswith(tg.astype(str),"('ball")]=[.9,.9,.9];o=len(HV)
        for k,c in(('shirt',(.88,.8,.68)),('collar',(.25,.03,.09)),('chest',(.62,.33,.19))):x=Q[k];VV.append(x[0]);FA.append(np.where(x[1]>=0,x[1]+o,-1));C.append(np.tile(c,(len(x[0]),1)));o+=len(x[0])
        VV.append(v);FA.append(np.c_[f+o,-np.ones(len(f),int)]);C.append(np.tile([.12,.05,.03],(len(v),1)));out('hair/look.json',np.concatenate(VV),np.concatenate(FA),np.concatenate(C))
