"""paints the clothes sheet of Oriang. Every line of the print is drawn here as a shape. Writes site/wa.png wn.png wr.png"""
import numpy as np
from geo_ import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
W_,R=4096,2048;Z=np.load('ras_wear.npz');B=np.load('wear.npz');nm=[str(x) for x in B['parts']];of=dict(zip(nm,B['of']));I=Z['I'].astype(int);P=Z['part'];V=Z['pos'].astype(float);nr=Z['nr'].astype(float);ao=Z['ao'].astype(float);n=len(P);BV=B['V'];is_=lambda *a:np.isin(P,[nm.index(x) for x in a]);sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
rng=np.random.default_rng(7);noi=lambda s,q:(lambda a:(a-a.mean())/a.std())(sum(np.sin(q@(rng.normal(size=3)/s)+rng.uniform(0,6.3)) for _ in range(9)))
T=Z['T'][Z['t']];w=Z['w'].astype(float);C=np.zeros((n,3));hh=np.zeros(n);RO=np.full(n,.92);N3=lambda *c:np.array(c,float);mix=lambda a,b,k:a+(b-a)*np.asarray(k)[...,None]
def ring(k,nc):
    """place of each dot on a net of rows and columns: column as a share of the way round, row"""
    m=np.where(is_(k))[0];q=T[m]-of[k];a=(q%nc)*2*np.pi/nc;u=np.arctan2((np.sin(a)*w[m]).sum(1),(np.cos(a)*w[m]).sum(1))/2/np.pi%1;return m,u,(q//nc*w[m]).sum(1)
Q=2;D_=26*Q      # dots a cm of the drawing
def cur(L,k=60):L=np.asarray(L,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];return PchipInterpolator(t/t[-1],L)(np.linspace(0,1,k))
class Print:
    """a drawing board that closes round the hem: x along the hem in cm, y height over the hem"""
    def __init__(s,X,Y,g):s.X,s.Y=X,Y;s.im=Image.new('RGB',(int(X*D_),int(Y*D_)),g);s.d=ImageDraw.Draw(s.im)
    def pts(s,L,dx):return [((x+dx)*D_,(s.Y-y)*D_) for x,y in L]
    def poly(s,L,c,line=None,lw=.16):
        for dx in(-s.X,0,s.X):
            q=s.pts(L,dx)
            if max(a for a,_ in q)<-50 or min(a for a,_ in q)>s.X*D_+50:continue
            if line:s.d.line(q+q[:2],fill=line,width=int(lw*2*D_),joint='curve')
            if c:s.d.polygon(q,fill=c)
    def line(s,L,c,lw):
        for dx in(-s.X,0,s.X):
            q=s.pts(L,dx);s.d.line(q,fill=c,width=max(1,int(lw*D_)),joint='curve');r=lw*D_/2
            for x,y in(q[0],q[-1]):s.d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    def vine(s,L,wd,c,line,lw=.13,tip=.12):      # a band that swells and thins
        L=cur(L);t=np.gradient(L,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];k=np.linspace(0,1,len(L));h=(tip+(1-tip)*np.sin(np.pi*np.clip(k*.92+.06,0,1))**.8)*wd/2;m=np.c_[-t[:,1],t[:,0]]*h[:,None];s.poly(np.r_[L+m,(L-m)[::-1]],c,line,lw)
    def leaf(s,x,y,a,l,wd,c,line,bend=0.,vein=None,lw=.12):
        t=np.linspace(0,1,26);h=wd/2*np.sin(np.pi*t**.75)**1.05;a=np.radians(a);mid=np.c_[t*l,bend*np.sin(np.pi*t)];q=np.r_[mid+np.c_[0*t,h],(mid-np.c_[0*t,h])[::-1]];M=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);s.poly(q@M+[x,y],c,line,lw)
        if vein:s.line(mid[3:-6]@M+[x,y],vein,.07)
