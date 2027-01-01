# Oriang's head: clean rings (template edge flow) laid on her ORIGINAL surface. Landmarks: original skin for depth, sheet for the lines of lids and lips
from fit import *
from scipy.interpolate import RBFInterpolator
def sh(p):return np.asarray(p,float)      # lines of the sheet are read in cm with grid.py
c_=OV[OT].mean(1);HS0=OT[(COMP==0)&(c_[:,2]>113)&(np.abs(c_[:,0])<np.where(c_[:,2]>126,14.6,11.6))&(c_[:,1]>-22)]
def refine(V,T,it=2,al=.72):      # the flat faces of the old mesh get round: points of the new mesh lie on the curved skin
    for _ in range(it):
        w=np.unique(np.round(V[T.ravel()],3),axis=0,return_inverse=True)[1].ravel().reshape(-1,3);P=np.zeros((w.max()+1,3));P[w.ravel()]=V[T.ravel()]
        n=np.zeros_like(P);k=np.cross(P[w[:,1]]-P[w[:,0]],P[w[:,2]]-P[w[:,0]]);[np.add.at(n,w[:,i],k) for i in range(3)];n=nz(n)
        E=np.sort(np.concatenate([w[:,[0,1]],w[:,[1,2]],w[:,[2,0]]]),1);u,iv=np.unique(E,axis=0,return_inverse=True);iv=iv.ravel();a,b=u.T;m=(P[a]+P[b])/2
        pr=lambda i:m-((m-P[i])*n[i]).sum(1)[:,None]*n[i]
        m2=(1-al)*m+al*(pr(a)+pr(b))/2;d=m2-m;l=np.linalg.norm(d,axis=1);L=np.linalg.norm(P[a]-P[b],axis=1);ok=(n[a]*n[b]).sum(1)>.35;m2=np.where(ok[:,None],m+d*np.minimum(1,.12*L/np.maximum(l,1e-9))[:,None],m)
        q=len(w);x,y,z=(len(P)+iv[i*q:(i+1)*q] for i in range(3));V=np.r_[P,m2];T=np.concatenate([np.c_[w[:,0],x,z],np.c_[x,w[:,1],y],np.c_[z,y,w[:,2]],np.c_[x,y,z]])
    return V,T
TV,TT=refine(OV,HS0);print('target',len(TT))
V,F,wi,ww,ids=part('head');tag=[str(t) for t in BS['htag']];BL=BS['bl'][:,ids];G=nbr(F,len(V));TN=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
tg=np.array([t.split("'")[1] if "'" in t else '' for t in tag]);row=np.array([int(t.split(',')[1]) if ',' in t else -1 for t in tag])
eyeR=np.char.startswith(tg,'eye');ball=np.char.startswith(tg,'ball');mou=(tg=='mouth')
yo=lambda x,z:(lambda t:-60+np.nanmean(t))(np.array([ray(TV,TT,np.array([[s*x+a,-60.,z+b]]),np.array([[0,1.,0]]),'near')[0] for s in(1,-1) for a in(-.2,.2) for b in(-.2,.2)]))
yn=lambda x,z:-60+ray(V,TN,np.array([[x,-60.,z]]),np.array([[0,1.,0]]),'near')[0]
_f=TV[(TV[:,1]<-7)];_t=cKDTree(_f[:,[0,2]])
near_=lambda x,z:_f[_t.query([x,z])[1]][1]
zb=lambda VV,TT_,x,y,z0:z0+ray(VV,TT_[VV[TT_][:,:,1].mean(1)<-5.5],np.array([[x,y,z0]]),np.array([[0,0,1.]]),'near')[0]
print('template chin',zb(V,TN,.01,-8.5,118),zb(V,TN,.01,-11,118),'hers',[round(float(zb(TV,TT,.01,y,112)),2) for y in(-8,-10,-12,-14)])
# front: template (x,z) -> hers (x,z)
LM=[((6.15,133.05),(8.05,132.6)),((2.42,132.5),(2.75,131.6)),((4.2,134.3),(5.5,134.5)),((4.2,131.7),(5.4,131.1)),((0,129.4),(0,128.7)),((1.75,128.6),(2.5,128.0)),((0,127.75),(0,126.4)),((3.2,126.2),(4.6,124.8)),((0,126.95),(0,125.2)),((0,124.55),(0,122.1)),((0,121.6),(0,119.9)),((0,132.8),(0,131.9)),((0,137),(0,138.6)),((5,137),(6.2,138.0)),((7.5,128),(8.8,127.4)),((6,124.6),(6.9,123.3)),((4.6,129.3),(5.9,129.4)),((6.3,130.3),(7.8,130.4)),((2.9,130.4),(3.7,130.1)),((4.2,127.6),(5.3,127.3)),((2.6,136),(3.4,136.4)),((1.4,130.9),(1.6,130.6)),((6.6,135),(8.6,135.4))]
P0=[];P1=[]
for a,b in LM:
    p=np.array([a[0],yn(*a),a[1]]);q=np.array([b[0],yo(*b),b[1]])
    if a[0] in(6.15,2.42,4.2):q[1]=(near_(b[0],b[1])+near_(-b[0],b[1]))/2;print('lid depth',b,round(float(q[1]),2))
    if a==(0,126.95):p[1]=yn(0,127.05);q[1]=yo(0,125.1)
    if not np.isfinite(p[1]+q[1]):print('no depth',a,b,p[1],q[1]);continue
    if b[0]==0:q[1]=-60+ray(TV,TT,np.array([[.02,-60.,b[1]]]),np.array([[0,1.,0]]),'near')[0]
    for s in((1,-1) if a[0] else (1,)):P0.append(p*[s,1,1]);P1.append(q*[s,1,1])
