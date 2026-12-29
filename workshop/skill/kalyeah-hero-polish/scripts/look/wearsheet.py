"""Clothes on their own sheet: repack, paint, normal map, moving folds carried over, new material group 'wear'.
python3 wearsheet.py jum|ing|nrd [size, 2048]     reads wr/HERO.json and wr/HERO_film.html, writes into the site of the hero"""
import sys,time
from wearlib import *
from PIL import Image,ImageDraw
from kidtraps import enc
h=sys.argv[1];R=int(sys.argv[2]) if len(sys.argv)>2 else 2048
F=dict(nrd='narda',jum='jumong',ing='inggo')[h];SITE=f'../new_{h}/site/';PARTS=dict(nrd=['shirt','skirt'],jum=['tank','shorts'],ing=['tank','shorts','pocket'])[h];W,H={'nrd':(R*2,R)}.get(h,(R,R));t0=time.time()
J,v,nn,T,sr,p=load(f'wr/{h}.json');n=len(v);uv0=np.frombuffer(base64.b64decode(J['uv']),np.float32).reshape(-1,2).copy();T=T.reshape(-1,3);on=np.isin(p,PARTS);isw=on[T].all(1);isw[J['grp'][0][1]//3:]=False;t=T[isw]
# ---- sheet: every island at the same number of dots per cm
uv=uv0.copy();IS=islands(t,n);size=[];sc=[]
for k in IS:
    q=t[k];a3=np.linalg.norm(np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]),axis=1).sum();e1,e2=uv0[q[:,1]]-uv0[q[:,0]],uv0[q[:,2]]-uv0[q[:,0]];a2=abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum();s=np.sqrt(a3/a2)*(.86 if p[q[0,0]]=='skirt' else 1);b=uv0[q];sc.append((s,b.min((0,1))));size.append(tuple((b.max((0,1))-b.min((0,1)))*s))