OR,GR,PU,MG,YL,WH,CU=(184,68,14),(72,88,22),(76,24,98),(150,12,64),(196,146,64),(222,200,210),(138,70,42)
def border(p,band,PER,r):
    """hem: turned copper band, purple with the white zigzag, two thin lines and one plain band over it"""
    X=p.X;ed=lambda a,b,c:p.d.rectangle([0,(p.Y-b)*D_,X*D_,(p.Y-a)*D_],fill=c);ed(0,1.05,CU);ed(1.05,1.20,YL);ed(1.20,4.10,PU);ed(4.10,4.26,YL);ed(4.26,5.05,band);ed(5.05,5.19,YL)
    x=np.linspace(0,PER,60);tri=2/np.pi*np.arcsin(.93*np.sin(2*np.pi*(x/PER)))
    for i in range(round(X/PER)):
        o=i*PER;j=lambda:r.uniform(-.05,.05);p.line(np.c_[x+o,2.65+.78*tri+j()],WH,.17)
        a,b=o+PER*.75,o+PER*.25      # small roofs in every valley, broken as if by hand
        p.line([(a-.66,3.62+j()),(a,2.86+j()),(a+.62,3.60+j())],WH,.12);p.line([(a-.24,3.70),(a+j(),3.40),(a+.26,3.70)],WH,.12)
        p.line([(b-.70,1.62+j()),(b-.22,2.10+j())],WH,.10);p.line([(b+.18,2.14+j()),(b+.66,1.60+j())],WH,.10);p.line([(b-.22,1.52),(b+j(),1.76),(b+.24,1.50)],WH,.10)
def orange(X,Y):
    p=Print(X,Y,OR);r=np.random.default_rng(3);S=X/4
    for g in range(4):
        o=g*S;f=(lambda x,o=o,g=g:o+(x if g%2==0 else S-x));an=(lambda a,g=g:a if g%2==0 else 180-a);b1=1 if g%2==0 else -1;V_=lambda L,*a,**k:p.vine([(f(x),y) for x,y in L],*a,**k);L_=lambda x,y,a,l,wd,c,bend=0,**k:p.leaf(f(x),y,an(a),l,wd,c,YL,bend*b1,**k)
        k=S/33.
        # root with two curls on the border, crowned by a crescent
        V_([(9.0*k,5.1),(9.0*k,6.2),(9.1*k,6.9)],1.1,GR,YL,tip=.6);V_([(9.0*k,6.0),(10.2*k,7.4),(11.6*k,7.2),(11.5*k,6.3),(10.8*k,6.4)],.62,GR,YL);V_([(9.0*k,6.0),(7.9*k,7.3),(6.7*k,7.1),(6.8*k,6.3),(7.4*k,6.4)],.62,GR,YL)
        V_([(6.4*k,5.8),(5.2*k,7.2),(6.0*k,9.0),(7.8*k,9.0)],.85,PU,YL);V_([(6.3*k,9.3),(5.6*k,10.7),(6.4*k,12.2)],.42,CU,YL,lw=.09)
        # the great S of the vine with its purple shadow line
        V_([(10.6*k,11.6),(11.6*k,14.0),(10.0*k,16.0),(8.0*k,17.6),(8.6*k,20.2),(11.2*k,21.2)],1.55,GR,YL);V_([(10.0*k,12.6),(8.6*k,14.8),(6.8*k,16.6),(6.4*k,18.9)],.62,PU,YL,lw=.10)
        # a sprig of bamboo: a bent stem, narrow leaves one after the other, left and right
        V_([(17.6*k,9.6),(18.8*k,11.6),(19.4*k,14.0),(20.6*k,16.6),(22.4*k,19.0)],.5,GR,YL,tip=.5)
        for x,y,a,l,wd,bd in((18.7,11.6,20,4.2,1.15,.3),(19.2,13.4,146,4.4,1.15,-.4),(20.0,15.4,8,4.8,1.2,.4),(20.9,17.2,122,4.0,1.1,-.3),(22.3,18.9,58,3.6,1.1,.2)):L_(x*k,y,a,l,wd,GR,bd,vein=(118,132,44))
        # buds and single leaves
        for x,y,a,l,wd,c in((15.0,13.0,78,4.3,1.65,MG),(17.6,6.6,98,3.9,1.75,MG),(28.6,6.9,75,3.7,1.7,MG),(26.6,15.6,112,3.3,1.4,MG)):L_(x*k,y,a,l,wd,c,.3,vein=(226,96,140))
        for x,y,a,l,wd,bd in((2.4,6.8,62,3.4,1.3,.3),(3.2,12.4,128,4.4,1.2,.5),(13.8,6.6,40,2.8,1.1,-.2),(14.0,18.4,62,3.6,1.4,.3),(22.6,7.0,70,3.6,1.5,-.3),(24.6,9.6,20,2.4,.9,.2),(30.6,11.4,104,3.8,1.3,.4),(25.6,20.0,150,3.6,1.3,.3),(29.4,17.6,54,4.2,1.4,-.4),(1.6,18.0,96,4.0,1.4,.3),(31.4,6.2,120,2.6,1.0,.2)):L_(x*k,y,a,l,wd,GR,bd,vein=(112,126,42))
        V_([(28.2*k,10.4),(27.0*k,12.2),(27.8*k,14.2),(26.6*k,15.8)],.42,GR,YL,lw=.10);V_([(2.6*k,10.2),(3.6*k,11.2),(3.2*k,12.6)],.34,GR,YL,lw=.09)
        for _ in range(16):x,y=r.uniform(0,S),r.uniform(5.8,22);q=r.uniform(0,6.3);p.line([(o+x,y),(o+x+.30*np.cos(q),y+.30*np.sin(q))],YL,.10)
        for _ in range(9):x,y=r.uniform(0,S),r.uniform(6,20);t=np.linspace(0,5.2,20);q=r.uniform(0,6.3);p.line(np.c_[o+x+.10*t*np.cos(t+q),y+.10*t*np.sin(t+q)],(222,140,60),.08)
    border(p,GR,X/round(X/4.6),r);return p
