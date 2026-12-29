"""paints the skin sheet of Oriang: face from traced lines, hands, feet, plain undershorts. Own paint only; the character sheet is a ruler. Writes site/a.png n.png r.png w0..w2.png"""
import json,numpy as np
from geo_ import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
R=2048;Z=np.load('ras_body.npz');B=np.load('body.npz');nm=[str(x) for x in B['parts']];of=dict(zip(nm,B['of']));I=Z['I'].astype(int);P=Z['part'];V=Z['pos'].astype(float);nr=Z['nr'].astype(float);ao=Z['ao'].astype(float);n=len(P);HD=np.load('head.npz',allow_pickle=True);is_=lambda *a:np.isin(P,[nm.index(x) for x in a]);sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
rng=np.random.default_rng(7);noi=lambda s,q:(lambda a:(a-a.mean())/a.std())(sum(np.sin(q@(rng.normal(size=3)/s)+rng.uniform(0,6.3)) for _ in range(9)))
D=json.load(open('site/oriang.json'));H=dict(zip(D['names'],np.array(D['H'],float)));T=Z['T'][Z['t']];w=Z['w'].astype(float);pv=lambda A:(A[T]*w).sum(1)
C=np.zeros((n,3));hh=np.zeros(n);RO=np.full(n,.60);SK=np.array([156,99,63.])
C[:]=SK*(1+.020*noi(6,V)+.006*noi(1.6,V))[:,None]
# collar bones: a soft shade under them
cb=is_('chest','head');q_=V[cb]-[0,0,-1.];X_=np.abs(q_[:,0]);zc_=np.interp(X_,[1.2,3,5.5,8,11],[114.4,114.8,116.,117.6,118.6]);m_=sm((X_-1.0)/1.2)*sm((11.5-X_)/3)*sm((-q_[:,1]-1.0)/2.);d_=q_[:,2]-zc_
C[cb]*=1+(-.08*np.exp(-((d_+.95)/.62)**2)*m_+.04*np.exp(-((d_-.15)/.5)**2)*m_)[:,None]*np.array([.8,1.,1.1])
red=np.zeros(n)
for q in 'lr':
    e=H['lowerarm_'+q];bk=nz(nz(e-H['upperarm_'+q])-nz(H['hand_'+q]-e));red+=.6*np.exp(-(np.linalg.norm(V-(e+bk*4),axis=1)/2.6)**2)*is_('arm_'+q)
