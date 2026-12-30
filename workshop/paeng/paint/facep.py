"""paint of Paeng's head, all of it drawn here: brows, lashes, lids, lips, eyes, freckles, rosy cheeks and the stubble. Lines are read off his sheet, x and z in cm seen from the front"""
import numpy as np
from geo_ import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as PC
K,MX,CZ,CY=18.15,543.,130.9,871.
px=lambda P:np.array([[(x-MX)/K,CZ+(CY-y)/K] for x,y in P],float)
SKIN=np.array([168,120,77.]);HAIR=np.array([44,37,33.])
Q=64;X0,X1,Z0,Z1=-15.,15.,138.,164.;W_,H_=int((X1-X0)*Q),int((Z1-Z0)*Q)
def strokes():
    """brows and lashes as single hairs, drawn four times finer than the paint"""
    im=Image.new('L',(W_,H_),0);d=ImageDraw.Draw(im);rg=np.random.default_rng(4);g=lambda p:((p[0]-X0)*Q,(Z1-p[1])*Q)
    def hair(a,b,bend,w,al):
        a,b=np.array(a),np.array(b);n=np.array([-(b-a)[1],(b-a)[0]]);t=np.linspace(0,1,9);P=a+(b-a)*t[:,None]+n*(bend*4*t*(1-t))[:,None]
        for i in range(8):d.line([g(P[i]),g(P[i+1])],fill=int(al*255),width=max(1,int(round(w*Q*(1-t[i]*.75)))))
    for C,T,s in((px([(591,470),(612,461),(640,451),(668,445),(696,449),(724,466),(753,493)]),np.array([12.5,13,11.5,10,8.5,5.5,1.2])/K,1),(px([(494,474),(470,466),(444,463),(416,466),(390,474),(365,489),(342,508)]),np.array([11,11.5,10.5,9.5,7.5,4.8,1.2])/K,-1)):
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];f=PC(l/l[-1],C);th=PC(l/l[-1],T)
        for k in range(620):
            t=rg.uniform(0,1)**1.05;v=rg.uniform(-1,1);c=f(t);tg=nz(f(min(t+.02,1))-f(max(t-.02,0)));up=np.array([-tg[1],tg[0]])*s;a=c+up*v*th(t)*(.95-.12*(t<.12));fan=np.interp(t,[0,.12,.35,1],[1.15,.75,.32,.05])-.50*max(v,0)*np.interp(t,[0,.3,1],[0,.6,.9]);L=np.interp(t,[0,.3,.8,1],[.62,.85,.8,.5])*rg.uniform(.8,1.15)*(1 if t>.08 else .8);dv=nz(tg+up*(fan+rg.normal(0,.10)));hair(a-dv*L*.35,a+dv*L*.65,-.06*s,rg.uniform(.05,.085),rg.uniform(.65,.95))
    A=np.asarray(im)/255.;br=nd.gaussian_filter(A,1.1);soft=nd.gaussian_filter(A,Q*.13);im2=Image.new('L',(W_,H_),0);d=ImageDraw.Draw(im2)
    U=px([(602,569.5),(609,558),(619,548),(632,537),(646,530),(661,527.5),(676,529),(688,535),(697,542.5),(704,551),(708.5,556.5)])
    for s in(1,-1):
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(U,axis=0),axis=1))];f=PC(l/l[-1],U*[s,1])
        for t in np.linspace(.14,1.,30):
            c=f(t);L=np.interp(t,[.14,.45,.85,1],[.22,.42,.66,.62])*rg.uniform(.85,1.1);a=np.interp(t,[0,.35,.7,1],[100,84,52,22])+rg.normal(0,4);dv=np.array([np.cos(np.radians(a))*s,np.sin(np.radians(a))]);hair(c+[0,-.02],c+dv*L,-.16*s,.085,.95)
    la=nd.gaussian_filter(np.asarray(im2)/255.,1.);return np.maximum(br,.0),soft,la
BR,BS,LA=strokes()
def smp(A,x,z):return nd.map_coordinates(A,[(Z1-z)*Q-.5,(x-X0)*Q-.5],order=1,mode='constant')
def lash():
    U=px([(602,569.5),(609,558),(619,548),(632,537),(646,530),(661,527.5),(676,529),(688,535),(697,542.5),(704,551),(708.5,556.5),(715,558.5)]);D=px([(602,569.5),(615,568),(630,568),(646,568.2),(661,568),(676,566.8),(690,564),(701,560),(708.5,556.5)]);o=[]
    for P in(U,D):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];o.append(PC(s/s[-1],P)(np.linspace(0,1,240)))
    return o