# ear: rim and lobe, (y,z) on both. x comes from the skin
isear0=(np.abs(V[:,0])>8.6)&(V[:,1]>-3.6)&(V[:,1]<2.2)&(V[:,2]>127.6)&(V[:,2]<135.6)
EAR=[((-.9,135.25),(-2.0,134.4)),((1.0,134.4),(-.5,133.5)),((1.6,132.1),(.2,131.2)),((.77,129.3),(-1.0,128.0)),((-1.2,127.85),(-3.0,125.9)),((-2.4,128.3),(-4.0,126.6)),((-3.2,130.85),(-4.5,129.6)),((-3.1,133.3),(-4.5,132.6))]
er=np.where(isear0&(V[:,0]>0))[0];ctr=np.array([-2.2,130.3])
for a,b in EAR:
    d=np.linalg.norm(V[er][:,1:]-np.array(a),axis=1)-.12*V[er][:,0];i=er[d.argmin()];b=np.array(b,float);bi=b+(ctr-b)*.09;xs=[60-ray(TV,TT,np.array([[60.*s,bi[0],bi[1]]]),np.array([[-1.*s,0,0]]),'near')[0] for s in(1,-1)];x=np.nanmean([x for x in xs if 10.3<x<14.6] or [np.nan]);x=max(x,13.6) if b[0]>-1.2 else x;print('ear',V[i].round(1),'->',round(float(x),1),b)
    if not np.isfinite(x):continue
    for s in(1,-1):P0.append(V[i]*[s,1,1]);P1.append(np.array([x*s,b[0],b[1]]))
# neck, jaw, back of the head
def hor(z,az,VV,TT_,c):d=np.array([[np.sin(az),-np.cos(az),0]]);o=np.array([[0,c,z]]);return o[0]+d[0]*ray(VV,TT_,o,d,'far')[0]
for z0,z1 in((116.5,114.9),(118.5,116.8),(120.3,118.2)):
    for az in(0,.8,1.57,2.3,3.1416):
        p=hor(z0,az,V,TN,.3);q=hor(z1,az,TV,TT,-.5)
        if np.isfinite(p.sum()+q.sum()):
            for s in((1,-1) if .1<az<3 else (1,)):P0.append(p*[s,1,1]);P1.append(q*[s,1,1])
for p,q in(((0,-8.5),(0,-10.)),((1.6,-10.5),(2.2,-12.7)),((3.2,-8),(4.2,-10.2)),((5.5,-5),(7.,-6.6)),((7.5,-3.2),(9.2,-4.6))):
    a=np.array([p[0]+.01,p[1],zb(V,TN,p[0]+.01,p[1],112)]);b=np.array([q[0]+.01,q[1],zb(TV,TT,q[0]+.01,q[1],116.5)]);print('jaw',a.round(1),b.round(1))
    if np.isfinite(a.sum()+b.sum()):
        for s in((1,-1) if p[0] else (1,)):P0.append(a*[s,1,1]);P1.append(b*[s,1,1])
for z0,z1 in((125,123.),(128.5,127.),(132,132.)):
    for az in(2.5,3.1416):
        p=hor(z0,az,V,TN,-2);q=np.array([0,-1.5,z1])+np.array([np.sin(az),-np.cos(az),0])*{123.:7.2,127.:9.6,132.:11.}[z1]
        for s in((1,-1) if az<3 else (1,)):P0.append(p*[s,1,1]);P1.append(q*[s,1,1])