# ---- hands: knuckles, folds, palms, nails
HK=D['K']['hand'];MH=json.load(open('../nrd/narda.json'));KH=__import__('pickle').load(open('parts.pkl','rb'))['KH'];KH=float(np.mean(KH)) if not isinstance(KH,dict) else 1.2
for q in 'lr':
    m=np.where(is_('arm_'+q))[0];v=V[m];nn=nr[m];Q='_'+q;M=np.array(HK['M'][q]);HN=H['hand'+Q];up=M[:,2];L=(v-HN)@M;palm=sm((-(nn@up)-.1)/.5)*sm((L[:,0]+.3)/1.2);C[m]*=1+palm[:,None]*np.array([.12,.17,.20])
    hh[m]-=.045*(np.exp(-((L[:,0]+.1)/.10)**2)+.7*np.exp(-((L[:,0]+.75)/.09)**2))*sm((-(nn@up)-.2)/.3)
    kI,kP=np.array(HK['K']['index']),np.array(HK['K']['pinky']);X=(L-kI)@nz(kP-kI)/np.linalg.norm(kP-kI);Y=L[:,0]/HK['K']['middle'][0]
    for cur in(lambda x:.80-.10*x+.10*(x-.5)**2,lambda x:.72-.42*x+.05*np.sin(3*x),lambda x:.80-1.25*np.clip(x,0,.55)**.8):g=np.exp(-((Y-cur(X))/.02)**2)*palm*((X>-.1)&(X<1.05)&(Y<.98));hh[m]-=.05*g;C[m]*=1-.10*g[:,None]
    FN=['thumb','index','middle','ring','pinky'];JJ={f:np.array(HK['J'][f]) for f in FN}
    def dist(J):
        b=np.full(len(v),1e9)
        for a_,b_ in zip(J[:-1],J[1:]):t=np.clip((L-a_)@(b_-a_)/((b_-a_)@(b_-a_)),0,1);b=np.minimum(b,np.linalg.norm(L-a_-np.outer(t,b_-a_),axis=1))
        return b
    DD=np.stack([dist(JJ[f]) for f in FN],1);own=DD.argmin(1)
    for k,f in enumerate(FN):
        J=JJ[f];fg=(own==k)&(DD[:,k]<1.78*KH/1.36);Dd=[nz(J[i+1]-J[i]) for i in range(3)];dor=np.array(HK['UP'][f][2]);nl=nn@M;sd=np.cross(Dd[2],dor);x=(L-J[2])@Dd[2];y=(L-J[2])@sd;e_=x[fg].max()
        for p_,dj,ud in((J[1],nz(Dd[0]+Dd[1]),HK['UP'][f][1]),(J[2],nz(Dd[1]+Dd[2]),HK['UP'][f][2])):
            a_=(L-p_)@dj;top=sm((nl@np.array(ud)-.1)/.5)*fg;bot=sm((-(nl@np.array(ud))-.1)/.5)*fg;red[m]+=.55*np.exp(-(a_/.55)**2)*top;hh[m]+=-.010*np.cos(a_*2*np.pi/.28)*np.exp(-(a_/.36)**2)*top-.045*np.exp(-(a_/.075)**2)*bot
        if f!='thumb':red[m]+=.4*np.exp(-(np.linalg.norm(L-J[0],axis=1)/1.3)**2)*sm((nn@up-.2)/.5)
        red[m]+=.5*sm((x/e_-.45)/.5)*fg
        hw=(.46 if f=='thumb' else .37 if f!='pinky' else .31)*KH;x0,x1=e_*.42,e_*.93;xc,hl=(x0+x1)/2,(x1-x0)/2;kk=(np.abs(y/hw)**2.6+np.abs((x-xc)/hl)**2.6)**(1/2.6);ds=(1-kk)*hw;on_=sm((nl@dor-.02)/.22)*fg;na=(sm(ds/.11+.5)*on_)[:,None];ri=np.exp(-((ds+.05)/.06)**2)*on_
        moon=sm((x0+.17-x)/.12)[:,None];fre=sm((x-(x1-.10))/.11)[:,None];ca=np.array([210,146,116.])*(1-moon*.5)+np.array([224,180,158.])*moon*.5;ca=ca*(1-fre)+np.array([228,196,176.])*fre;C[m]=C[m]*(1-na)+ca*na;red[m]*=1-na[:,0];hh[m]+=.035*na[:,0]-.05*ri*(1-na[:,0]*.5);C[m]*=(1-.16*ri*(1-na[:,0]))[:,None];RO[m]=RO[m]*(1-na[:,0])+.36*na[:,0]
# ---- face, in dots of the ruler picture: 48 dots a cm, x 656 and y 672 at (0,126)
K=48.;pj=lambda v:np.stack([656+v[...,0]*K,672-(v[...,2]-126)*K],-1);W=HD['V'];tag=np.array([str(t) for t in HD['tag']]);ht=[str(t) for t in np.load('../n43/base.npz')['htag']];row=np.array([int(t.split(',')[1]) if ',' in t else -1 for t in ht]);hm=is_('head');h0=of['head'];CJ=np.array(HD['CJ'],float);RJ=float(HD['RJ'])
at=lambda A:pv(np.r_[np.zeros(h0),A,np.zeros(len(B['V'])-h0-len(A))]);ax=np.abs(V[:,0]);fr=hm&(V[:,1]<-5);ball=at(np.char.startswith(tag,'ball')*1.)>.5
def curve(Q,k=90):Q=np.asarray(Q,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];return PchipInterpolator(t/t[-1],Q)(np.linspace(0,1,k))
def field(*Q,q=2):
    im=Image.new('L',(1344*q,1344*q),0);ImageDraw.Draw(im).polygon([(x*q,y*q) for x,y in np.concatenate([curve(a) for a in Q])],fill=1);m=np.asarray(im)>0;d=(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m))/q;return lambda p:nd.map_coordinates(d,[p[...,1]*q,p[...,0]*q],order=1,mode='nearest')
