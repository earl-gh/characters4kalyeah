"""The small black shoulder bag of Oriang, after the sheet: soft box with a raised seam round front and back, a sunken strip along the side, a flap over the upper half with one press stud, the strap sewn on as a wider tab.
Units cm at drawing size, z up, front -y, middle of the bag at 0.  PYTHONPATH=<prop skill>/scripts python3 bag.py OUT"""
import sys;from propkit import *
import propkit as pk
W,H,D=4.45,6.3,2.15                       # half width, half height, half depth
def outline(n,w,h,rt=1.0,rb=1.75):
    """rounded box seen from the front, starts at the middle of the top. rt, rb: radius of the upper and lower corners"""
    a=lambda cx,cz,r,f,t:np.stack([cx+r*np.sin(np.linspace(f,t,9)),cz+r*np.cos(np.linspace(f,t,9))],1);h2=np.pi/2
    P=np.vstack([[(0,h)],a(w-rt,h-rt,rt,0,h2),a(w-rb,-h+rb,rb,h2,2*h2),a(-w+rb,-h+rb,rb,2*h2,3*h2),a(-w+rt,h-rt,rt,3*h2,4*h2),[(0,h)]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,s[-1],n+1);return np.stack([np.interp(u,s,P[:,k]) for k in(0,1)],1)
O=outline(56,W,H)
sag=lambda z:1+.055*np.exp(-((z+H*.52)/3.2)**2)                    # a soft bag is a little fuller below
def loop(k,y,out=0.):
    P=O*V(sag(O[:,1])[:,None].mean()*0+1,1)*k;d=nz(P/V(W,H)) ;q=P+d*out;q[:,0]*=sag(q[:,1]);return np.stack([q[:,0],np.full(len(q),y)-(np.sign(-y)*.10*np.exp(-((q[:,1]+2.6)/2.6)**2) if abs(y)>1.5 else 0),q[:,1]],1)
R=[];lip=[]
def add(k,y,out=0.,l=9.):R.append(loop(k,y,out));lip.append(l)
add(0,-D-.38)
for k,b,l in((.3,.36,4),(.55,.30,2.4),(.78,.20,1.2),(.90,.11,.62),(.955,.04,.30)):add(k,-D-b,0,l)
for y,o,l in((-D-.02,.0,.08),(-D+.03,.10,.0),(-D+.20,.12,-.15),(-D+.36,.05,-.3),(-D+.42,-.12,-.5),(-D+.95,-.20,-1),(0,-.10,-2),(D-.95,-.20,-1),(D-.42,-.12,-.5),(D-.36,.05,-.3),(D-.20,.12,-.15),(D-.03,.10,0),(D+.02,0,.08)):add(1,y,o,l)
for k,b,l in((.955,.03,.3),(.90,.07,.62),(.6,.14,2),(.3,.16,4),(0,.17,9)):add(k,D+b,0,l)
body=np.array(R);LIP=np.repeat(np.array(lip)[:,None],body.shape[1],1)
def thread(c,h,d,al,at=.30,col=(98,101,110)):
    """one row of thread: stitches 0.34 cm long in a soft groove"""
    q=np.abs(d-at);g=np.exp(-(q/.075)**2);s=sm((.036-q)/.02+.5)*sm((np.abs((al/.40)%1-.5)<.36)*1.);c=lay(c,(24,25,29),.55*g);c=lay(c,col,.72*s);return c,h-.03*g+.035*s
def skin(t,base=(45,47,53),light=(68,71,79),edge=(112,114,120)):
    """coated black leather that a child has carried for years: two close charcoals in wide soft areas, corners rubbed to gray, a few soft creases"""
    a=field(t.X,1.7,t.seed);b=field(t.X,.45,t.seed+1);g=field(t.X,.10,t.seed+2);cr=np.exp(-(field(t.X,(1.4,.5,.55),t.seed+3)/.05)**2)*sm((a+.2)/1.2);c=np.zeros(t.shape+(3,))+np.array(base,float);c=lay(c,light,.60*sm((a-.1)/1.3));c=lay(c,(35,36,42),.55*sm((-a-.1)/1.2));c*=(1+.018*np.clip(g,-2,2)-.10*cr)[...,None]
    e=np.exp(-(t.edge/.07)**2);c=lay(c,edge,.42*e*(.35+.65*sm((b+.4)/1.2)));return c,.004*g-.012*cr,134-10*e+10*np.clip(a,-1,1)
pk.MAT['bagskin']=skin
def corners(t,c):                          # the low corners rub first
    k=sm((np.abs(t.X[...,0])-W*.72)/1.0)*sm((-t.X[...,2]-H*.66)/1.2);b=field(t.X,.28,t.seed+9);return lay(c,(104,105,110),.42*k*sm((b+.25)/.9))
def p_body(t,c,h,r):
    d=t.lip;c,h=thread(c,h,np.where((d>.1)&(d<1.1)&(t.rr<.5),d,9),t.cc*37,.42);c=corners(t,c);side=sm((-d-.25)/.3);c=c*(1-.14*side)[...,None];return c,h,r+10*side
p=Prop(seed=11,size=1024);p.add('bag',body,'bagskin',paint=p_body,maps=dict(lip=LIP),density=1.)
# flap: from the back over the top down to the press stud, a slab with real thickness and round lower corners
C=line([(0,D+.30,H-2.6),(0,D+.30,H-.7),(0,D-.35,H+.24),(0,0,H+.32),(0,-D+.35,H+.24),(0,-D-.50,H-.75),(0,-D-.66,H-2.4),(0,-D-.74,1.2),(0,-D-.62,-.35)],.42)
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];Lf=s[-1];rc=1.5;x_=np.concatenate([s[s<Lf-rc],Lf-rc+rc*np.sin(np.linspace(0,1,9)*np.pi/2*.985)]);C=np.stack([np.interp(x_,s,C[:,k]) for k in range(3)],1);w0=W+.16
hw=np.where(x_>Lf-rc,w0-rc+np.sqrt(np.maximum(rc**2-(x_-(Lf-rc))**2,0)),w0)
T,B,N=frames(C,nz(C-V(0,0,0)));f=np.array([-1,-.985,-.95,-.88,-.74,-.5,-.2,.2,.5,.74,.88,.95,.985,1]);G=[];rim=[]
th=.15
for i in range(len(C)):
    front=sm((x_[i]-Lf*.45)/(Lf*.3));bow=.13*front*(1-f**2)-.10*front*np.abs(f)**4;up=np.array([C[i]+V(1,0,0)*hw[i]*a+N[i]*(b+th*(1-abs(a)**14*.5)) for a,b in zip(f,bow)]);dn=np.array([C[i]+V(1,0,0)*hw[i]*a*.995+N[i]*(b-th*(1-abs(a)**14*.5)) for a,b in zip(f[::-1],bow[::-1])]);G.append(np.vstack([up,dn,up[:1]]))
    u=x_[i]-(Lf-rc);xx=hw[i]*np.abs(f);dd=np.where((u>0)&(xx>w0-rc),rc-np.hypot(np.maximum(xx-(w0-rc),0),max(u,0)),np.minimum(w0-xx,Lf-x_[i]));rim.append(np.r_[np.maximum(dd,0),np.full(len(f),9.),max(dd[0],0)])