for y0,z0,y1,z1 in((-8.5,131,-11.0,131.),(-6.5,136,-9.0,136.),(-7,127,-9.5,126.)):
    p=np.array([60-ray(V,TN,np.array([[60.,y0,z0]]),np.array([[-1.,0,0]]),'near')[0],y0,z0]);q=np.array([60-ray(TV,TT,np.array([[60.,y1,z1]]),np.array([[-1.,0,0]]),'near')[0],y1,z1]);print('side',p.round(1),q.round(1))
    for s in(1,-1):P0.append(p*[s,1,1]);P1.append(q*[s,1,1])
P0,P1=np.array(P0),np.array(P1);k=np.isfinite((P0+P1).sum(1));P0,P1=P0[k],P1[k];print('landmarks',len(P0));K0=1.5
f=RBFInterpolator(P0,P1-P0*K0,kernel='thin_plate_spline',smoothing=.4);W=f(V)+V*K0;print('landmark error',np.linalg.norm(f(P0)+P0*K0-P1,axis=1).max().round(2))

# pull the rings onto her skin: even moves over the neighbours, first stiff, then soft
import scipy.sparse.linalg as sl
isear=(np.abs(V[:,0])>8.6)&(V[:,1]>-3.4)&(V[:,1]<2.4)&(V[:,2]>127.3)&(V[:,2]<135.8)&(np.abs(V[:,0])>7.6+.0*V[:,1])
L_=sp.identity(len(V))-G;TNn=nz(np.cross(TV[TT[:,1]]-TV[TT[:,0]],TV[TT[:,2]]-TV[TT[:,0]]));tree=cKDTree(TV[TT].mean(1))
def nrm(V):
    n=np.zeros_like(V);k=np.cross(V[TN[:,1]]-V[TN[:,0]],V[TN[:,2]]-V[TN[:,0]]);[np.add.at(n,TN[:,i],k) for i in range(3)];return nz(n)
# the original smile is crooked: rings get symmetric first, the smile of the sheet comes later
nost=(np.abs(V[:,0])<1.9)&(V[:,2]>127.3)&(V[:,2]<128.9)&(V[:,1]>-13.6)&(V[:,1]<-9)&~mou
nost|=(np.abs(V[:,0])<2.4)&(V[:,2]>127.2)&(V[:,2]<129.6)&(V[:,1]<-9)&~mou;hold=ball|nost|(eyeR&(row>=3))|(mou&(row>=2))
pa=cKDTree(V*mir).query(V);PK=(pa[0]<.06)&(pa[1][pa[1]]==np.arange(len(V)));PA=pa[1];zeye=lambda W:((np.abs(W[:,0])-5.7)/4.3)**2+((W[:,2]-132.6)/2.5)**2<1      # splinters of the old lashes: no surface to follow
print('exact partners',PK.sum(),'of',len(V))
def nicp(W,lams,sym=True,reach=2.5,keep=None):
    for lam in lams:
        n=nrm(W);D=np.zeros_like(W);S=np.zeros(len(W))
        for m in((np.ones(3),mir) if sym else (np.ones(3),)):
            q=closest(TV,TT,W*m,24);tn=TNn[tree.query(q)[1]];d=q*m-W;l=np.linalg.norm(d,axis=1);ok=(l<reach)&((tn*m*n).sum(1)>.45)&~hold&~(zeye(W)&(W[:,1]<-6))
            if keep is not None:ok&=keep
            D+=d*ok[:,None];S+=ok
        w=(S>0).astype(float);D/=np.maximum(S,1)[:,None];dn=(D*n).sum(1)[:,None]*n;D=.75*dn+.25*D
        A=(lam*(L_.T@L_)+sp.diags(w+1e-4)).tocsc();d=sl.splu(A).solve(w[:,None]*D);W=W+d
        if sym:W=np.where(PK[:,None],(W+W[PA]*mir)/2,W)
    return W