def green(X,Y):
    p=Print(X,Y,(64,78,16));r=np.random.default_rng(5);S=X/4;OG,OD=(196,92,28),(160,70,40)
    for g in range(4):
        o=g*S;f=(lambda x,o=o,g=g:o+(x if g%2==0 else S-x));an=(lambda a,g=g:a if g%2==0 else 180-a);b1=1 if g%2==0 else -1;V_=lambda L,*a,**k:p.vine([(f(x),y) for x,y in L],*a,**k);L_=lambda x,y,a,l,wd,c,bend=0,**k:p.leaf(f(x),y,an(a),l,wd,c,YL,bend*b1,**k);k=S/36.
        V_([(.6*k,6.6),(3.4*k,8.4),(6.2*k,8.9),(8.4*k,7.2),(10.6*k,6.0),(13.0*k,6.6),(15.6*k,8.6),(18.4*k,8.8)],.80,OD,YL,tip=.4)
        L_(18.6*k,9.0,-52,4.6,2.1,OG,.2,vein=(226,160,60));V_([(24.0*k,8.6),(25.4*k,6.4),(27.2*k,6.1),(28.8*k,8.2),(31.4*k,9.6),(33.8*k,8.6)],.75,OG,YL)
        for i in range(6):x=28.6+i*.8;y=8.2+min(i,3)*.42;L_(x*k,y+.3,96-i*4,1.1,.40,OG,lw=.08)
        for x,y,a,l,wd in((5.2,6.0,70,1.9,.9),(7.0,5.6,80,1.8,.85),(9.8,6.6,100,1.6,.8),(11.8,8.0,66,2.0,.9),(2.2,9.6,30,2.2,.95),(16.4,5.8,50,2.2,1.),(15.0,5.7,110,1.9,.85),(17.9,5.6,95,1.7,.8),(23.0,10.0,-20,2.4,1.),(34.6,5.8,60,2.4,1.),(30.6,6.2,20,2.2,.9)):L_(x*k,y,a,l,wd,OG,.15,lw=.10)
        for x,y in((5.6,11.0),(12.4,10.6),(15.2,11.1),(26.6,10.8),(33.4,11.4)):      # round flowers of five leaves
            for a in range(5):L_(x*k,y,a*72+18,1.05,.8,OG,lw=.09)
            q=np.linspace(0,2*np.pi,18);p.poly(np.c_[f(x*k)+.26*np.cos(q),y+.26*np.sin(q)],(226,168,70))
        V_([(20.6*k,12.2),(22.0*k,10.6),(23.8*k,11.4),(23.2*k,12.6)],.5,OD,YL,lw=.1)
        for _ in range(8):x,y=r.uniform(0,S),r.uniform(5.6,14);q=r.uniform(0,6.3);p.line([(o+x,y),(o+x+.26*np.cos(q),y+.26*np.sin(q))],YL,.09)
    border(p,CU,X/round(X/4.6),r);return p