gut=max(4,R//256);k_,at=pack(size,W,H,gut)
for i,k in enumerate(IS):
    q=np.unique(t[k]);u=(uv0[q]-sc[i][1])*sc[i][0]*k_;x,y,r=at[i]
    if r:u=np.c_[size[i][1]*k_-u[:,1],u[:,0]]
    uv[q]=np.c_[(x+gut+u[:,0])/W,1-(y+gut+u[:,1])/H] if False else np.c_[(x+gut+u[:,0])/W,(y+gut+u[:,1])/H]
print(h,'islands',len(IS),'dots per cm %.1f'%k_)
I,B,core=raster(uv,t,W,H,pad=gut-1);M=I>=0;tt=t[I[M]];isl=np.zeros(len(t),int);[isl.__setitem__(k,len(k)) for k in IS];isl=isl[I[M]];iid=np.zeros(len(t),int);[iid.__setitem__(k,i) for i,k in enumerate(IS)];iid=iid[I[M]];w=B[M].astype(np.float64);A=lambda a:np.einsum('ij,ij...->i...',w,a[tt].astype(np.float64));P=A(v);N=nz(A(nn));pt=p[tt[:,0]];K=weld(v,np.unique(p,return_inverse=True)[1].astype(float));X=np.zeros((K.max()+1,3));X[K]=v
C=np.zeros((len(P),3));Z=np.zeros(len(P));RO=np.full(len(P),.93);col=lambda *a:np.array(a,float)
def edges(part):t_=t[(p[t]==part).all(1)];return t_,[X[l] for l in loops(t_,v,K)]
def lay(c,k,q,a):q=np.broadcast_to(q,c[k].shape);return q
class G:
    """one piece of cloth: color, height, and the hand of the tailor"""
    def __init__(s,part,base,seed):s.m=np.where(pt==part)[0];s.p=P[s.m];s.n=N[s.m];s.c=np.tile(col(*base),(len(s.m),1));s.h=np.zeros(len(s.m));s.t,s.L=edges(part);s.seed=seed;s.ro=np.full(len(s.m),.93)
    def mix(s,q,a):a=np.asarray(a)[:,None];s.c=s.c*(1-a)+np.broadcast_to(np.asarray(q,float),s.c.shape)*a
    def mul(s,q,a):a=np.asarray(a)[:,None];s.c=s.c*(1+a*(np.asarray(q,float)-1))
    def tones(s,cool=(.962,.968,.985),warm=(1.035,1.025,1.01),size=13):        # three close tones in broad soft fields, a little darker to the hem
        f=noise(s.p*[1,1,.8],size,s.seed);s.mul(cool,sm((-f-.05)/.45));s.mul(warm,sm((f-.10)/.45));z=s.p[:,2];s.mul((.955,.955,.97),1-sm((z-z.min())/(np.ptp(z)*.7)))
    def weave(s,size=.16,a=.004,tone=.012):u=np.arctan2(s.p[:,0],-s.p[:,1]-0.)*14;k=np.sin(u*2*np.pi/size/2)*np.sin(s.p[:,2]*2*np.pi/size/2);s.h+=a*k;s.c*=(1+tone*k)[:,None]
    def fold(s,a,b,w=1.,am=.14,bend=0.,start=.10,sharp=2.2,both=False):
        """a fold with a cause: starts at a (what pulls or presses) and dies toward b. One bank is short and crisp, the other long and soft"""
        a,b=np.asarray(a,float),np.asarray(b,float);b=b+(b-a)*.18;s.k=getattr(s,'k',0)+1;r_=np.random.default_rng(s.seed*97+s.k);j_=r_.normal(size=3)*[.7,.3,.9];a=a+j_*.5;b=b+j_*1.3+(b-a)*r_.uniform(-.22,.12);w=w*r_.uniform(.85,1.2);am=am*r_.uniform(.65,1.15);d=b-a;L=np.linalg.norm(d);d/=L;j=np.where((np.abs(s.p-(a+b)/2)<L/2+4).all(1))[0]
        if not len(j):return
        q=s.p[j];i0=np.linalg.norm(q-(a+b)/2,axis=1).argmin();N0=s.n[j[i0]];sd=nz(np.cross(N0,d));u=(q-a)@d/L;x=(q-a)@sd-bend*np.sin(np.pi*np.clip(u,0,1));k=(s.n[j]@N0>.15)&(abs((q-a)@N0)<9);W_=w*(.9+.9*np.clip(u,0,1));pr=np.where(x>0,np.exp(-(x/W_)**2*sharp),np.exp(-(x/W_)**2*.55));ta=(sm(np.clip(u,0,1)/.5)*sm((1-u)/.5) if both else sm((u+.10)/(start+.12))*sm((1-u)/1.05)**.8);va=np.exp(-((x-W_*1.05)/(W_*.55))**2);s.h[j]+=1.75*am*k*ta*(pr-.45*va);
    def band(s,d,wd,q=None,rib=None,t=None,up=.05,line=.72):
        """a sewn band along an edge: its own height, a dark line where it ends, a thin worn light edge"""
        e=.045;i=1-sm((d-wd+e)/(2*e));
        if q is not None:s.mix(q,i)
        s.h+=up*i*sm((wd-d)/.16+.25);s.mul((line,line,line+.03),np.exp(-((d-wd-.03)/.075)**2)*.9);s.mul((.93,.93,.945),np.exp(-np.maximum(d-wd,0)/.22)*(d>wd));s.mul((1.10,1.10,1.09),(1-sm(d/.16))*.8)
        if rib is not None:r=np.sin(t*2*np.pi/rib);s.h+=.012*r*i;s.mul((.94,.94,.95),i*sm(-r))
    def stitch(s,d,t,at,q=None,dash=.42,w=.05,k=1.):
        o=np.exp(-((d-at)/w)**2)*sm((np.sin(t*2*np.pi/dash)+.45)/.4)*k;s.mul((.90,.90,.92),np.exp(-((d-at)/.13)**2)*.8*k)
        if q is None:s.mul((.70,.70,.73),o)
        else:s.mix(q,o*.85)
        s.h+=.016*o-.022*np.exp(-((d-at)/.12)**2)*k
    def pucker(s,d,t,wd,a=.012,per=1.1):s.h+=a*np.sin(t*2*np.pi/per+1.4*np.sin(t*.9))*np.exp(-((d-wd*.55)/(wd*.5))**2)
    def seam(s,d,k=1.,w=.09):g=np.exp(-(d/w)**2)*k;s.h-=.05*g;s.mul((.70,.70,.74),g*.8);s.mul((1.05,1.05,1.05),np.exp(-((np.abs(d)-.2)/.10)**2)*k*.6)
    def dist(s,L):return toline(s.p,L)
    def done(s):C[s.m]=s.c;Z[s.m]=s.h;RO[s.m]=s.ro
def way(t_,L_):
    """way over the cloth from an edge, for every vertex: a sleeve hem must not print on the shirt beside it"""
    from scipy.sparse.csgraph import dijkstra
    a=K[t_];e=np.concatenate([a[:,[0,1]],a[:,[1,2]],a[:,[2,0]]]);e=np.unique(np.sort(e,1),axis=0);g_=coo_matrix((np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1)+1e-6,(e[:,0],e[:,1])),(len(X),len(X)));s_=cKDTree(X).query(L_)[1];s_=np.unique(np.concatenate([np.where(np.linalg.norm(X-q,axis=1)<1e-6)[0] for q in L_]));d=dijkstra(g_,False,s_,min_only=True);return np.minimum(d,99.)[K]