W1=nicp(W,[60,40,25,15,10,6,4,3,2,1.5,1,1],reach=2.5)
q=closest(TV,TT,W1,24);dd=np.linalg.norm(q-W1,axis=1);print('to her skin: mean',dd[~hold&(W1[:,2]>116)].mean().round(3),'95',np.percentile(dd[~hold&(W1[:,2]>116)],95).round(2),'bad',W1[(dd>.5)&~hold&(W1[:,2]>116)].round(1)[:12].tolist());W=W1
np.savez('h0.npz',W=W,V0=V,F=F,TV=TV,TT=TT)
W_NICP=W.copy()
def spread(W,D,w,lam):      # moves some points exactly and lets the skin between follow softly
    A=(lam*(L_.T@L_)+sp.diags(w)).tocsc();return W+sl.splu(A).solve(w[:,None]*D)
# ---- eyes: round balls, lids on the lines of the sheet (mean of her two eyes)
EYEY=np.mean([near_(s*x,z) for s in(1,-1) for x,z in((5.5,134.3),(5.4,131.2))])+.2;print('eye front',round(float(EYEY),2));RN=2.15;RJ=3.75;CN=np.array([4.05,-8.78,133.12]);CJ=np.array([5.4,EYEY+RJ,132.72])
bl=lambda x,z,c,R:c[1]-np.sqrt(np.maximum(R*R-(x-c[0])**2-(z-c[2])**2,(.42*R)**2))
NU=np.array([(2.48,132.54),(2.58,132.84),(2.7,133.1),(2.89,133.35),(3.15,133.57),(3.45,133.74),(3.78,133.85),(4.12,133.92),(4.47,133.94),(4.81,133.93),(5.13,133.88),(5.42,133.79),(5.66,133.67),(5.85,133.52),(5.97,133.32),(6.08,133.05)])
NL=np.array([(2.48,132.54),(2.52,132.4),(2.63,132.26),(2.8,132.14),(3.02,132.05),(3.28,131.99),(3.58,131.95),(3.9,131.95),(4.24,131.98),(4.6,132.04),(4.94,132.14),(5.24,132.25),(5.51,132.38),(5.74,132.53),(5.92,132.7),(6.04,132.87),(6.08,133.05)])
SU=sh([(2.78,131.6),(3.0,131.95),(3.3,132.4),(3.6,132.84),(4.0,133.24),(4.5,133.6),(5.0,133.77),(5.5,133.82),(6.0,133.75),(6.5,133.55),(7.0,133.24),(7.5,132.9),(8.05,132.6)]);SL=sh([(2.78,131.6),(3.1,131.56),(4,131.53),(5,131.5),(6,131.53),(6.5,131.62),(7,131.85),(7.5,132.18),(8.05,132.6)])
def zmap(x,z):
    X=SU[0,0]+(x-2.48)*(SU[-1,0]-SU[0,0])/(6.08-2.48);u,l=np.interp(x,*NU.T),np.interp(x,*NL.T);U,L=np.interp(X,*SU.T),np.interp(X,*SL.T);g=np.maximum(u-l,.25);return X+OFF*np.interp(X,[2.0,2.8,5.,6.8,8.,8.6],[.10,.34,.26,.10,.20,.15]),np.where(z>u,U+(z-u)*1.3,np.where(z<l,L+(z-l)*1.3,L+(z-l)/g*(U-L)))
NW=.30;SH=(.62,.32,.22);OFF=0      # her left eye sits a little further out on the sheet: every eye gets its own lines
ex=lambda p:(lambda q:np.c_[q[0],bl(q[0],q[1],CJ,RJ)+.95*(p[:,1]-bl(p[:,0],p[:,2],CN,RN))-.07,q[1]])(zmap(p[:,0],p[:,2]))
BJ=np.zeros_like(BL);D=np.zeros_like(W);w=np.zeros(len(W));wskin=np.where(ball,0,.35)
for h,q in enumerate('lr'):
    OFF=1. if q=='l' else 0.;s=[1,1,1] if q=='l' else [-1,1,1];k=np.where(tg=='eye'+q)[0];p=V[k]*s;e=ex(p)*s;t=ex(p+BL[h][k]*s)*s;BJ[h][k]=(t-e)*np.array([.12,.55,1,1,1])[row[k]][:,None]
    k2=k[row[k]>=2];D[k2]=(ex(V[k2]*s)*s)-W[k2];w[k2]=30;wskin[k]=0
    m=np.where(tg=='ball'+q)[0];W[m]=(V[m]*s-CN)*RJ/RN*s+CJ*s