def skirt(k,make,inner):
    m,u,r=ring(k,64);G=BV[of[k]:of[k]+17*64].reshape(17,64,3);st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:17],axis=0),axis=2).mean(1))];Y=st[-1];X=np.linalg.norm(G[16]-np.roll(G[16],1,0),axis=1).sum();sg=1 if G[0,8,0]*1>0 else -1
    # length along the hem, not the number of the column
    s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(G[16],-1,0)-G[16],axis=1))]/X;x=np.interp(u*64,np.arange(65),s);x=x if G[16,0,0]*G[16,8,1]-G[16,0,1]*G[16,8,0]>0 else 1-x
    p=make(X,Y+.5);A=np.asarray(p.im.resize((int(X*26),int((Y+.5)*26)),Image.LANCZOS)).astype(float);v=Y-np.interp(r,np.arange(17),st);c=np.stack([nd.map_coordinates(A[...,i],[(Y+.5-v)*26,x*A.shape[1]],order=1,mode='grid-wrap') for i in range(3)],-1);print(k,'hem',X.round(1),'cloth',Y.round(1))
    lum=c.mean(1);ins=sm((r-16.6)/.5);c=c*(1+.035*noi(2.5,V[m])+.02*noi(.35,V[m]))[:,None];c=mix(c,N3(*inner)*(1+.03*noi(1.5,V[m]))[:,None],ins)      # the back of a printed cloth is paler and plain
    C[m]=c;RO[m]=.86;hh[m]+=(-.05*np.exp(-((v-1.10)/.09)**2)+.05*sm((1.1-v)/.2)*(v>-.5))*(1-ins);st_=np.sin(x*X*2*np.pi/.7);k_=sm((st_-.1)/.4)*np.exp(-((v-.86)/.06)**2)*(1-ins);C[m]=mix(C[m],N3(206,140,96),.5*k_)
    a_=np.unwrap(np.arctan2(G[16,:,0],-G[16,:,1]));rd=np.hypot(G[...,0],G[...,1]);d=rd[:17]-nd.gaussian_filter1d(rd[:17],4,axis=1,mode='wrap');dv=nd.map_coordinates(np.c_[d,d[:,:1]],[np.minimum(r,16),u*64],order=1);C[m]*=(1+.20*np.clip(dv/1.0,-1,.45)*(1-ins))[:,None]*np.where((dv<0)[:,None],np.array([.98,1.,1.02]),1)      # folds: dark in the valley, a little light on the ridge
    return m
skirt('skirt2',orange,(176,92,48));skirt('skirt',green,(104,98,46))
# ---- folds of soft cloth
def fold(p,a,b,wd,amp,bow=0.):
    a,b=np.array(a,float),np.array(b,float);q=p-a;d=b-a;L=np.linalg.norm(d);d/=L;t=q@d/L;s=q@np.array([-d[1],d[0]])-bow*4*t*(1-t);k=np.exp(-(s/wd)**2)-.55*np.exp(-((s-1.55*wd)/(.8*wd))**2)-.25*np.exp(-((s+1.6*wd)/(.9*wd))**2);return amp*k*sm(t/.22)*sm((1-t)/.45)
def tone(m,f,dark,light):      # paint goes with the fold: cool dark in the valley, warm light on the ridge
    C[m]=mix(C[m],dark,np.clip(-f/.30,0,1)*.42);C[m]=mix(C[m],light,np.clip(f/.45,0,1)*.30);hh[m]+=f
def edge(k,z0,z1):      # open edges of a part between two heights
    import collections
    F=B['F'][B['FP']==nm.index(k)];E=collections.Counter(tuple(sorted((a,b))) for f in F for a,b in zip([x for x in f if x>=0],np.roll([x for x in f if x>=0],-1)));e=[a for a,c in E.items() if c==1];S=np.concatenate([BV[a]+(BV[b]-BV[a])*np.linspace(0,1,14)[:,None] for a,b in e]);return S[(S[:,2]>=z0)&(S[:,2]<=z1)]
# shirt
m=np.where(is_('shirt'))[0];v=V[m];X,Y_,z=v.T;C[m]=N3(176,157,131)*(1+.018*noi(6,v)+.010*noi(.5,v))[:,None];f=np.zeros(len(m));ft,bk=nr[m,1]<.05,nr[m,1]>-.05;p=np.c_[X,z];r=np.random.default_rng(11)
def F_(sel,*a,**k):
    global f;f+=fold(p,*a,**k)*sel