def rope(g,z0,seed,a=.13,up=(5,9),dn=(3,6),num=11,rad=None):
    """cloth that a tight rope gathers: short folds of uneven length, up and down from the rope, none of them alike"""
    r=np.random.default_rng(seed);b=np.sort((np.arange(num)+r.uniform(-.32,.32,num))/num*2*np.pi);near=g.p[abs(g.p[:,2]-z0)<.6];an=np.arctan2(near[:,0],-near[:,1])
    if not len(near):return
    f=lambda th,z:(lambda q:q[np.abs((np.arctan2(q[:,0],-q[:,1])-th+np.pi)%(2*np.pi)-np.pi).argmin()])(g.p[abs(g.p[:,2]-z)<.6]) if (abs(g.p[:,2]-z)<.6).any() else None
    for th in b:
        for sg,ln in((1,r.uniform(*up)),(-1,r.uniform(*dn))):
            if r.random()<.18:continue
            A_,B_=f(th,z0),f(th+r.uniform(-.16,.16),z0+sg*ln)
            if A_ is None or B_ is None or np.linalg.norm(A_-B_)<1:continue
            g.fold(A_,B_,r.uniform(.55,.85),a*r.uniform(.7,1.2),r.uniform(-.3,.3),.05)
    d=g.p[:,2]-z0;g.mul((.86,.86,.89),np.exp(-(d/.9)**2)*.6)
def letters():
    src=open('../ing/painti.py').read();i=src.index('def SUPER():');s=src[i:src.index('# plain undershorts',i)].replace('Q=4;','Q=8;');q=dict(np=np,nd=nd,Image=Image,ImageDraw=ImageDraw);exec(s,q);return q['SUPER']()
def surf(g,x,z,front=True,y=None):
    """the point of the cloth at a width and a height"""
    k=np.where((g.n[:,1]<0) if front else (g.n[:,1]>0))[0];return g.p[k[((g.p[k,0]-x)**2+(g.p[k,2]-z)**2).argmin()]]
def tank(g,trim,neck,arm,hem,z_rope,seed,rib=None):
    L=g.L;nk=max(L,key=lambda l:l[:,2].min() if abs(l[:,0].mean())<4 else -1);hm=min(L,key=lambda l:l[:,2].mean());ar=[l for l in L if abs(l[:,0].mean())>6]
    g.tones();g.weave()
    for s in(1,-1):                                                                # what pulls: the armpit, the strap, the hip
        lo=min((l for l in ar if l[:,0].mean()*s>0),key=lambda l:l[:,2].min());b=lo[lo[:,2].argmin()];zb=b[2];q=lambda x,z,f=True:surf(g,s*x,z,f)
        g.fold(q(12.6,zb+.5),q(5.5,zb-10),1.25,.20,.8*s);g.fold(q(13.6,zb-2.5),q(8.4,zb-15),1.0,.15,-.6*s);g.fold(q(12.4,zb+.5,0),q(5.,zb-9,0),1.25,.18,-.7*s);g.fold(q(13.2,zb-3,0),q(8.,zb-15,0),1.0,.13,.5*s)
        g.fold(q(9.2,zb+12.),q(6.6,zb+1.5),.9,.11,.4*s);zh=hm[:,2].mean();g.fold(q(14.5,zh+1.8),q(6.,zh+5.2),1.1,.15,-.5*s);g.fold(q(14.,zh+4.2),q(9.,zh+9.),.9,.11,.4*s)
        g.fold(q(14.,zh+2.,0),q(6.,zh+5.,0),1.1,.14,.5*s)
        d=np.where((g.p[:,0]*s>8)&(g.p[:,2]<zb-1),g.p[:,1]-b[1]-.03*(zb-g.p[:,2]),9.);g.seam(d)
    rope(g,z_rope,seed)
    d,t_,_=g.dist(nk);g.band(d,neck,trim,rib,t_);g.stitch(d,t_,neck+.30);g.pucker(d,t_,neck)
    for l in ar:d,t_,_=g.dist(l);g.band(d,arm,trim);g.stitch(d,t_,arm+.26);g.pucker(d,t_,arm)
    d,t_,_=g.dist(hm);g.band(d,hem,None);g.stitch(d,t_,hem-.18);g.stitch(d,t_+.2,hem-.50)
    g.pucker(d,t_,hem+.4,.02,1.3);return ar