# ---- mouth: the line and the lips of the sheet, small smile, higher on her left
LX=sh([(-4.15,124.62),(-3.5,124.5),(-3,124.4),(-2,124.17),(-1,124.06),(0,124.02),(.5,124.04),(1,124.1),(2,124.3),(3,124.5),(4,124.76),(4.5,124.95),(4.95,125.1)])
CXR,CXL=LX[0,0],LX[-1,0]
lz=lambda x:np.interp(x,*LX.T)
hu=lambda t:np.interp(t,[-1,-.72,-.48,-.29,-.14,.04,.24,.4,.6,.8,1],[0,.30,.73,1.05,1.17,1.05,1.17,.92,.55,.19,0]);hl=lambda t:np.interp(t,[-1,-.72,-.48,-.24,0,.2,.4,.6,.8,1],[0,.30,.68,1.0,1.07,1.09,1.08,.75,.25,0])
k3=mou&(row==3);cx=np.abs(V[k3,0]).max();mid=lambda x:np.interp(np.abs(x),*(lambda a:(a[:,0],a[:,1]))(np.array(sorted([(abs(V[i,0]),V[i,2]) for i in np.where(mou&(row==4))[0]]))))
front=lambda x,z:-60+ray(TV,TT,np.c_[x,np.full(len(x),-60.),z],np.tile([0,1.,0],(len(x),1)),'near')
gx=np.linspace(0,7.4,20);yu=np.nanmean([front(s*gx,np.full(20,z)) for s in(1,-1) for z in(125.9,125.6)],0);yl=np.nanmean([front(s*gx,np.full(20,z)) for s in(1,-1) for z in(122.5,122.2)],0);YL=np.convolve(np.pad((yu+yl)/2,2,'edge'),[.1,.2,.4,.2,.1],'valid');print('depth behind the lips',YL.round(1)[::4])
for i in np.where(mou&(row>=1))[0]:
    t=V[i,0]/cx;X=t*(CXL if t>0 else -CXR);T_=np.clip(t,-1,1);up=V[i,2]>=mid(V[i,0]);r=row[i];b=np.sqrt(max(1-T_**2,0));yb=np.interp(abs(X),gx,YL)
    H=hu(T_) if up else -hl(T_);fz,fy=({1:(1,.0),2:(.5,-.44),3:(.02,-.30),4:(.0,.35)} if up else {1:(1,.05),2:(.52,-.40),3:(.02,-.22),4:(.0,.35)})[r]
    # toward the corners the lower lip fades flat into the skin: its edge stood 3 mm proud there and caught the light
    if not up and r in(2,3):fy*=float(sm((.97-abs(T_))/.42))
    e=max(abs(t)-1,0);D[i]=np.array([X,yb+fy*b+(.12 if r>=3 else 0)*(1-b),lz(np.clip(X,CXR,CXL))+fz*H])-W[i];w[i]=30
near_m=(np.abs(W[:,0])<5.8)&(W[:,2]>122.)&(W[:,2]<126.2)&(W[:,1]<-10);wskin[mou]=0;wskin[near_m&~mou]=.02
w=np.where(w>0,w,np.where(ball,1,wskin));W=spread(W,D,w,2.);
nz_=(np.abs(V[:,0])<2.5)&(V[:,2]>127.2)&(V[:,2]<130.6)&(V[:,1]<-9)      # the nose with its nostrils keeps the form of the clean template
soft=~nz_&(~mou|(row==0))&~ball&~eyeR&(W[:,1]<-7)&(W[:,2]>118.5)&(W[:,2]<137)
for _ in range(5):W=W+.4*soft[:,None]*(G@W-W)
# ---- outline of cheeks and jaw as on the sheet, both sides the same; slim straight neck
OZ=np.array([119.0,119.15,119.5,120,121,122,123,124,125,126,127,128,129,131,133,135]);OX=np.array([0,2.2,3.35,4.5,6.05,7.25,8.15,8.85,9.35,9.7,9.95,10.1,10.18,10.2,10.1,9.9])
fc=TN[(W[TN][:,:,1].max(1)<-4.2)&~isear[TN].any(1)];
def outline(W):
    zz=np.linspace(119.6,133.5,34);o=[]
    P=[]
    for a,b in((0,1),(1,2),(2,0)):
        for t in np.linspace(0,1,6)[:-1]:P.append(W[fc[:,a]]*(1-t)+W[fc[:,b]]*t)
    P=np.concatenate(P)
    for z in zz:k=np.abs(P[:,2]-z)<.3;o.append(np.abs(P[k,0]).max())
    return zz,np.convolve(np.pad(o,2,'edge'),[.1,.2,.4,.2,.1],'valid')