sf,sb=sm((-nr[m,1]+.15)/.3),sm((nr[m,1]+.15)/.3)
for s_,L in((sf,[((-11.5,98),(-4,88),1.0,.26,-.8),((-12,94),(-2,82.6),1.1,.24,.7),((-9,78),(2,74.6),.7,.30,-.6),((-11,75.6),(1,72.8),.6,.26,-.4),((1,78.6),(10,74.4),.8,.22,.5),((12.5,101),(8.5,92),.9,.24,.5),((-13,102.5),(-9.5,94),.9,.26,-.5),((-5,111),(5,110.4),.8,.14,1.),((-14,87),(-7,80),.8,.22,.4),((7,108),(12,102),.8,.16,.5)]),(sb,[((-11,97),(-2,86),1.1,.24,-.7),((11,100),(2,88),1.1,.22,.7),((-9,77.6),(3,74.6),.7,.30,-.6),((-3,80.),(9,75.4),.8,.24,.6),((12.6,102),(9,93),.9,.24,.5),((-12.6,102),(-9,93),.9,.24,-.5),((-6,111.6),(6,111.),.9,.12,-1.)])):
    for a in L:F_(s_,*a)
for i in range(11):      # the rope gathers the cloth
    a=-12+i*2.4+r.uniform(-.6,.6)
    for s_ in(sf,sb):l=r.uniform(3,6.5);F_(s_,(a,82.8),(a+r.uniform(-1,1),82.8+l),.42,r.uniform(.12,.22),.2);F_(s_,(a+.4,80.6),(a+r.uniform(-1.2,1.2),80.6-l*.8),.48,r.uniform(.14,.24),-.3)
tone(m,f,N3(138,116,108),N3(222,204,180))
def hem(m,S,wd,g=.05,c2=.86):
    d=cKDTree(S).query(V[m])[0];k=np.exp(-((d-wd)/.09)**2);C[m]*=(1-(1-c2)*k)[:,None];hh[m]+=-g*k+.04*sm((wd-d)/.25);k2=np.exp(-((d-wd+.22)/.05)**2)*.5;C[m]*=(1-.10*k2)[:,None];return d
Sh=edge('shirt',0,200);slv=np.abs(Sh[:,0])>17;hem(m,Sh[Sh[:,2]>108],1.05);hem(m,Sh[slv],1.35);hem(m,Sh[(~slv)&(Sh[:,2]<100)],1.35)
# the seam where the sleeve joins
for s_ in(1,-1):d=np.abs((X*s_-14.6)-(z-100)*-.05);k=np.exp(-(d/.08)**2)*(z>93);C[m]*=(1-.13*k)[:,None];hh[m]-=.05*k
# what lies on the shirt presses it: a soft shade beside the sash and the strap
for q_,wd,am in(('sash',.8,.30),('strap',.42,.30)):S=BV[of[q_]:of[q_]+(37*66 if q_=='sash' else 1600)];d=cKDTree(S).query(v)[0];k=np.exp(-(np.maximum(d-.35,0)/wd)**2);C[m]=mix(C[m],N3(126,104,98),am*k);hh[m]-=.05*k
# plum shirt
for k in('sleeve_l','sleeve_r','collar'):
    m=np.where(is_(k))[0];v=V[m];C[m]=N3(70,21,42)*(1+.03*noi(3,v)+.03*noi(.4,v))[:,None];cv=np.clip((np.clip(ao[m],0,1)-.45)/.4,0,1);C[m]=mix(N3(48,14,38),C[m],.35+.65*cv)
    if k=='collar':hem(m,edge('collar',0,200),.55)
    else:
        mm,u,r_=ring(k,32);G=BV[of[k]:of[k]+2176].reshape(-1,32,3);rr=np.linalg.norm(G-G.mean(1)[:,None],axis=2);d=rr-nd.gaussian_filter1d(rr,3,axis=0);dv=nd.map_coordinates(np.c_[d,d[:,:1]],[r_,u*32],order=1);C[mm]*=(1+.45*np.clip(dv/.45,-1,.6))[:,None]