LU,LD=lash();TU,TD=cKDTree(LU),cKDTree(LD)
def line_hair():
    """where the stubble begins: angle round the head and height"""
    return np.array([(0,162.6),(12,162.6),(26,162.2),(38,161.6),(47,160.2),(53,157.6),(56.5,154.8),(62,152.0),(68,149.6),(73,147.8),(78,146.9),(84,147.2),(90,149.4),(96,150.6),(102,150.4),(108,148.4),(116,145.6),(126,142.8),(138,140.6),(150,139.0),(165,138.3),(180,138.0)],float)
HLN=line_hair()
def stubble(P,ear):
    a=np.degrees(np.arctan2(np.abs(P[:,0]),-(P[:,1]-1.0)));r=np.hypot(P[:,0],P[:,1]-1.);k=.225;g=np.linspace(0,180,721);L=np.c_[g*k,PC(HLN[:,0],HLN[:,1])(g)];d,i=cKDTree(L).query(np.c_[a*k,P[:,2]]);d*=np.sign(P[:,2]-L[i,1]);wd=np.interp(a,[0,45,60,72,84,98,110,128,180],[6.2,5.2,4.2,4.4,3.6,3.2,5.4,10.,14.]);t=np.clip(d/wd,0,1);return np.where(d>0,1-(1-t)**1.8,0)*sm((d+.02)/.5)*(1-ear),d
def freckles(P,N,D,rg,n,rad,lo=.35,hi=.8,seedpick=None):
    """soft round dots on the surface itself. D: how likely a place is. returns how strong the dot is at every point"""
    p=D/D.sum();i=rg.choice(len(P),n,replace=False,p=p);c=P[i];r=rad[0]*(rad[1]/rad[0])**(rg.uniform(0,1,n)**1.8);s=rg.uniform(lo,hi,n);o=np.zeros(len(P));t=cKDTree(P)
    for a,b,e in zip(c,r,s):j=np.array(t.query_ball_point(a,b*1.6));q=np.linalg.norm(P[j]-a,axis=1)/b;o[j]=np.maximum(o[j],e*sm((1.35-q)/.75))
    return o
IR=1.60
def eye(P,C,RJ,s,IXX=6.42):
    g=np.array([(IXX-C[0]*s)*s,0,0]);g[1]=-np.sqrt(RJ**2-g[0]**2);g=nz(g);a=nz(np.cross([0,0,1.],g));b=np.cross(g,a);d=nz(P-C);u=d@a*RJ;v=d@b*RJ;f=d@g
    if (a[0]<0):u=-u
    if (b[2]<0):v=-v
    r=np.where(f<0,9,np.hypot(u,v));aa=lambda e,w=.05:sm((e-r)/w+.5)[:,None];c=np.ones((len(P),3))*np.array([214,199,188.]);c*=(1-.13*sm((r-1.9)/1.6))[:,None]*np.array([1,1,1.]);c*=(1-.36*sm((v-.15)/1.3))[:,None]
    t=np.clip(r/IR,0,1);th=np.arctan2(v,u);k=sm((-v+.45)/1.7);iris=np.array([44,28,17.])+(np.array([112,72,38.])-np.array([44,28,17.]))*k[:,None]*sm((1.03-t)/.32)[:,None];iris=iris*(1+.09*np.sin(th*19+3*np.sin(th*5))*sm((t-.45)/.2)*sm((1-t)/.2))[:,None];iris=iris*(1-.50*sm((t-.84)/.14))[:,None]
    m=aa(IR,.09);c=c*(1-m)+iris*m;m=aa(.76,.10);c=c*(1-m)+np.array([20,13,10.])*m
    h=np.hypot(u+.52,v-.50);m=sm((.27-h)/.06+.5)[:,None];c=c*(1-m)+252*m;h=np.hypot(u-.62,v+.72);m=.30*sm((.34-h)/.3)[:,None];return c*(1-m)+np.array([205,160,110.])*m