for it in range(6):
    zz,hw=outline(W);g=np.interp(zz,OZ,OX)/hw;k=np.interp(W[:,2],zz,g);hx=np.interp(W[:,2],zz,hw);a=sm((np.abs(W[:,0])/hx-.25)/.6)*sm((-W[:,1]-3.8)/3)*(W[:,2]>119.2)*sm((135.5-W[:,2])/2)*~ball*~isear*~(mou&(row>0))*~(eyeR&(row>1))
    W[:,0]*=1+(k-1)*a*.8
    q=soft*sm((np.abs(W[:,0])-4)/3)
    W=W+.25*q[:,None]*(G@W-W)
print('outline off, cm',(outline(W)[1]-np.interp(outline(W)[0],OZ,OX)).round(2)[::4])
# lowest line of the chin
for it in range(5):
    q=np.arange(0,5.1,.5);lz=[]
    fd=TN[W[TN][:,:,1].max(1)<-8.]
    for x in q:
        ys=np.arange(-15.5,-8.5,.4);h=np.concatenate([ray(W,fd,np.c_[0*ys+s_*x+.01,ys,0*ys+113.],np.tile([0,0,1.],(len(ys),1)),'near') for s_ in(1,-1)]);lz.append(113+np.nanmin(h))
    d=np.interp(q,OX[:6],OZ[:6])-np.array(lz);d=np.convolve(np.pad(d,2,'edge'),[.1,.2,.4,.2,.1],'valid');W[:,2]+=.8*np.interp(np.abs(W[:,0]),q,d)*sm((124.5-W[:,2])/4.5)*sm((-W[:,1]-7.5)/3)
print('chin off',d.round(2)[::4])
# ---- depth: the face hangs under the forehead, near the ear. Only the depth moves, the front view stays
FD,ED=1.25,.8
def depth(P,earpart):
    o=P.copy();o[:,1]+=np.where(earpart,-ED,FD*sm((-P[:,1]-1.0)/9.5)*sm((P[:,2]-114.5)/4.));return o
rig=np.zeros(len(W),bool)
ew=isear.astype(float)
for _ in range(6):ew=np.maximum(isear*1.,.5*ew+.5*(G@ew))
A_=depth(W,np.zeros(len(W),bool));B_=W-[0,ED,0];W2=A_*(1-ew[:,None])+B_*ew[:,None]
m=ball|(eyeR&(row>=2));W2[m]=W[m]+[0,FD*float(sm(np.array((-CJ[1]-1.0+1.5)/9.5))),0];off=FD*float(sm(np.array((-CJ[1]-1.0+1.5)/9.5)));CJ[1]+=off
dd=W2-W
for _ in range(3):dd=np.where(m[:,None],dd,.5*dd+.5*(G@dd))
W=W+dd;ch_=sm((121.2-W[:,2])/1.2)*sm((-W[:,1]-5)/2)*sm((W[:,2]-117)/1)*~ball
for _ in range(6):W=W+.4*ch_[:,None]*(G@W-W)
print('eye back',round(off,2))
# a small child's nose: the tip comes back a little, the root stays. The corner of the throat is soft
th=np.exp(-(((W[:,1]+6.6)/2.4)**2+((W[:,2]-119.2)/2.)**2))*(np.abs(W[:,0])<7)*(W[:,1]<-2)
for _ in range(10):W=W+.5*th[:,None]*(G@W-W)
LB=L_.T@L_
def sheet_(W,zone,hold):      # bent sheet through what is held: no creases, even faces
    A=(LB+sp.diags(np.where(zone,hold,1e4))).tocsc();return sl.splu(A).solve(np.where(zone,hold,1e4)[:,None]*W)
ax_=np.abs(W[:,0]);fr_=(W[:,1]<-6)&~ball
ze=fr_&~(eyeR&(row>=2))&(((ax_-5.7)/4.6)**2+((W[:,2]-132.7)/2.9)**2<1)
zm=fr_&~(mou&(row>=1))&(((ax_-4.8)/2.4)**2+((W[:,2]-124.8)/2.2)**2<1)
W=sheet_(W,ze|zm,.03);ch=fr_&~mou&(W[:,2]<122.6)&(W[:,2]>116.5)&(ax_<8);W=sheet_(W,ch,.06)
def nose(W):
    W=W.copy();x,z=W[:,0],W[:,2];f=(W[:,1]<-13.2+FD)&~mou
    for s in(1,-1):
        g=np.exp(-((x-2.0*s)/.75)**2-((z-127.75)/.75)**2)*f;W[:,0]+=s*.22*g;W[:,1]-=.10*g
        g=np.exp(-((x-3.2*s)/.55)**2-((z-128.0)/.9)**2)*f;W[:,1]+=.12*g
    return W
