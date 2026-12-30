"""Jopay's creature bag with the prop kit: a soft round cube, one net from the throat over the lips and the face to the back, wool as single overlapping locks,
every lock a clean closed piece. Own space cm: middle 0, face -y, z up, +x away from her, the -x side is pressed flat by her hip. python3 bagk.py OUT"""
import sys,glob,os;sys.path.insert(0,'/home/user/characters4kalyeah/workshop/skill/kalyeah-prop-craft/scripts')
from propkit import *
A_,AI,B_,C_,PW=11.0,9.4,11.2,10.9,2.7;rng=np.random.default_rng(5);O=V(0,0,0)
def wid(d):return np.where(d[...,0]<0,AI,A_)
def surf(d):
    d=np.asarray(d,float);r=(np.abs(d[...,0]/wid(d))**PW+np.abs(d[...,1]/B_)**PW+np.abs(d[...,2]/C_)**PW)**(-1/PW);p=d*r[...,None];u=nz(p)
    chin=np.exp(-((p[...,0]/7.5)**2)**1.3-((p[...,2]+8.6)/2.5)**2)*sm((-p[...,1]-3)/6);chk=np.exp(-((np.abs(p[...,0])-8.2)/2.3)**2-((p[...,2]+4.2)/3.8)**2)*sm((-p[...,1]-3)/6);bro=np.exp(-((p[...,2]-7.4)/2.4)**2)*sm((-p[...,1]-5)/5)
    return p+u*(1.9*chin+.9*chk+.5*bro)[...,None]
def nrm(p,e=.02):
    u=nz(p);a=nz(np.cross(u,V(.31,.2,.93)));b=np.cross(u,a);return nz(np.cross(surf(nz(u+a*e))-surf(u),surf(nz(u+b*e))-surf(u)))*1.
def nout(p):n=nrm(p);return n*np.sign((n*p).sum(-1,keepdims=True))
# ---- one net: throat, mouth, lips, face, sides, back
MW,MT,MB=6.7,2.9,-6.3;MZ=(MT+MB)/2;MHH=(MT-MB)/2      # mouth: 13.8 wide, 10.3 tall, a rounded box, a little wider below
NC=48;an=np.linspace(0,2*np.pi,NC+1)
def lipline(k=0.):
    e=2/3.6;c,s=np.cos(an),np.sin(an);x=np.sign(c)*np.abs(c)**e*(MW+k);z=np.sign(s)*np.abs(s)**e*(MHH+k);x=x*(1-.055*z/MHH);z=z+np.where(s>0,-.030*x*x*0+.012*(x*x-20)*-1*(s>0),0);return x,z+MZ
def onface(x,z):      # the place on the front with this x and z
    y=np.full(x.shape,-9.);
    for _ in range(30):p=surf(nz(np.stack([x,y,z],-1)));y=y*(np.linalg.norm(p,axis=-1)/np.linalg.norm(np.stack([x,y,z],-1),axis=-1))**1.6;y=np.clip(y,-16,-3)
    return np.stack([x,y,z],-1)
def body():
    R=[];x,z=lipline(.0);L=onface(x,z);x2,z2=lipline(.85);L2=onface(x2,z2);back=V(0,1.8,MZ+.2);R.append(np.repeat(back[None],NC+1,0));tags=[0.]
    for t,sc,y in((1,.45,1.5),(2,.80,.4),(3,.95,-2.2),(4,.985,-5.2),(5,.995,-8.)):Q=L.copy();Q[:,0]*=sc;Q[:,2]=MZ+(Q[:,2]-MZ)*sc;Q[:,1]=np.maximum(y,L[:,1]+1.6) if t<5 else L[:,1]+1.7;R.append(Q);tags.append(float(t))
    for f,o in((0,.75),(.12,.15),(.38,-.38),(.72,-.36),(1.,-.02)):R.append(L*(1-f)+L2*f+np.c_[0*an,np.full(NC+1,o),0*an]);tags.append(6+f)
    # over the face and round to the back: directions turn from the lip to the pole behind
    d0=nz(L2);ph0=np.arccos(-d0[:,1]);w=nz(np.c_[d0[:,0],0*an,d0[:,2]-0]);
    for k,t in enumerate((.05,.11,.18,.26,.35,.45,.56,.67,.78,.88,.95)):
        ph=ph0*(1-t)+np.pi*t;e=np.stack([np.cos(an),0*an,np.sin(an)],1);g=nz(w*(1-sm(t*2.2))+e*sm(t*2.2));R.append(surf(np.stack([g[:,0]*np.sin(ph),-np.cos(ph),g[:,2]*np.sin(ph)],1)));tags.append(8+t)
    R.append(np.repeat(surf(V(0,1.,0))[None],NC+1,0));tags.append(9.);G=np.array(R);G[:,-1]=G[:,0];return G,np.repeat(np.array(tags)[:,None],NC+1,1)
