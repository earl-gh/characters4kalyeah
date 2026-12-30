"""paint of Paeng's head, all of it drawn here: brows, lashes, lids, lips, eyes, freckles, rosy cheeks and the stubble. Lines are read off his sheet, x and z in cm seen from the front"""
import numpy as np
from geo_ import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as PC
K,MX,CZ,CY=18.15,543.,130.9,871.
px=lambda P:np.array([[(x-MX)/K,CZ+(CY-y)/K] for x,y in P],float)
import trace_f as TR
SKIN=np.array([168,120,77.]);HAIR=np.array([36,31,29.])
Q=64;X0,X1,Z0,Z1=-15.,15.,138.,164.;W_,H_=int((X1-X0)*Q),int((Z1-Z0)*Q)
def strokes():
    """brows and lashes as single hairs, drawn four times finer than the paint"""
    im=Image.new('L',(W_,H_),0);d=ImageDraw.Draw(im);rg=np.random.default_rng(4);g=lambda p:((p[0]-X0)*Q,(Z1-p[1])*Q)
    def hair(a,b,bend,w,al):
        a,b=np.array(a),np.array(b);n=np.array([-(b-a)[1],(b-a)[0]]);t=np.linspace(0,1,9);P=a+(b-a)*t[:,None]+n*(bend*4*t*(1-t))[:,None]
        for i in range(8):d.line([g(P[i]),g(P[i+1])],fill=int(al*255),width=max(1,int(round(w*Q*(1-t[i]*.75)))))
    # the brows: hairs rooted all over the traced shape of the sheet, steep at the inner end, flat outside
    M_={}
    for P_,s in((TR.BROW_L,1),(TR.BROW_R,-1)):
        S_=TR.smooth(P_,10);xs=np.linspace(S_[:,0].min()+.04,S_[:,0].max()-.04,90);ed=[]
        for x_ in xs:
            q=S_;c=np.where((q[:,0]-x_)*(np.roll(q[:,0],-1)-x_)<=0)[0];z_=q[c,1];ed.append((z_.min(),z_.max()))
        ed=np.array(ed);u=(xs-xs[0])/(xs[-1]-xs[0]);u=u if s==1 else 1-u;mid=ed.mean(1);sl=np.gradient(mid,xs)
        for k in range(1200):
            i=rg.integers(len(xs));t=u[i];v=rg.uniform(0,1);z_=ed[i,0]+(ed[i,1]-ed[i,0])*v;tg=nz(np.array([s,sl[i]*s]));up=np.array([0,1.]);fan=np.interp(t,[0,.12,.3,1],[2.2,1.3,.5,.08])*(1-.35*v);dv=nz(tg+up*fan);L=np.interp(t,[0,.3,.8,1],[.55,.8,.75,.45])*rg.uniform(.8,1.15);hair(np.array([xs[i],z_])-dv*L*.4,np.array([xs[i],z_])+dv*L*.6,-.06*s,rg.uniform(.05,.085),rg.uniform(.6,.92)*np.interp(t,[0,.08,.2],[.50,.72,1]))
    KE=TR.mask([TR.BROW_L,TR.BROW_R],X0,X1,Z0,Z1,Q,blur=.09);A=np.asarray(im)/255.*np.clip(KE*1.35-.12,0,1);br=nd.gaussian_filter(A,1.1);soft=nd.gaussian_filter(A,Q*.13);im2=Image.new('L',(W_,H_),0);d=ImageDraw.Draw(im2)
    U=TR.UPR
    for s in(1,-1):
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(U,axis=0),axis=1))];f=PC(l/l[-1],U*[s,1])
        for t in np.linspace(.14,1.,30):
            c=f(t);c=np.array([c[0],np.interp(c[0],*(TR.LASH_L[::-1] if s==1 else TR.LASH_R).T)-.06]);L=np.interp(t,[.14,.45,.85,1],[.12,.24,.40,.36])*rg.uniform(.85,1.1);a=np.interp(t,[0,.35,.7,1],[100,84,52,22])+rg.normal(0,4);dv=np.array([np.cos(np.radians(a))*s,np.sin(np.radians(a))]);hair(c+[0,-.02],c+dv*L,-.16*s,.085,.95)
    for L_,q in((TR.LASH_L,1),(TR.LASH_R,-1)):d.polygon([g(p) for p in np.r_[TR.smooth(L_,6,False),(TR.UPR*[q,1])]],fill=245)      # the dark band of the lashes with its corner
    la=nd.gaussian_filter(np.asarray(im2)/255.,1.);ax_=np.abs(np.linspace(X0,X1,W_));la=la*np.interp(ax_,[9.0,9.6,10.3],[1,.75,.30])[None];return np.maximum(br,.0),soft,la