def face(P,N,lb,skin,FRK,CHK):
    """P: point on the head at rest. lb: share of each label"""
    x,y,z=P.T;fr=(y<-4)*sm((-N[:,1]-.05)/.3);c=skin.copy();ax=np.abs(x)
    c=c*(1-CHK[:,None])+np.array([196,96,76.])*CHK[:,None]
    nos=np.exp(-((x/1.5)**2+((z-144.6)/1.6)**2))*fr;c*=1+nos[:,None]*np.array([.05,-.05,-.07])
    # lid: a little warmer and darker, one soft fold over it, a soft shade under the eye
    p=np.c_[ax,z];du,iu=TU.query(p);dd,_=TD.query(p);ab=(z-np.interp(ax,LU[:,0],LU[:,1]));bl=(np.interp(ax,LD[:,0],LD[:,1])-z);ix=sm((ax-3.0)/.6)*sm((9.8-ax)/.8)
    k=ix*sm((ab+.05)/.15)*sm((1.15-ab)/.6)*fr;c*=1-k[:,None]*np.array([.07,.13,.15])
    fz=PC([3.0,3.4,4.5,6.4,8.2,9.6,10.5],[148.1,148.7,149.95,150.75,150.35,149.05,148.0])(np.clip(ax,3,10.5));k=np.exp(-((z-fz)/.12)**2)*ix*fr;c*=1-k[:,None]*np.array([.17,.24,.26])
    k=np.exp(-((bl-.55)/.45)**2)*ix*fr;c*=1-k[:,None]*np.array([.05,.09,.09])
    c=c*(1-FRK[:,None])+c*np.array([.68,.52,.40])*FRK[:,None];k=np.exp(-(((ax-1.45)/.62)**2+((z-142.55-.18*(ax-1.45))/.30)**2)**1.3)*(y<-9)*.60;c=c*(1-k[:,None])+np.array([84,38,24.])*k[:,None]
    # brows and lashes
    g=smp(BS,x,z)*fr*.42;c=c*(1-g[:,None])+np.array([74,48,34.])*g[:,None];g=smp(BR,x,z)*fr*.90;c=c*(1-g[:,None])+np.array([46,31,24.])*g[:,None]
    g=smp(LA,x,z)*fr*.92*(1-lb['eyein']);c=c*(1-g[:,None])+np.array([30,19,15.])*g[:,None]
    q=np.linspace(0,1,240)[iu];w=np.interp(q,[0,.12,.4,.8,.95,1],[.02,.07,.12,.155,.10,.02]);k=sm((w-du)/.08+.5)*(y<-6);k=np.maximum(k,lb['rimu'])*.95;c=c*(1-k[:,None])+np.array([32,20,16.])*k[:,None]
    k=np.exp(-(dd/.10)**2)*(y<-6)*.42*sm((ax-4.0)/2.)*(1-lb['rimu']);c=c*(1-k[:,None])+np.array([84,48,38.])*k[:,None]
    k=lb['riml']*.75;c=c*(1-k[:,None])+np.array([186,122,100.])*k[:,None]
    k=np.exp(-(((ax-3.45)/.34)**2+((z-147.72)/.22)**2))*(y<-6)*.7;c=c*(1-k[:,None])+np.array([184,108,92.])*k[:,None]
    # lips: natural brown rose, the upper one darker, a soft light on the lower one. The edge is soft, the corners fade
    l=np.clip(lb['lip'],0,1)*sm((6.75-ax)/.9);up=sm((z-np.interp(ax,[0,3,5,6.5],[138.2,138.6,139.3,139.7]))/.5);lc=np.array([168,100,84.])*(1-up[:,None])+np.array([134,80,64.])*up[:,None];lc=lc*(1+.10*np.exp(-((x/2.6)**2+((z-136.15)/.35)**2)))[:,None];lc=lc*(1+.012*np.sin(x*9+1.2*np.sin(x*3.1)))[:,None];l=sm((l-.12)/.62)*.92;c=c*(1-l[:,None])+lc*l[:,None]
    for n_,co in(('cave',(66,22,20)),('gum',(166,82,76)),('tongue',(172,82,76)),('lipin',(120,52,46))):k=np.clip(lb[n_],0,1)[:,None];c=c*(1-k)+np.array(co,float)*k
    k=lb['tooth'][:,None];c=c*(1-k)+np.array([226,215,194.])*k;return c