FURL,FURM,FURS,FURD=V(250,250,254),V(240,240,251),V(212,209,240),V(112,104,168)
def paint_body(t,c,h,r):
    k=t.tag;X=t.X;c=coat(X);fc=sm((9.6-k)/.0001)*0+sm((-X[...,1]-6.5)/2.5)*(k>7);sh=sm((-X[...,2]-5.5)/6)
    f=np.zeros(t.shape+(3,))+V(248,248,253);f=lay(f,(222,219,244),.60*sh);f=lay(f,(232,230,248),.5*sm((np.abs(X[...,0])-6.5)/3));a=field(X,2.2,31);f*=(1+.012*a)[...,None];c=lay(c,f,fc)
    lip=np.exp(-((k-6.75)/.42)**2)*(k>=5.9);c=lay(c,(250,240,247),.75*lip)
    m=sm((6.30-k)/.22);d=np.clip((k)/6.,0,1);ro=np.zeros(t.shape+(3,))+V(238,98,108);ro=lay(ro,(201,54,70),sm((5.6-k)/2.4));ro=lay(ro,(168,38,56),.75*sm((3.2-k)/2.));up=sm((X[...,2]-MZ)/5);ro=lay(ro,(160,36,56),.45*up*sm((5.9-k)/1.))
    q=np.sqrt((X[...,0]/3.5)**2+((X[...,2]+.3)/2.35)**2);th=sm((1.0-q)/.10)*(k<3.2);ro=lay(ro,(122,24,44),.92*th);uv=sm((1-np.sqrt((X[...,0]/.72)**2+((X[...,2]-1.4)/1.4)**2))/.16)*(k<3.2);ro=lay(ro,(214,72,86),uv);c=lay(c,ro,m);return c,h*0,np.where(k<6.3,120,215.)
TIER=lambda z:np.clip((4.-z)/13.,0,1)
def coat(X):
    """the quiet coat under the locks: lighter above, violet below"""
    k=sm(TIER(X[...,2]))[...,None];return FURM*(1-k)+(FURS*1.04)*k