f_=np.where(fr&~ball)[0];p_=pj(V[f_])
def lay(k,col,idx=None):idx=f_ if idx is None else idx;k=k[:,None];C[idx]=C[idx]*(1-k)+np.array(col,float)*k
FD=sm((-5.2-V[f_,1])/4.5)
gb=lambda x,y,a,b,r=0.:FD*(lambda dx,dy:np.exp(-((dx*np.cos(r)+dy*np.sin(r))/a)**2-((dy*np.cos(r)-dx*np.sin(r))/b)**2))(p_[:,0]-x,p_[:,1]-y)
mir=lambda *a,**k:gb(*a,**k)+gb(1312-a[0],*a[1:],**({'r':-k['r']} if 'r' in k else {}))
# big calm areas: warm cheeks and nose, eye sockets deeper, light under the eyes, on the bridge and the chin
lay(.34*np.clip(mir(330,540,150,85),0,1),(184,100,60));lay(.60*gb(656,545,95,62),(166,88,54));lay(.22*gb(656,140,260,90),(190,132,86))
lay(.40*np.clip(mir(390,262,150,42),0,1),(136,78,48));lay(.34*np.clip(mir(545,300,45,70),0,1),(146,84,52));lay(.26*np.clip(mir(470,440,120,22),0,1),(192,130,86));lay(.20*np.clip(mir(395,432,110,14),0,1),(140,80,50))
lay(.24*gb(656,410,30,95),(204,146,102));lay(.42*gb(656,540,24,26),(220,164,124));lay(.24*gb(656,905,120,45),(188,124,80));lay(.36*gb(656,834,95,16),(134,76,48));lay(.26*gb(656,660,42,22),(150,86,54));lay(.20*gb(656,690,18,12),(200,140,98))
lay(.60*np.clip(mir(541,588,17,36),0,1),(128,66,42));lay(.30*np.clip(mir(588,520,18,40,r=.35),0,1),(140,76,48));lay(.40*gb(656,622,70,12),(120,64,42))      # wings and underside of the nose
no=np.clip(mir(603,604,24,9,r=.30),0,1);lay(.82*sm((no-.25)/.5),(74,36,26))      # nostrils
LT=[(478,735),(540,722),(598,704),(636,699),(658,705),(690,699),(740,700),(800,712),(836,735)];LM=[(478,735),(540,756),(600,765),(656,767),(712,765),(772,756),(836,735)];LB=[(478,736),(505,752),(545,776),(600,797),(656,803),(712,797),(767,776),(806,752),(836,736)]
fu,fl=field(LT,LM[::-1]),field(LM,LB[::-1]);u=sm(fu(p_)/7+.5);l=sm(fl(p_)/9+.5);lay(.86*u,(136,74,56));lay(.84*l,(166,94,72));lay(.30*gb(656,782,60,9)*l,(204,130,104));RO[f_[(u>.4)|(l>.4)]]=.48
mc=curve(LM,200);d=cKDTree(mc).query(p_)[0];lay(.75*np.exp(-(d/3.4)**2),(86,40,32));lay(np.clip(.38*mir(466,733,20,11),0,1),(116,62,42));rim=at(((tag=='mouth')&(row==4))*1.)[f_];lay(.92*sm((rim-.3)/.3),(104,54,42))
cw=np.where(is_('teeth'))[0];C[cw]=(120,70,58);RO[cw]=.4;ao[cw]=1
# brows: hairs along the brow, thin at the outer end
BR=[(755,240),(757,205),(775,180),(812,162),(868,150),(930,154),(1000,176),(1055,210),(1088,248)];BL=[(1088,248),(1040,226),(980,209),(920,204),(860,208),(805,222),(770,240),(755,240)]
for s in(1,-1):
    g=field(BR,BL);p2=np.c_[np.where(s>0,p_[:,0],1312-p_[:,0]),p_[:,1]];k=(p2[:,0]>720)&(p2[:,1]<300);uu=p2[:,0]-755;hair=.5+.5*np.sin(p2[:,1]*.16-uu*.10+1.2*np.sin(uu*.05));dt=g(p2);lay(sm((dt+(hair-.55)*2.4-3)/(12+16*sm((60-uu)/60))+.5)*.88*k,(62,37,26));q=f_[(dt>0)&k];C[q]*=(.95+.10*hair[(dt>0)&k])[:,None];RO[q]=.8