BR,BS,LA=strokes()
CRS=np.maximum(TR.mask([TR.CREASE_L],X0,X1,Z0,Z1,Q,False,.15,.04),TR.mask([TR.CREASE_R],X0,X1,Z0,Z1,Q,False,.15,.04));NOS=TR.mask(TR.NOSTRIL,X0,X1,Z0,Z1,Q,blur=.05)
def smp(A,x,z):return nd.map_coordinates(A,[(Z1-z)*Q-.5,(x-X0)*Q-.5],order=1,mode='constant')
def lash():
    U=TR.UPR;D=TR.LWR;o=[]
    for P in(U,D):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];o.append(PC(s/s[-1],P)(np.linspace(0,1,240)))
    return o
def lidlow(ax):return .0*np.clip(1-((ax-6.35)/2.95)**2,0,1)**.9      # the lower lid hangs a little lower in the middle, as on the sheet
LU,LD=lash();LD=LD-np.c_[0*LD[:,0],lidlow(LD[:,0])];TU,TD=cKDTree(LU),cKDTree(LD)
def line_hair():
    """where the stubble begins, his left and his right side: angle round the head and height. In front the traced line of the sheet, laid on the head"""
    H=np.load('h2.npz',allow_pickle=True);V,F,L=H['V'],H['F'],H['lab'];T=tri(F);T=T[(V[T][:,:,2].min(1)>146)&(V[T][:,:,1].min(1)<2)&np.char.startswith(L[T].astype(str),'skin').all(1)];out=[]
    import sys;sys.path.insert(0,'../n43');from geo import ray
    for S_,s in((TR.HAIR_L,1),(TR.HAIR_R,-1)):
        P=TR.smooth(S_,5,False);y=-60+ray(V,T,np.c_[P[:,0],np.full(len(P),-60.),P[:,1]],np.tile([0,1.,0],(len(P),1)),'near');k=np.isfinite(y);a=np.degrees(np.arctan2(np.abs(P[k,0]),-(y[k]-1.)));out.append(np.r_[np.c_[a,P[k,1]],[(max(a.max()+4,76),147.6),(84,147.2),(90,149.4),(96,150.6),(102,150.4),(108,148.4),(116,145.6),(126,142.8),(138,140.6),(150,139.),(165,138.3),(180,138.)]])
    return out
HLN=line_hair()
def stubble(P,ear):
    a=np.degrees(np.arctan2(np.abs(P[:,0]),-(P[:,1]-1.0)));k=.225;d=np.zeros(len(P))
    for s,Hn in((1,HLN[0]),(-1,HLN[1])):
        m=P[:,0]*s>=0
        if not m.any():continue
        l=Hn*[k,1];t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];g=np.linspace(0,t[-1],1500);L=np.c_[np.interp(g,t,l[:,0]),np.interp(g,t,l[:,1])];q=np.c_[a[m]*k,P[m,2]];e,i=cKDTree(L).query(q);tg=np.gradient(L,axis=0);side=tg[i,0]*(q[:,1]-L[i,1])-tg[i,1]*(q[:,0]-L[i,0]);d[m]=e*np.sign(side)
    wd=np.interp(a,[0,45,60,72,84,98,110,128,180],[6.2,5.2,4.2,4.4,3.6,3.2,5.4,10.,14.]);t=np.clip(d/wd,0,1);return np.where(d>0,1-(1-t)**1.8,0)*sm((d+.22)/.5)*(1-ear),d