W=nose(W)
# from the side: lips a little back, chin a little forward, so nose base, lips and chin hang in one soft line
def prof(W):
    z=W[:,2];c=np.exp(-(W[:,0]/5.)**2)*(W[:,1]<-8);W=W.copy();W[:,1]+=c*(LIPB*np.exp(-((z-124.3)/1.9)**2)-CHINF*np.exp(-((z-120.6)/1.9)**2));return W
LIPB,CHINF=.30,.80;W=prof(W)
# the nose from the side: a round small tip instead of a point, the root a little fuller
def side(W):
    fr=TN[(W[TN][:,:,1].max(1)<-8)];zz=np.linspace(126.6,136,48);q=np.c_[np.full(48,.02),np.full(48,-60.),zz];y=-60+ray(W,fr,q,np.tile([0,1.,0],(48,1)),'near')
    T=np.interp(zz,[126.6,127.2,127.8,128.4,129,129.6,130.3,131,132,133,134.5,136],[-16.45,-16.88,-17.22,-17.36,-17.26,-16.95,-16.5,-16.13,-15.8,-15.68,-15.75,-15.95])+FD*sm((zz-126)*0+1);d=np.convolve(np.pad(T-y,2,'edge'),[.1,.2,.4,.2,.1],'valid');W=W.copy();z=W[:,2]
    W[:,1]+=np.interp(z,zz,d,left=0,right=0)*np.exp(-(np.abs(W[:,0])/np.interp(z,[127,129,133],[1.7,1.7,2.0]))**2.5)*(W[:,1]<-11)*sm((z-126.4)/.6)*sm((136-z)/1.5)*~mou*~eyeR*~ball;return W
for _ in range(4):W=side(W)
import headfix
W=headfix.fix(W,G,ball|(eyeR&(row>=1))|(mou&(row>=1)),isear,OZ,OX,outline)
for it in range(5):
    zz,hw=outline(W);g=np.interp(zz,OZ,OX)/hw;k=np.interp(W[:,2],zz,g);hx=np.interp(W[:,2],zz,hw);a=sm((np.abs(W[:,0])/hx-.45)/.45)*sm((-W[:,1]-2.5)/3)*(W[:,2]>119.2)*sm((135.5-W[:,2])/2)*~ball*~isear*~(mou&(row>0))*~(eyeR&(row>1));W[:,0]*=1+(k-1)*a*.8
print('outline after the fix, cm',(outline(W)[1]-np.interp(outline(W)[0],OZ,OX)).round(2)[::4])
# no skin inside an eyeball, open or shut
def out_ball(P,only):
    P=P.copy()
    for q,s in(('l',1),('r',-1)):
        c=CJ*[s,1,1];k=only&~ball&(P[:,0]*s>0)&(P[:,1]<CJ[1]+1.5);d=P[k]-c;l=np.linalg.norm(d,axis=1);r=np.maximum(l,RJ+.10);P[k]=c+d*(r/l)[:,None]
    return P
for _ in range(3):
    W=out_ball(W,np.ones(len(W),bool));k_=sm((3.2-np.abs(np.linalg.norm(np.abs(W)*[1,-1,1]-CJ,axis=1)-RJ))/2)*~ball*~(eyeR&(row>=2))*~mou
    W=W+.3*k_[:,None]*(G@W-W)
W=out_ball(W,np.ones(len(W),bool))
for h in(0,1):T_=out_ball(W+BJ[h],np.abs(BJ[h]).max(1)>.01);BJ[h]=np.where((np.abs(BJ[h]).max(1)>.01)[:,None],T_-W,0)
# her ears lie close to the head under the hair
# shut eyes: the skin round the outer and inner corner follows softly, no fold
kb=((np.abs(BJ[0]).max(1)>1e-4)|(np.abs(BJ[1]).max(1)>1e-4));zb=(((ax_-5.7)/5.2)**2+((W[:,2]-132.7)/4.)**2<1)&(W[:,1]<-5)&~ball&~(eyeR&(row>=2))&~mou
for h in(0,1):BJ[h]*=np.where(eyeR&(row==2),1-sm((ax_-8.0)/.9)*.9,1)[:,None]
zb|=eyeR&(row==2)&(ax_>8.3)
AB=(LB+sp.diags(np.where(zb,.004,1e4))).tocsc();AB=spl.splu(AB) if 'spl' in globals() else sl.splu(AB)
for h in(0,1):BJ[h]=AB.solve(np.where(zb,.004*0,1e4)[:,None]*BJ[h])
# the last ring of the lids goes a little into the ball, open and shut: no gap from any side
for q,sg in(('l',1),('r',-1)):
    k=(tg=='eye'+q)&(row==4);c=CJ*[sg,1,1];tuck=lambda P:c+(P-c)*((RJ-.28)/np.linalg.norm(P-c,axis=1))[:,None]
    B_h=[tuck(W[k]+BJ[h][k]) if np.abs(BJ[h][k]).max()>.05 else None for h in(0,1)];W[k]=tuck(W[k])
    for h in(0,1):BJ[h][k]=B_h[h]-W[k] if B_h[h] is not None else 0