# lids: the dark upper line grows to the outer corner, the fold over it, a pale wet rim below
for sx,q in((1,'l'),(-1,'r')):
    c0=CJ*[sx,1,1];ed=np.where((tag=='eye'+q)&(row==3))[0];an=np.arctan2(W[ed,2]-133.,(W[ed,0]-c0[0])*sx);o=np.argsort(an);E=W[ed][o];E=np.r_[E,E[:1]];S=np.concatenate([E[i]+(E[i+1]-E[i])*np.linspace(0,1,12,False)[:,None] for i in range(len(E)-1)]);sx_=S[:,0]*sx;xi,xo=sx_.min(),sx_.max();zl=np.interp(sx_,[xi,xo],[S[np.argmin(sx_),2],S[np.argmax(sx_),2]]);up=S[:,2]>=zl
    j=np.where(fr&~ball&(V[:,0]*sx>1.2)&(ax<9.6)&(np.abs(V[:,2]-133)<3.4))[0];x=V[j,0]*sx;t=np.clip((x-xi)/(xo-xi),0,1.2);du,iu=cKDTree(S[up]).query(V[j]);dl=cKDTree(S[~up]).query(V[j])[0];zu=S[up][iu,2]
    wd=.10+.20*sm(t/.8);lay(.95*sm((wd-du)/.09+.5),(50,26,19),j);fo=1.02-.35*np.abs(t-.45);lay(.50*np.exp(-((du-fo)/.13)**2)*(V[j,2]>zu)*sm((t+.1)/.25)*sm((1.12-t)/.2),(104,56,36),j);lay(.30*np.exp(-((du-.5)/.3)**2)*(V[j,2]>zu),(188,122,82),j)
    a=S[np.argmax(sx_)];tt=np.clip((x-a[0]*sx)/.62,0,1);ln=np.abs(V[j,2]-(a[2]+.10+tt*.20));lay(.85*sm((.13*(1-tt)-ln)/.07+.5)*(x>a[0]*sx-.12)*(tt<1),(54,28,20),j)
    lay(.60*sm((.10-dl)/.08+.5)*(du>.25),(196,124,100),j);lay(.40*np.exp(-((dl-.22)/.08)**2)*(du>.35)*(V[j,2]<133),(110,60,40),j);RO[j[(du<wd)|(dl<.12)]]=.5;ri=at(((tag=='eye'+q)&(row==4))*1.)[j];lay(sm((ri-.2)/.3)*.85*(V[j,2]>132.2),(44,24,18),j);lay(sm((ri-.2)/.3)*.8*(V[j,2]<=132.2),(176,104,84),j)
    e=np.where(ball&(V[:,0]*sx>0))[0];r=nz(V[e]-c0);x_=(r[:,0]*sx)*RJ-.10;zz=r[:,2]*RJ+.10;ro=np.where(r[:,1]<0,np.hypot(x_,zz),4);an=np.arctan2(zz,x_);ec=np.array([188,170,156.])*np.ones((len(e),1));ec*=(1-.42*sm((zz-.10)/1.05)-.26*sm((ro-1.9)/1.5))[:,None]*np.array([1,.985,.97]);IR=1.36;fib=.5+.5*np.sin(an*25+2.1*np.sin(an*7));g=np.clip((zz+IR)/(2*IR),0,1)[:,None]
    ic=np.array([140,84,24.])*(1-g)+np.array([58,32,16.])*g;ic*=(.92+.14*fib*np.clip(ro/IR,0,1))[:,None];ic*=1-.42*sm((ro-1.14)/.22)[:,None];ic=ic+(np.array([36,20,13.])-ic)*(.92*sm((.62-ro)/.16))[:,None];ec=ec+(np.array([164,98,74.])-ec)*(.8*sm((-x_-2.2)/.5))[:,None];k=sm((IR-ro)/.14)[:,None];ec=ec*(1-k)+ic*k
    for hx,hz,hr,am in((-.30*sx,.38,.17,.95),(.45,-.55,.11,.12)):k=sm((hr-np.hypot(x_-hx,zz-hz))/.06)[:,None]*am;ec=ec*(1-k)+np.array([246,238,226.])*k
    C[e]=ec;RO[e]=.22;ao[e]=1;red[e]=0