# pants: dark red cotton, one seam outside and inside of each leg, a rolled cuff
m=np.where(is_('pants'))[0];v=V[m];X,Y_,z=v.T;s_=np.sign(X);C[m]=N3(86,26,24)*(1+.03*noi(5,v)+.02*noi(.4,v))[:,None];PV=BV[of['pants']:of['skirt2']];zc=np.interp(z,np.arange(15,60,2.),[np.abs(PV[(np.abs(PV[:,2]-q)<1.6),0]).mean() for q in np.arange(15,60,2.)]);yc=np.interp(z,np.arange(15,60,2.),[PV[(np.abs(PV[:,2]-q)<1.6),1].mean() for q in np.arange(15,60,2.)]);al=np.arctan2((np.abs(X)-zc),-(Y_-yc));cu=sm((24.6-z)/.5);p=np.c_[al*8.5,z];f=np.zeros(len(m));r=np.random.default_rng(4)
for i in range(7):
    for sg in(1,-1):
        c=-24+i*7.6+r.uniform(-2,2);z0=r.uniform(28,40);l=r.uniform(4,8);f+=fold(p,(c-l*.7,z0+l*.5),(c+l*.7,z0-l*.45),r.uniform(.7,1.1),r.uniform(.2,.34),r.uniform(-.8,.8))*(s_==sg);c+=3;f+=fold(p,(c-3.4,26.6+r.uniform(-.6,1)),(c+3.4,26.8+r.uniform(-.6,1)),.5,.26,-.5)*(s_==sg)