G=np.array(G);G=np.concatenate([np.repeat(G[:1].mean(1,keepdims=True),G.shape[1],1),G,np.repeat(G[-1:].mean(1,keepdims=True),G.shape[1],1)]);rim=np.array(rim);rim=np.vstack([rim[:1],rim,rim[-1:]])
def p_flap(t,c,h,r):
    q=t.X-V(0,-D-.7,1.05);ring_=np.exp(-((np.hypot(q[...,0],q[...,2])-.55)/.16)**2)*(q[...,1]<1);c,h=thread(c,h,np.where(t.rim<1.2,t.rim,9),np.hypot(t.X[...,0]*.4,0)+t.X[...,2]+t.X[...,0],.34);c=lay(c,(30,31,36),.45*ring_)
    e=np.exp(-(t.rim/.10)**2);b=field(t.X,.5,t.seed+8);return lay(c,(110,112,119),.40*e*(.3+.7*sm((b+.4)/1.2))),h-.02*ring_,r
p.add('flap',G,'bagskin',paint=p_flap,maps=dict(rim=rim),density=1.05)
# press stud: a low black dome on a flat ring
yf=G[1:-1,6:8][np.argmin(np.abs(C[:,2]-1.05)+(C[:,1]>0)*9)].mean(0)[1];k=np.linspace(0,2*np.pi,17);S=np.array([[(r*np.cos(a),yf-y,1.05+r*np.sin(a)) for a in k] for r,y in((0,-.05),(.44,-.05),(.44,.05),(.40,.085),(.32,.08),(.30,.12),(.25,.19),(.14,.235),(0,.25))])
p.add('stud',S,'silver',density=1.5,base=(92,95,102))
# strap: flat, folded at each side into a wider tab that is sewn to the sunken strip
def strapline(sx):return line([(sx*(W+.02),0,1.7),(sx*(W+.17),0,3.4),(sx*(W+.24),0,5.0),(sx*(W+.22),0,6.0),(sx*(W+.16),0,6.9)],.35)
def tabpaint(t,c,h,r):
    z=t.X[...,2];c,h=thread(c,h,np.abs(z-2.1),t.X[...,1],0.,);c,h=thread(c,h,np.abs(z-4.55),t.X[...,1],0.);b=np.exp(-((z-4.95)/.12)**2);return lay(c,(28,29,34),.4*b),h,r
for sx in(1,-1):
    Q=strapline(sx);z=Q[:,2];w=np.interp(z,[1.7,4.6,5.6,13],[1.30,1.30,.88,.84]);T,B,N=frames(Q,np.broadcast_to(V(sx,0,0),Q.shape));tt=.13;pr=[(-1,.2),(-.94,1),(0,1.1),(.94,1),(1,.2),(1,-.2),(.94,-1),(0,-1),(-.94,-1),(-1,-.2),(-1,.2)];g=np.array([Q[i]+np.array([B[i]*a*w[i]+N[i]*b*tt for a,b in pr]) for i in range(len(Q))]);g=np.concatenate([np.repeat(Q[:1,None],len(pr),1),g,np.repeat(Q[-1:,None],len(pr),1)]);p.add('strap'+'lr'[sx<0],g,'bagskin',paint=tabpaint)
if __name__=='__main__':p.save(sys.argv[1],reach=1.1)