# ---- the clothes
if h=='jum':
    g=G('tank',(74,75,78),3);tank(g,None,1.9,1.05,2.1,87.4,5,.34);g.done()
    g=G('shorts',(114,117,123),8);g.tones(cool=(.958,.964,.98),size=11);g.weave(.2,.005,.015);hms=[l for l in g.L if l[:,2].mean()<60]
    for s in(1,-1):
        q=lambda x,z,f=True:surf(g,s*x,z,f);g.fold(q(1.5,66),q(12,60.5),1.1,.18,.6*s);g.fold(q(1.8,63.5),q(11,55.5),1.0,.15,.6*s);g.fold(q(2.,68.5),q(12,67),1.0,.13,-.5*s);g.fold(q(2.,65,0),q(11.,58,0),1.2,.16,-.6*s);g.fold(q(17.5,62),q(12,57),.9,.10)
        k=(g.p[:,0]*s>9);g.seam(np.where(k,g.p[:,1]+2.4,9.))
    g.seam(np.where((g.p[:,2]>61),g.p[:,0],9.));
    for l in hms:d,t_,_=g.dist(l);d=np.where(g.p[:,0]*l[:,0].mean()>0,d,30);g.band(d,2.2,None,up=.04);g.stitch(d,t_,1.92);g.stitch(d,t_+.2,1.60);g.pucker(d,t_,2.3,.03,1.4)
    g.done()