f*=1-cu;tone(m,f,N3(52,12,22),N3(134,54,42));C[m]=mix(C[m],C[m]*N3(1.24,1.16,1.12),cu*.8);C[m]*=(1-.34*np.exp(-np.maximum(z-24.8,0)/1.0)*(z>24.4))[:,None]
sd=np.abs(np.abs(al)-np.pi/2)*8.5;k=np.exp(-(sd/.10)**2);C[m]*=(1-.24*k)[:,None];hh[m]-=.06*k;k=np.exp(-((sd-.36)/.05)**2)*sm((np.sin(z*2*np.pi/.6)+.3)/.4)*(1-cu);C[m]=mix(C[m],N3(142,64,52),.45*k)
EZ=PV[PV[:,2]<27];k=np.exp(-((z-22.6-.25*np.sin(al*2))/.10)**2);C[m]*=(1-.22*k)[:,None];hh[m]-=.05*k;k=np.exp(-((z-17.4)/.09)**2);C[m]*=(1-.16*k)[:,None];hh[m]-=.04*k
# checked sash: gray cloth, soft green stripes along and across, dark in the deep folds
m,u,r_=ring('sash',37);G=BV[of['sash']:of['sash']+37*66].reshape(66,37,3);mid=G.mean(1);st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))];st=np.r_[st,st[-1]+np.linalg.norm(mid[0]-mid[-1])];q=T[m]-of['sash'];q=np.where(q<37*66,q,0);a=(q//37)*2*np.pi/66;r_=np.arctan2((np.sin(a)*w[m]).sum(1),(np.cos(a)*w[m]).sum(1))/2/np.pi%1*66;s=np.interp(r_,np.arange(67),st);TL=st[-1];v=V[m]
c=N3(94,86,85)*(1+.03*noi(3,v)+.03*noi(.3,v))[:,None];wob=.25*np.sin(s*.31+u*6)
def stripe(x,per,wd):d=np.abs((x/per+.5)%1-.5)*per;return sm((wd/2-d)/.28+.5)
per=TL/round(TL/9.4);ug=u*24;l1=stripe(ug+wob,12.,1.5);l2=stripe(ug+wob+3,12.,.5);a1=stripe(s+wob*1.6+u*2.*np.pi*0,per,1.9);a2=stripe(s+wob*1.6+per*.30,per,.55);GRN=N3(38,70,48)
c=mix(c,GRN,.62*l1);c=mix(c,GRN,.62*a1*(1+.35*l1).clip(0,1.4));c=mix(c,N3(116,106,108),.40*np.maximum(l2,a2));rr=np.linalg.norm(G-mid[:,None],axis=2);nrm=nz(G-mid[:,None]);gs=nd.gaussian_filter1d(G,2.2,axis=1,mode='wrap');d=((G-gs)*nrm).sum(2);dv=nd.map_coordinates(np.r_[np.c_[d,d[:,:1]],[np.r_[d[0],d[0,0]]]],[r_,u*37],order=1);c*=(1+.75*np.clip(dv/.45,-1,.35))[:,None];c=mix(c,N3(74,64,72),.5*np.clip(-dv/.40,0,1));C[m]=c;RO[m]=.93
# strap of the bag: dark leather web, stitched along both edges
m,u,r_=ring('strap',10);G=BV[of['strap']:of['strap']+(len(BV)-of['strap'])//10*10].reshape(-1,10,3);cn=G.mean(1);v=V[m];w2=np.linalg.norm(G-cn[:,None],axis=2).max(1);dd=np.abs(np.abs(((u*10+.0)%5)/5-.5)*2);C[m]=N3(46,50,56)*(1+.03*noi(1.5,v)+.05*noi(.25,v))[:,None];hw=np.linalg.norm(v-cn[np.clip(np.round(r_).astype(int),0,len(cn)-1)],axis=1);e=np.interp(r_,np.arange(len(w2)),w2)-hw;stc=sm((np.sin(np.interp(r_,np.arange(len(cn)),np.r_[0,np.cumsum(np.linalg.norm(np.diff(cn,axis=0),axis=1))])*2*np.pi/.42)+.2)/.4);k=np.exp(-((e-.20)/.05)**2);C[m]=mix(C[m],N3(86,90,96),.55*k*stc);hh[m]-=.02*k;C[m]=mix(C[m],N3(82,84,88),.30*sm((.10-e)/.08));RO[m]=.62
# ---- to the sheet
k=np.zeros((R,W_),bool);k[I[:,0],I[:,1]]=1;dt,(IY,IX)=nd.distance_transform_edt(~k,return_indices=True);MK=dt<9
def put(v,fill):v=v.reshape(n,-1);o=np.zeros((R,W_,v.shape[1]),np.float32);o[I[:,0],I[:,1]]=v;return np.where(MK[...,None],o[IY,IX],np.array(fill,np.float32))
A=np.clip(ao/.92,0,1);sk=is_('skirt');A=np.where(sk,np.maximum(A,.70),A);A=np.where(is_('sash','strap'),.35+.65*A,A);C*=(.58+.42*A)[:,None]*(np.array([1,1,1.])+(1-A)[:,None]*np.array([.05,-.02,.05]))
Image.fromarray(put(C,(110,80,70)).clip(0,255).astype(np.uint8)).save('site/wa.png')
hb=nd.gaussian_filter(put(hh,0.)[...,0],.7);cl=put(is_('shirt','pants','sash','skirt','skirt2','sleeve_l','sleeve_r')*1.,0.)[...,0];yy,xx=np.mgrid[0:R,0:W_];hb+=cl*.004*np.sin(xx*np.pi/1.5)*np.sin(yy*np.pi/1.5);gy,gx=np.gradient(hb);gy=-gy
TU=Z['TU'];Tt=Z['T'];e1,e2=BV[Tt[:,1]]-BV[Tt[:,0]],BV[Tt[:,2]]-BV[Tt[:,0]];a,b=TU[:,1]-TU[:,0],TU[:,2]-TU[:,0];Dt=a[:,0]*b[:,1]-a[:,1]*b[:,0];Dt=np.where(np.abs(Dt)<1e-14,1e-14,Dt)[:,None];cu=np.linalg.norm((e1*b[:,1:2]-e2*a[:,1:2])/Dt,axis=1)/W_;cv=np.linalg.norm((e2*a[:,:1]-e1*b[:,:1])/Dt,axis=1)/R;sc=put(np.c_[np.clip(cu[Z['t']],.02,1),np.clip(cv[Z['t']],.02,1)],(.08,.08))
nx,ny=np.clip(-gx/sc[...,0],-1.6,1.6),np.clip(-gy/sc[...,1],-1.6,1.6);N=np.stack([nx,ny,np.ones_like(nx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);Image.fromarray(((N+1)*127.5).round().astype(np.uint8)).save('site/wn.png');Image.fromarray((put(RO,.9)[...,0].clip(0,1)*255).astype(np.uint8)).resize((2048,1024),Image.BOX).save('site/wr.png');print('painted')