def freckles(P,N,D,rg,n,rad,lo=.35,hi=.8,seedpick=None):
    """soft round dots on the surface itself. D: how likely a place is. returns how strong the dot is at every point"""
    p=D/D.sum();i=rg.choice(len(P),n,replace=False,p=p);c=P[i];r=rad[0]*(rad[1]/rad[0])**(rg.uniform(0,1,n)**1.8);s=rg.uniform(lo,hi,n);o=np.zeros(len(P));t=cKDTree(P)
    for a,b,e in zip(c,r,s):j=np.array(t.query_ball_point(a,b*1.6));q=np.linalg.norm(P[j]-a,axis=1)/b;o[j]=np.maximum(o[j],e*sm((1.35-q)/.75))
    return o
IR=1.60
def eye(P,C,RJ,s,IXX=6.42):
    IXX=IXX+.07*s;g=np.array([(IXX-C[0]*s)*s,0,0]);g[1]=-np.sqrt(RJ**2-g[0]**2);g=nz(g);a=nz(np.cross([0,0,1.],g));b=np.cross(g,a);d=nz(P-C);u=d@a*RJ;v=d@b*RJ;f=d@g
    if (a[0]<0):u=-u
    if (b[2]<0):v=-v
    r=np.where(f<0,9,np.hypot(u,v));aa=lambda e,w=.05:sm((e-r)/w+.5)[:,None];c=np.ones((len(P),3))*np.array([184,170,160.]);c*=(1-.13*sm((r-1.9)/1.6))[:,None]*np.array([1,1,1.]);c*=(1-.46*sm((v+.1)/1.4))[:,None]
    t=np.clip(r/IR,0,1);th=np.arctan2(v,u);k=sm((-v+.15)/1.5);iris=np.array([44,28,17.])+(np.array([112,72,38.])-np.array([44,28,17.]))*k[:,None]*sm((1.03-t)/.32)[:,None];iris=iris*(1+.09*np.sin(th*19+3*np.sin(th*5))*sm((t-.45)/.2)*sm((1-t)/.2))[:,None];iris=iris*(1-.50*sm((t-.84)/.14))[:,None]
    m=aa(IR,.09);c=c*(1-m)+iris*m;r=np.where(f<0,9,np.hypot(u,v-.14));m=aa(.80,.14);c=c*(1-m)+np.array([20,13,10.])*m
    h=np.hypot(u+.48,v-.26);m=sm((.23-h)/.06+.5)[:,None];c=c*(1-m)+252*m;h=np.hypot(u-.62,v+.72);m=.30*sm((.34-h)/.3)[:,None];c=c*(1-m)+np.array([205,160,110.])*m;q=np.abs(P[:,0]);k=(.92*sm((4.27-q)/.2)+.80*sm((q-8.80)/.2))[:,None];return c*(1-k)+np.array([112,66,54.])*k      # the corners are skin, not white