LEG=[(-5.6,-6.0),(6.4,-6.0),(-5.6,6.2),(6.4,6.2)]
def build(out,size=2048):
    p=Prop(seed=9,size=size,over=1,angle=70);p.least=16;G,tag=body();p.add('body',G,'cotton',paint=paint_body,maps=dict(tag=tag),density=1.25)
    # tongue: a wide pad with a groove, teeth: two short round pegs, eyes: ink
    u=np.linspace(0,1,13);w=np.linspace(0,2*np.pi,29);T=[]
    for s in u:
        y=1.0-9.0*s;hw=5.2*np.sin(np.pi*np.clip(s*.80+.20,0,1))**.45*(1 if s<1 else .0)+.0;hh=2.5*(np.sin(np.pi*np.clip(s*.74+.26,0,1))**.5 if s<1 else 0);x=np.cos(w)*hw;z=np.sin(w)*hh;z=z-.9*np.clip(np.sin(w),0,1)*np.exp(-(x/1.5)**2)*(1 if 0<s<1 else 0);T.append(np.c_[x,np.full(29,y),-5.2+z*np.where(z>0,1.,.55)+.6*np.sin(np.pi*s)*.6])
    T=np.array(T);T=np.concatenate([np.repeat(T[:1].mean(1,keepdims=True),29,1),T]);w=np.linspace(0,2*np.pi,21);
    def ptg(t,c,h,r):X=t.X;c=np.zeros(t.shape+(3,))+V(247,132,96);c=lay(c,(226,84,80),.8*sm((X[...,1]+6)/6));c=lay(c,(255,174,132),.6*sm((X[...,2]+4.2)/1.6)*sm((-X[...,1]-3)/4));c=lay(c,(214,82,74),.65*np.exp(-(X[...,0]/.45)**2)*sm((X[...,1]+9.6)/2)*(X[...,2]>-5));return c,h*0,95+0*r
    p.add('tongue',T,'cotton',paint=ptg)
    for x in(-4.75,4.75):
        b=onface(np.array([x]),np.array([-5.6]))[0]+V(0,1.45,0);C=np.array([b+V(0,.15,-1.0),b+V(0,.05,0.),b+V(0,.0,.9),b+V(0,.05,1.6),b+V(0,.15,2.0)]);R=ring(12,1.02,.78,2.3)
        def ptt(t,c,h,r):c=np.zeros(t.shape+(3,))+V(255,240,214);c=lay(c,(240,196,162),.7*sm((-4.9-t.X[...,2])/1.6));return c,h*0,70+0*r
        p.add(f'tooth{x>0}',sweep(line(C,.55),R,scale=np.interp(np.linspace(0,1,len(line(C,.55))),[0,.55,.8,.93,1],[1,1,.88,.62,.25])),'cotton',paint=ptt)
    for x in(-4.35,4.75):
        b=onface(np.array([x]),np.array([5.35]))[0];n=nout(b);e1=nz(np.cross(V(0,0,1),n));e2=np.cross(n,e1);R=[]
        for f,o in((1.0,-.30),(1.,.05),(.88,.30),(.62,.47),(.32,.56)):R.append(b+n*o+np.outer(np.cos(w)*1.08*f,e1)+np.outer(np.sin(w)*1.55*f,e2))
        R=np.array([np.repeat((b-n*.35)[None],21,0)]+R+[np.repeat((b+n*.59)[None],21,0)])
        def pte(t,c,h,r,b=b,e1=e1,e2=e2):q=t.X-b;a,z=q@e1*np.sign(e1[0]),q@e2;c=np.zeros(t.shape+(3,))+V(20,26,50);c=lay(c,(54,82,132),.75*sm((-z-.35)/.9));c=lay(c,(252,253,255),sm((1-np.sqrt(((a+.30)/.40)**2+((z-.66)/.48)**2))/.18+.5));c=lay(c,(150,186,232),.8*sm((1-np.sqrt(((a-.38)/.20)**2+((z+.72)/.24)**2))/.3+.5));return c,h*0,55+0*r
        p.add(f'eye{x>0}',R,'cotton',paint=pte,density=1.6)
    # ears: a round thick leaf with a cup, set at the upper corners
    for s in(1,-1):
        c0=V(s*(9.0 if s>0 else 8.3),-.6,9.6);ax=nz(V(s*.62,-.12,.78));f=nz(V(s*.28,-1,-.02));f=nz(f-ax*(f@ax));sd=np.cross(ax,f);R=[];v=np.linspace(0,2*np.pi,37);sh=lambda k:np.outer(np.cos(v)*3.5*k,sd)+np.outer(np.sin(v)*3.9*k,ax)
        for k,o in((0,.85),(.35,.80),(.60,.45),(.74,-.35),(.83,-1.0),(.93,-1.28),(1.03,-1.08),(1.09,-.45),(1.07,.35),(.93,1.15),(.6,1.8),(0,2.05)):wv=1+.016*np.sin(v*5+.8)*sm((k-.8)/.2);R.append(c0+ax*2.1+sh(k)*wv[:,None]-f*o)
        def pea(t,c,h,r):i=sm((.42-t.rr)/.10);c=np.zeros(t.shape+(3,))+FURL;c=lay(c,FURM,.7*sm((t.rr-.6)/.2));q=lay(np.zeros(t.shape+(3,))+V(186,182,220),(150,144,196),sm((.26-t.rr)/.2));return lay(c,q,i),h*0,215+0*r
        p.add(f'ear{s}',np.array(R),'cotton',paint=pea)
        # horns of a very young carabao: short stubs, dark, round, two soft rings
        b=surf(nz(V(s*4.6,-5.6,10.3)));C=line([b+V(-s*.4,1.5,-1.5),b+V(-s*.05,.2,.6),b+V(s*.50,-.35,2.2),b+V(s*.80,-.45,3.4),b+V(s*.62,-.35,4.3)],.4);q=np.linspace(0,1,len(C));sc=np.interp(q,[0,.3,.6,.82,.93,1],[1.7,1.68,1.45,1.22,.98,.55])*(1+.055*np.cos(np.clip((q-.28)/.13,-.5,2.5)*2*np.pi)*(q<.62)*(q>.22))
        def pho(t,c,h,r):s_=t.rr;c=np.zeros(t.shape+(3,))+V(74,66,76);c=lay(c,(126,114,116),.75*sm((s_-.45)/.45));k=np.cos(np.clip((s_-.28)/.13,-.5,2.5)*2*np.pi)*(s_<.62)*(s_>.2);c=lay(c,(48,42,52),.5*sm(-k));c=lay(c,(150,138,138),.25*sm(k));a=streak(t.shape,t.sc,.12,1.2,77);c*=(1+.03*a)[...,None];return c,h*0,105+0*r
        p.add(f'horn{s}',sweep(C,ring(14,1.,.94),scale=sc),'cotton',paint=pho)
    # legs: short, a cloven teal hoof of two round halves
    for li,(x,y) in enumerate(LEG):
        c0=V(x,y,0);C=line([c0+V(0,0,-7.5),c0+V(0,0,-10.4),c0+V(0,-.1,-12.4),c0+V(0,-.2,-13.2)],.9);p.add(f'leg{li}',sweep(C,ring(14,2.35,2.35),scale=np.interp(np.linspace(0,1,len(C)),[0,.8,1],[1,1,.82])),'cotton',paint=lambda t,c,h,r:(np.zeros(t.shape+(3,))+FURS,h*0,r))
        for k in(-1,1):
            a=k*.92;C=line([c0+V(a*.75,.25,-12.6),c0+V(a*.95,-.10,-13.5),c0+V(a*1.05,-.42,-14.4),c0+V(a*1.05,-.5,-15.2),c0+V(a,-.45,-15.55)],.45);q=np.linspace(0,1,len(C))
            def phf(t,c,h,r):X=t.X;c=np.zeros(t.shape+(3,))+V(104,168,176);c=lay(c,(62,120,136),.7*sm((-14.4-X[...,2])/1.2));c=lay(c,(146,204,206),.4*sm((X[...,2]+13.9)/.8));return c,h*0,120+0*r
            p.add(f'hoof{li}{k}',sweep(C,ring(12,1.22,1.62,2.3),scale=np.interp(q,[0,.3,.7,.9,1],[.72,.96,1.06,.92,.60])),'cotton',paint=phf)
    p.pack();p.mesh();p.paint()
    os.makedirs(out,exist_ok=True)
    # light that the other locks take away goes into the points: page and stills multiply it
    Q,QN,qa=p.cloud(90000);T=cKDTree(Q);occ=np.zeros(len(p.p));x=p.p+p.n*.12;d,j=T.query(x,120,distance_upper_bound=3.);ok=np.isfinite(d);j=np.where(ok,j,0);dv=Q[j]-x[:,None];cs=np.where(ok,np.clip((dv*p.n[:,None]).sum(-1)/np.maximum(np.where(ok,d,9),.1)-.1,0,1),0);fr=(cs*qa/np.maximum(np.where(ok,d,9)**2,.09)*(1-np.where(ok,d,3)/3)).sum(1)/np.pi;p.shade=np.clip(1.10-1.15*fr,.40,1);p.col=V(.40,.34,.66)*(1-p.shade[:,None])+V(1,1,1)*p.shade[:,None]
    for k,a in p.im.items():Image.fromarray(a.clip(0,255).round().astype(np.uint8)).save(f'{out}/prop_{k}.png',optimize=True)
    json.dump(dict(p=enc(p.p.astype(np.float32)),n=enc(p.n.astype(np.float32)),u=enc(p.u.astype(np.float32)),i=enc(p.i.astype(np.uint32)),parts=[q['name'] for q in p.G],mats=[q['mat'] for q in p.G],own=p.own.tolist(),shade=p.shade.round(3).tolist()),open(out+'/prop.json','w'));p.check();np.savez(out+'/bag.npz',v=p.p,n=p.n,u=p.u,i=p.i,own=p.own,shade=p.shade,col=p.col);return p
if __name__=='__main__':build(sys.argv[1])