# the corner where the jaw meets the neck under the ear is soft: a child has no hard jaw edge
k=np.exp(-(((W[:,1]+2.6)/2.3)**2+((W[:,2]-122.8)/3.4)**2)**1.5)*(np.abs(W[:,0])>4)*~isear;k=(1.3*k).clip(0,1)
for _ in range(16):W=W+.5*k[:,None]*(G@W-W)
# the nose: the folded shelf of the template's nostrils goes. One soft sheet through the ridge and the cheeks, then round wings and a round underside where the sheet has them. The nostrils are paint
ax_=np.abs(W[:,0]);zn=(ax_<2.95)&(W[:,2]>126.35)&(W[:,2]<129.3)&(W[:,1]<-10.5)&~mou&~ball;mid_=zn&(ax_<.35)&(W[:,2]>127.3)
hl_=np.where(mid_,2.,np.where(ax_<1.0,.05,.006));W=sheet_(W,zn,hl_)
d_=np.zeros_like(W);b_=lambda cx,cz,sx,sz:np.exp(-((ax_-cx)/sx)**2-((W[:,2]-cz)/sz)**2)*(W[:,1]<-10.5)*~mou*~ball
g=b_(1.75,127.85,.75,.75);d_[:,1]-=NW*g;d_[:,0]+=.16*g*np.sign(W[:,0]);g=b_(2.95,127.9,.35,.9);d_[:,1]+=.10*g
# the underside turns in under a round edge: forward above it, back below it
bw=np.exp(-(ax_/2.35)**6)*(W[:,1]<-10.5)*~mou*~ball*(1-.25*np.exp(-((ax_-1.05)/.45)**2));d_[:,1]+=bw*(-SH[0]*np.exp(-((W[:,2]-127.75)/.5)**2)+SH[1]*np.exp(-((W[:,2]-126.55)/.5)**2));d_[:,2]-=bw*SH[2]*np.exp(-((W[:,2]-127.55)/.45)**2)
W+=d_
for _ in range(2):W=W+.25*(zn&~mid_)[:,None]*(G@W-W)
# the corners of the mouth: no small peak
for cx,cz in((4.95,125.05),(-4.15,124.6)):
    k=np.exp(-(((W[:,0]-cx)/.75)**2+((W[:,2]-cz)/.6)**2)**2)*(W[:,1]<-8)
    for _ in range(5):W[:,1]+=(.5*k*((G@W)[:,1]-W[:,1]))
# the ear gets its form: rim, groove, fold and bowl
import earo
en=nrm(W);k=isear&(np.abs(W[:,0])>9.5)&(en[:,0]*np.sign(W[:,0])>.15);W[k,0]+=np.sign(W[k,0])*earo.h(W[k,1],W[k,2])*np.clip(en[k,0]*np.sign(W[k,0])*1.6,0,1)
np.savez('headj.npz',V=W,F=F,wi=wi,ww=ww,bl=BJ,tag=tg,row=row,ids=ids,CJ=CJ,RJ=RJ,ear=isear)
np.savez('h0.npz',W=W,V0=V,F=F,TV=TV,TT=TT)
if __name__=='__main__':
    from mj import out
    C=np.tile([.8,.62,.5],(len(W),1));C[ball]=1;C[mou&(row>=1)]=[.72,.45,.38];out('t/h0.json',W,F,C);out('t/h0b.json',W+BJ.sum(0),F,C)
    T3=TV.copy();T3[:,1]+=FD*sm((-TV[:,1]-1)/9.5)*sm((TV[:,2]-116)/4);out('t/tg.json',T3,np.c_[TT,-np.ones(len(TT),int)],np.tile([.62,.75,.62],(len(TV),1)))