def face(P,N,lb,skin,FRK,CHK):
    """P: point on the head at rest. lb: share of each label"""
    x,y,z=P.T;fr=(y<-4)*sm((-N[:,1]-.05)/.3);c=skin.copy();ax=np.abs(x)
    c=c*(1-CHK[:,None])+np.array([196,96,76.])*CHK[:,None]
    nos=np.exp(-((x/1.5)**2+((z-144.6)/1.6)**2))*fr;c*=1+nos[:,None]*np.array([.05,-.05,-.07])
    k=np.exp(-(((ax)/3.5)**4+((z-144.0)/2.1)**4))*fr;c*=1-k[:,None]*np.array([.05,.13,.15])      # the nose is a little warmer than the cheeks
    k=np.exp(-((ax-3.72)/.20)**2)*np.exp(-((z-143.4)/.95)**4)*fr;c*=1-k[:,None]*np.array([.0,.0,.0])      # edge of the wings
    k=np.exp(-((z-134.85-.045*x*x)/.42)**2)*sm((4.6-ax)/2.5)*fr;c*=1-k[:,None]*np.array([.12,.18,.20])      # soft shade under the lower lip
    # lid: a little warmer and darker, one soft fold over it, a soft shade under the eye
    p=np.c_[ax,z];du,iu=TU.query(p);dd,_=TD.query(p);ab=(z-np.interp(ax,LU[:,0],LU[:,1]));bl=(np.interp(ax,LD[:,0],LD[:,1])-z);ix=sm((ax-3.0)/.6)*sm((9.8-ax)/.8)
    k=ix*sm((ab+.05)/.15)*sm((1.15-ab)/.6)*fr;c*=1-k[:,None]*np.array([.07,.13,.15])
    k=np.clip(smp(CRS,x,z)*1.25,0,1)*fr;c*=1-k[:,None]*np.array([.34,.46,.48])
    k=np.exp(-((bl-.55)/.45)**2)*ix*fr;c*=1-k[:,None]*np.array([.05,.09,.09])
    k=np.exp(-((bl-1.05)/np.where(bl<1.05,.45,.16))**2)*sm((ax-3.4)/1.2)*sm((9.6-ax)/2.)*fr;c*=1-k[:,None]*np.array([.12,.19,.20])      # the soft pad under the eye
    fo=PC([3.9,4.5,5.3,6.1,6.8,7.2],[143.6,142.9,142.05,141.2,140.2,139.2])(np.clip(ax,3.9,7.2));k=np.exp(-((z-fo)/np.where(z>fo,.60,.34))**2)*sm((ax-3.8)/.7)*sm((7.3-ax)/.9)*fr;c*=1-k[:,None]*np.array([.10,.17,.20])      # the fold of the smile
    c=c*(1-FRK[:,None])+c*np.array([.68,.52,.40])*FRK[:,None];k=np.clip(smp(NOS,x,z)*2.2,0,1)*(y<-9)*.92;c=c*(1-k[:,None])+np.array([84,38,24.])*k[:,None]
    # brows and lashes
    g=smp(BS,x,z)*fr*.42;c=c*(1-g[:,None])+np.array([74,48,34.])*g[:,None];g=smp(BR,x,z)*fr*.90;c=c*(1-g[:,None])+np.array([46,31,24.])*g[:,None]
    g=smp(LA,x,z)*fr*.92*(1-lb['eyein']);c=c*(1-g[:,None])+np.array([30,19,15.])*g[:,None]
    q=np.linspace(0,1,240)[iu];w=np.interp(q,[0,.12,.4,.8,.95,1],[.02,.04,.05,.05,.04,.02]);k=sm((w-du)/.08+.5)*(y<-6);k=np.maximum(k,lb['rimu'])*.95;c=c*(1-k[:,None])+np.array([32,20,16.])*k[:,None]
    k=np.exp(-(dd/.10)**2)*(y<-6)*.42*sm((ax-4.0)/2.)*(1-lb['rimu']);c=c*(1-k[:,None])+np.array([84,48,38.])*k[:,None]
    k=lb['riml']*.75;c=c*(1-k[:,None])+np.array([186,122,100.])*k[:,None]
    k=np.exp(-(((ax-3.45)/.34)**2+((z-147.72)/.22)**2))*(y<-6)*.7;c=c*(1-k[:,None])+np.array([184,108,92.])*k[:,None]
    # lips: natural brown rose, the upper one darker, a soft light on the lower one. The edge is soft, the corners fade
    l=np.clip(lb['lip'],0,1)*sm((6.95-ax)/.4);up=sm((z-np.interp(ax,[0,3,5,6.5],[138.2,138.6,139.3,139.7]))/.5);lc=np.array([170,100,86.])*(1-up[:,None])+np.array([130,73,59.])*up[:,None];lc=lc*(1+.10*np.exp(-((x/2.6)**2+((z-136.15)/.35)**2)))[:,None];lc=lc*(1+.012*np.sin(x*9+1.2*np.sin(x*3.1)))[:,None];l=sm((l-.52)/.36)*.94;c=c*(1-l[:,None])+lc*l[:,None]
    for n_,co in(('cave',(66,22,20)),('gum',(166,82,76)),('tongue',(128,56,50)),('lipin',(120,52,46))):k=np.clip(lb[n_],0,1)[:,None];c=c*(1-k)+np.array(co,float)*k
    k=lb['tooth'][:,None];c=c*(1-k)+np.array([218,210,192.])*k*(1-sm((ax-2.6)/2.4)[:,None]*np.array([.26,.32,.38])-(.18*sm((z-139.2)/.7)*(z>138.4))[:,None]);return c