if h=='ing':
    TR=(226,206,207);g=G('tank',(118,25,28),4);LT,LQ=letters();v_=g.p;ar=tank(g,TR,1.1,1.,1.9,81.6,9)
    lip=(isl[g.m]<300)&(v_[:,2]>95);g.c[lip]=TR;g.h[lip]=0
    xs=v_[:,0]/10.4;ho=6.0+.8*xs**2;bz=98.9-2.3*xs**2;lx=(xs+1)/2*640+10;ly=150-(v_[:,2]-bz)/ho*140;k=nd.map_coordinates(LT,[ly*LQ,lx*LQ],order=1,mode='constant')*(abs(xs)<1.05)*(v_[:,1]<0)*(g.n[:,1]<-.05);g.mix((232,223,220),k*.95);g.h+=.03*k;g.ro=np.where(k>.5,.75,g.ro);g.done()
    # denim: calm blue, pale where it is worn, thread rows with a reason
    g=G('shorts',(43,62,91),6);t_=g.t;ho_=[l for l in loops(t_,v,K) if X[l][:,2].mean()<60];rg=rings(t_,K,np.concatenate(ho_),n);r_=14.-A(rg.astype(float))[g.m];cu=r_>=0;V=g.p;z=V[:,2];s_=np.sign(V[:,0]);al=np.arctan2((V[:,0]-11.8*s_)*s_,-(V[:,1]+1.2));ST=(134,157,188);PAL=np.array([78,94,117.])
    g.tones(cool=(.90,.92,.96),warm=(1.10,1.08,1.05),size=10);tw=np.sin((al*9.5+z)*2*np.pi/.24);g.c*=(1+.03*tw)[:,None];g.h+=.004*tw
    g.mix((82,102,131),np.exp(-(al/.75)**2)*np.exp(-((z-60)/6.)**2)*.34*~cu)                          # the thigh rubs pale
    f=noise(V,9,21);g.mix(PAL,cu*1.);g.c=np.where(cu[:,None],g.c*(1+.05*sm(f/.5)-.06*sm(-f/.5)-.035*tw)[:,None],g.c)
    for s in(1,-1):
        q=lambda x,zz,fr=True:surf(g,s*x,zz,fr);g.fold(q(2.,66),q(12.5,63.5),1.3,.24,.6*s);g.fold(q(2.2,63.8),q(12,58.8),1.1,.19,.5*s);g.fold(q(2.4,69),q(12.5,69.5),1.1,.17,-.4*s);g.fold(q(2.2,64.,0),q(12.,59.5,0),1.2,.20,-.5*s)
    ld=lambda d,on,t_,k=.9:g.stitch(np.where(on,d,9.),t_,0.,ST,.60,.075,k)
    bk,ft=V[:,1]>1,V[:,1]<-2;XX=V[:,0];sd=(abs(al)-np.pi/2)*9;q=(~cu)&(al>0);g.seam(np.where(q,sd,9.));ld(sd-.45,q,z)
    cz=cu&(r_>=4);sa=(abs(al)-np.pi/2)*9.8;g.h+=.07*np.exp(-(np.maximum(abs(sa)-.42,0)/.10)**2)*cz
    for q_ in(-.52,.52):g.mul((.75,.75,.78),np.exp(-((sa-q_)/.07)**2)*cz)
    ld(sa-.26,cz,z,.6);ld(sa+.26,cz,z,.6);o1=cu&(r_>=9);HT=54.6+(abs(XX)-3.7)/16.2*2.6;hm=HT-z;ld(hm-.62,o1,al*9.8);ld(hm-.95,o1,al*9.8);g.mul((.80,.80,.83),np.exp(-((hm-1.25)/.09)**2)*o1)
    g.mul((.50,.52,.58),np.exp(-((r_-9.2)/.6)**2)*(r_>7.9));g.mul((1.13,1.12,1.10),np.exp(-((r_-7.4)/.55)**2)*cu);g.mul((1.13,1.12,1.10),np.exp(-((r_-11.2)/.6)**2)*cu);g.mul((.66,.67,.72),np.exp(-((r_-.0)/.5)**2)*(r_<0.4))
    q=bk&(z>60)&~cu;g.seam(np.where(q,XX,9.));ld(XX-.42,q,z);q=ft&(z>61)&~cu;g.seam(np.where(q,XX,9.));fx=np.interp(z,[64.8,65.6,67.2,69],[.2,1.35,2.,2.1]);q=ft&(z>64.8)&~cu;ld(XX-fx,q,z);ld(XX-fx+.38,q,z)
    q=ft&(z>66.5)&~cu;d=abs(XX)-np.interp(z,[66.5,69,72,75],[15.2,13.4,11.6,10.4]);g.seam(np.where(q,d,9.));ld(d+.45,q,z)
    PK=np.load('../ing/pocket.npz');s2=np.interp(abs(XX),PK['g'],PK['s']);q=bk&~cu;yo=np.where(q,z-(73.4+s2*.16),9.);g.h+=.05*sm((yo+.05)/.12)*(yo<8);g.seam(yo,1.,.08);ld(yo-.28,q,s2,.8);ld(yo-.62,q,s2,.8)
    PO=np.array([(-4.6,0),(4.6,0),(4.2,7.6),(0,9.6),(-4.2,7.6)])
    def ins(P2):
        D1=np.full(len(P2),1e9);T1=np.zeros(len(P2));E1=np.zeros(len(P2),int);i=np.ones(len(P2),bool)
        for e,(a_,b_) in enumerate(zip(PO,np.roll(PO,-1,0))):d_=b_-a_;L_=np.linalg.norm(d_);d_/=L_;u=np.clip((P2-a_)@d_,0,L_);dd=np.linalg.norm(P2-a_-u[:,None]*d_,axis=1);k=dd<D1;D1=np.where(k,dd,D1);T1=np.where(k,u,T1);E1=np.where(k,e,E1);i&=((P2-a_)[:,0]*d_[1]-(P2-a_)[:,1]*d_[0])<0
        return np.where(i,D1,-D1),T1,E1
    ta=np.radians(5.);du,dz=s2-8.,z-71.7;sg,_,_=ins(np.c_[du*np.cos(ta)+dz*np.sin(ta),du*np.sin(ta)-dz*np.cos(ta)]);g.mul((.62,.63,.68),np.exp(-np.maximum(-sg-.05,0)/.30)*(sg>-2)*q);g.done()
    g=G('pocket',(45,64,94),7);tx=np.zeros((n,2));m_=p=='pocket';b0=sr[m_].min();tx[m_]=PK['tex'][sr[m_]-b0];ou=np.zeros(n);ou[m_]=((sr[m_]-b0)%int(PK['one']))>=int(PK['outer']);pu,pw=A(tx)[g.m].T;inn=ou[tt[g.m]].any(1);sg,T1,E1=ins(np.c_[pu,pw]);sd=(E1>0)&~inn;tw=np.sin((pu+pw)*2*np.pi/.24);g.c*=(1+.03*tw)[:,None];g.h+=.004*tw
    g.mix((84,105,134),np.exp(-((pu/2.9)**2+((pw-4.8)/3.)**2))*.30);g.mix((122,142,170),np.exp(-((sg+.02)/.11)**2)*.5);g.h+=.026*np.sin(T1*2*np.pi/.95+1.3*np.sin(T1*1.7))*np.exp(-((sg-.42)/.30)**2)*sd;ld=lambda d,on,t_,k=.9:g.stitch(np.where(on,d,9.),t_,0.,ST,.60,.075,k);ld(sg-.24,sd,T1);ld(sg-.64,sd,T1);q=(sg>.1)&~inn;ld(pw-1.08,q,pu);g.mul((.74,.74,.78),np.exp(-((pw-1.32)/.10)**2)*q)
    for q_ in(-1,1):k=sm((.60-abs(pw-.68))/.08)*sm((.12-abs(pu-q_*4.10))/.06)*~inn;g.mix(ST,k*.85);g.h+=.05*k
    g.c=np.where(inn[:,None],PAL*np.clip(.62+pw*.10+.4,.28,.8)[:,None],g.c);g.done()