er=hm*sm((ax-11.0)/1.4)*sm((V[:,2]-124)/2)*sm((137.5-V[:,2])/1.8)*sm((V[:,1]+7.5)/3.);red+=er*.7
C*=1-np.clip(red,0,1)[:,None]*np.array([0,.09,.10])
k=hm*sm((-nr[:,2]-.22)/.55)*sm((123.4-V[:,2])/2.)*sm((V[:,2]-114.5)/2.5)*.24;C*=1-k[:,None]*np.array([.85,1.,1.05])
m=is_('scalp');k=sm((V[m,2]-np.interp(V[m,1],[-12,-6,-2,4],[145,143,137,127]))/3.)[:,None];C[m]=C[m]*(1-k)+np.array([34,28,28.])*k;RO[m]=.8;ao[m]=np.maximum(ao[m],.6)
# ---- feet: warm heel, toes and sole, nails
lg=is_('leg');z=V[:,2];red+=0;C*=1-(lg*sm((5-z)/4))[:,None]*np.array([.0,.05,.06]);so=lg*sm((-nr[:,2]-.35)/.4)*(z<3);C=C*(1-.35*so[:,None])+np.array([196,136,100.])*.35*so[:,None]
# plain dark undershorts under the pants
m=is_('hips','leg');v=V[m];zz=v[:,2];k=sm((zz-46.0)/.25)[:,None]*sm((90-zz)/.25)[:,None];u_=np.array([44,47,56.])*(1+.03*noi(3,v))[:,None];C[m]=C[m]*(1-k)+u_*k;RO[m]=np.where(k[:,0]>.5,.92,RO[m])
# the plum shirt goes on under the cream one: chest and arms are plum there, so no bare skin ever lies under the clothes
A_=H['upperarm_l'];B_=H['lowerarm_l'];Lz=np.linalg.norm(B_-A_);tl=((np.c_[np.abs(V[:,0]),V[:,1:]]-A_)@(B_-A_))/Lz;k=np.where(is_('chest'),1-sm((V[:,2]-111.2-1.6*sm((np.abs(V[:,0])-8)/3)*3)/.3)*(np.abs(V[:,0])<10.5),is_('arm_l','arm_r')*sm((Lz-3.4-tl)/.3))[:,None];C=C*(1-k)+np.array([66,20,40.])*(1+.03*noi(3,V))[:,None]*k;RO=np.where(k[:,0]>.5,.92,RO)
m=is_('hips');k=sm((V[m,2]-86)/.4)[:,None];C[m]=C[m]*(1-k)+np.array([66,20,40.])*k
er=hm*sm((ax-11.)/1.2)*sm((V[:,1]+6.5)/1.5)*sm((V[:,2]-125.5)/2)*sm((137.5-V[:,2])/1.8);C*=1-(er*.55*sm((.88-np.clip(ao,0,1))/.40))[:,None]*np.array([.75,1,1.05])
# ---- to the sheet
k=np.zeros((R,R),bool);k[I[:,0],I[:,1]]=1;dt,(IY,IX_)=nd.distance_transform_edt(~k,return_indices=True);MK=dt<9
def put(v,fill):v=v.reshape(n,-1);o=np.zeros((R,R,v.shape[1]),np.float32);o[I[:,0],I[:,1]]=v;return np.where(MK[...,None],o[IY,IX_],np.array(fill,np.float32))
soft=is_('head','scalp')*sm((-V[:,1]+1)/8.5);A=np.clip(ao,0,1);A=A+(1-A)*.72*soft;sh=.62+.38*np.clip(A/.92,0,1);C*=sh[:,None]*(np.array([1,1,1.])+(1-sh)[:,None]*np.array([.24,.02,-.05]))
Image.fromarray(put(C,(150,110,80)).clip(0,255).astype(np.uint8)).save('site/a.png')
for i in range(3):Image.fromarray(np.full((1024,1024,3),127,np.uint8)).save(f'site/w{i}.png')      # crunch.py fills the last layer after every bake
hb=nd.gaussian_filter(put(hh,0.)[...,0],.6);gy,gx=np.gradient(hb);gy=-gy;TU=Z['TU'];Vv=B['V'];Tt=Z['T'];e1,e2=Vv[Tt[:,1]]-Vv[Tt[:,0]],Vv[Tt[:,2]]-Vv[Tt[:,0]];a,b=TU[:,1]-TU[:,0],TU[:,2]-TU[:,0];Dt=a[:,0]*b[:,1]-a[:,1]*b[:,0];Dt=np.where(np.abs(Dt)<1e-14,1e-14,Dt)[:,None];cu=np.linalg.norm((e1*b[:,1:2]-e2*a[:,1:2])/Dt,axis=1)/R;cv=np.linalg.norm((e2*a[:,:1]-e1*b[:,:1])/Dt,axis=1)/R;sc=put(np.c_[np.clip(cu[Z['t']],.02,1),np.clip(cv[Z['t']],.02,1)],(.11,.11))
nx,ny=np.clip(-gx/sc[...,0],-1.6,1.6),np.clip(-gy/sc[...,1],-1.6,1.6);N=np.stack([nx,ny,np.ones_like(nx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);Image.fromarray(((N+1)*127.5).round().astype(np.uint8)).save('site/n.png');Image.fromarray((put(RO,.8)[...,0].clip(0,1)*255).astype(np.uint8)).resize((1024,1024),Image.BOX).save('site/r.png');print('painted')