if h=='nrd':
    g=G('shirt',(213,210,204),2);nk=max((l for l in g.L if abs(l[:,0].mean())<4),key=lambda l:l[:,2].mean());hm=min(g.L,key=lambda l:l[:,2].mean());sl=[l for l in g.L if abs(l[:,0].mean())>10]
    g.tones(cool=(.955,.96,.985),warm=(1.018,1.012,1.0),size=12);g.weave(.14,.003,.006)
    for s in(1,-1):
        q=lambda x,z,f=True:surf(g,s*x,z,f);g.fold(q(12.2,98),q(4.5,88.5),1.3,.20,.8*s);g.fold(q(12.6,95.5),q(8.,85.),1.,.15,-.5*s);g.fold(q(12.4,98,0),q(4.8,88,0),1.3,.20,-.8*s);g.fold(q(12.6,95.,0),q(8.,85.,0),1.,.14,.5*s)
        g.fold(q(12.8,99.),q(17.5,105.5),1.,.15,.3*s);g.fold(q(13.2,98.8,0),q(17.8,105.,0),1.,.14,-.3*s);g.fold(q(14.5,110),q(20.5,100.5),.9,.09,.5*s)
    rope(g,82.4,3,.12,(4,8),(2,4),12)
    d,t_,_=g.dist(nk);g.band(d,1.7,None,.34,t_);g.stitch(d,t_,2.05);g.pucker(d,t_,1.8)
    for l in[hm]+sl:
        d,t_,_=g.dist(l)
        if l is not hm:d=np.where(A(way(g.t,l))[g.m]<4.5,d,30)
        g.band(d,2.1,None,up=.03,line=.82);g.stitch(d,t_,1.86);g.stitch(d,t_+.2,1.52);g.pucker(d,t_,2.2,.022,1.3)
    g.done()
    # plaid woven from the threads: columns and length of the cloth itself
    g=G('skirt',(84,106,62),5);m_=p=='skirt';top=max(loops(g.t,v,K),key=lambda l:X[l][:,2].mean());ro=rings(g.t,K,top,n);cs=np.zeros((n,2));LL=np.zeros(n);RD=np.zeros(n);last=X[top].mean(0);tot=0.;rows=[]
    for k in range(ro[m_].max()+1):
        ids=np.unique(K[m_&(ro==k)]);q=X[ids];ce=q.mean(0);an=np.arctan2(q[:,0]-ce[0],-(q[:,1]-ce[1]));o=np.argsort(an);j0=np.abs(an[o]).argmin();a_=(np.arange(len(o))-j0)/len(o)*2*np.pi;r=np.hypot(q[o,0]-ce[0],q[o,1]-ce[1]);rs=nd.gaussian_filter1d(r,3.2,mode='wrap');rows.append(q[o]);
        if k:tot+=np.linalg.norm(np.roll(rows[-1],-0,0)-rows[-2],axis=1).mean() if len(rows[-1])==len(rows[-2]) else 0
        for i_,a1,rd in zip(ids[o],a_,r-rs):j=np.where((K==i_)&m_)[0];cs[j]=[np.cos(a1),np.sin(a1)];LL[j]=tot;RD[j]=rd
    q=A(cs)[g.m];y=A(LL)[g.m];rd=A(RD)[g.m];a=(np.arctan2(q[:,1],q[:,0])/(2*np.pi))%1;per=np.interp(y,[0,58],[62,150]);NX=11;PY=10.2;wob=.006*np.sin(y*.5+a*2*np.pi*6);u=(a*NX+wob)%1;vv=(y/PY+.18+.006*np.sin(a*2*np.pi*11))%1;e_=lambda x:sm;ew=.07*NX/per;ev=np.full(len(y),.07/PY);st=lambda a_,b_,x:sm((x-a_)/np.maximum(b_-a_,1e-9));band=lambda x,c,hw,e:1-st(hw-e,hw+e,abs((x-c+.5)%1-.5))
    def sett(x,e):
        k=np.tile(col(84,106,62),(len(x),1));mx=lambda k,q,a_:k*(1-a_[:,None])+col(*q)*a_[:,None]
        for q_,c_,hw,am in(((103,125,76),.76,.115,1),((56,75,50),.24,.165,1),((47,62,47),.24,.035,1),((146,158,102),.52,.017,1),((146,158,102),.585,.011,.75),((56,75,50),.95,.020,1)):k=mx(k,q_,band(x,c_,hw,e)*am)
        return k
    XX,YY=sett(u,ew),sett(vv,ev);c=.5*XX+.5*YY;tw=np.sin((a*per+y)*2*np.pi/.36);c=c+(XX-YY)*(.10*tw)[:,None];c=c*.86+c.mean(1)[:,None]*col(1.02,1.,.92)*.14;g.c=c;g.tones(cool=(.93,.95,.99),warm=(1.06,1.05,1.02),size=16);g.h+=.004*tw
    g.mul((.74,.80,.86),sm((-rd-.05)/.8)*.75);g.mul((1.09,1.08,1.05),sm((rd-.05)/.8)*.7);tot=y.max();d=y.max()-y;low=min(loops(g.t,v,K),key=lambda l:X[l][:,2].mean());d,t_,_=g.dist(X[low]);g.band(d,2.0,None,up=.05,line=.68);g.stitch(d,t_,1.72,(150,166,98),.6,.06);g.mul((.72,.76,.84),(1-sm(y/7))*.5);g.pucker(d,t_,2.1,.025,1.5);g.done()
print('painted %.0f s'%(time.time()-t0))
# ---- height to light directions, a soft shade where the cloth goes in, a light ridge where it comes out
full=lambda a,f=0.:(lambda o:(o.__setitem__(M,a),o)[1])(np.full((H,W)+a.shape[1:],f,np.float64))
ms_=M.astype(float);sg=.75*k_
def blur(a,s):return nd.gaussian_filter(a*ms_,s)/np.maximum(nd.gaussian_filter(ms_,s),1e-3)
Zi=full(Z);far=blur(Zi,sg);nr_=blur(Zi,k_*.12);kv=(nr_-far)[M];C*=(1-.27*sm(-kv/.13)[:,None]*np.array([1.,.96,.86])+.07*sm(kv/.14)[:,None]);PX=full(P)
def grad(a,ax):
    f,b=np.roll(a,-1,ax),np.roll(a,1,ax);mf,mb=np.roll(M,-1,ax)&M,np.roll(M,1,ax)&M;sh=(...,None) if a.ndim==3 else (...,);return np.where(mf[sh],f-a,0)+np.where(mb[sh],a-b,0),np.maximum(mf.astype(int)+mb,1)
out=[]
for ax in(1,0):gz,c1=grad(Zi,ax);gp,_=grad(PX,ax);out.append(np.clip(gz/np.maximum(np.linalg.norm(gp,axis=-1),1e-4),-1.2,1.2))
nm=nz(np.stack([-out[0],out[1],np.ones((H,W))],-1));nm[~M]=[0,0,1]
def fill(a,q):d,(iy,ix)=nd.distance_transform_edt(~M,return_indices=True);o=a[iy,ix];return o
im=lambda a:Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8));c=fill(full(C),0);im(c).save(SITE+'wear_c.png');im(fill(nm,0)*127.5+127.5).save(SITE+'wear_n.png');im(np.repeat(fill(full(RO),0)[...,None],3,-1)*255).resize((W//4,H//4)).save(SITE+'wear_r.png')
# ---- folds of the moves: the same maps, moved over to the new sheet
uo=np.einsum('ij,ijk->ik',w,uv0[tt])
for k in(0,1,2):
    a=np.asarray(Image.open(SITE+f'w{k}.png').convert('RGB')).astype(float);S0=a.shape[0];o=np.stack([nd.map_coordinates(a[...,q],[(1-uo[:,1])*S0-.5,uo[:,0]*S0-.5],order=1,mode='nearest') for q in range(3)],-1);im(fill(full(o,127.),0)).resize((W//2,H//2),1).save(SITE+f'wear_w{k}.png')
# ---- the hero file and the page
b0,b1=J['grp'][0][:2];nbt=b1//3;keep=~isw;rest=T[keep];T2=np.concatenate([rest,t]);cut=int(isw.sum())*3;assert isw[:nbt].sum()==isw.sum();J['grp']=[[0,b1-cut,'body']]+[[a-cut,c_,q] for a,c_,q in J['grp'][1:]]+[[len(rest)*3,cut,'wear']]
raw=base64.b64decode(json.load(open(f'wr/{h}.json'))['T']);ty=np.uint16 if len(raw)==T.size*2 else np.uint32;J['T']=base64.b64encode(T2.astype(ty).tobytes()).decode();J['uv']=base64.b64encode(uv.astype(np.float32).tobytes()).decode();json.dump(J,open(SITE+F+'.json','w'),separators=(',',':'))
s=open(f'wr/{h}_film.html').read();a=s.index('const FU={');e=s.index('}};',a)+3 if '}};' in s[a:a+400] else s.index(';',a)+1
sh=',vertexColors:!!N.shade' if h=='nrd' else ''
s=s[:e]+"{const wT=await Promise.all(['wear_c','wear_n','wear_r','wear_w0','wear_w1','wear_w2'].map((n,i)=>tx(n+'.png',i?0:1)));for(const t of wT)t.anisotropy=8;const wm=mt(wT[0],{normalMap:wT[1],roughnessMap:wT[2],roughness:1"+sh+"});wm.fold=wT.slice(3);ms.push(wm)}"+s[e:]
g_='window.foldsOn=()=>{if(window.lF)';assert s.count(g_)==1;s=s.replace(g_,"{const W=ms[ms.length-1],b0=ms[0].onBeforeCompile;if(b0&&W.fold)W.onBeforeCompile=(q,r)=>{b0.call(W,q,r);['wA','wB','wC'].forEach((k,i)=>q.uniforms[k]={value:W.fold[i]});if(q.fragmentShader.includes('*=vIns;'))q.fragmentShader=q.fragmentShader.replace('diffuseColor.rgb*=vIns;','diffuseColor.rgb*=mix(vec3(.74,.66,.60),vec3(.97,.95,.93),smoothstep(.15,.95,vIns));')}}"+g_)
open(SITE+'film.html','w').write(s);print('done %.0f s'%(time.time()-t0))
