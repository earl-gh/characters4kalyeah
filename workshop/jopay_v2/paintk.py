"""Jopay: paint of skin, face, tee with its print, denim, strap, rubber bands and slippers. Written by mkpaint.py"""
import json,pickle,numpy as np
from geo_ import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import film as FM
R=2048;Z=np.load('ras.npz');B=np.load('body.npz');nm=[str(x) for x in B['parts']];of=dict(zip(nm,B['of']));I=Z['I'].astype(int);P=Z['part'];V=Z['pos'].astype(float);nr=Z['nr'].astype(float);ao=Z['ao'].astype(float);n=len(P);HD=np.load('headj.npz',allow_pickle=True);is_=lambda *a:np.isin(P,[nm.index(x) for x in a])
rng=np.random.default_rng(7);noi=lambda s,q:(lambda a:(a-a.mean())/a.std())(sum(np.sin(q@(rng.normal(size=3)/s)+rng.uniform(0,6.3)) for _ in range(9)))
D=json.load(open('site/jopay.json'));H=dict(zip(D['names'],np.array(D['H'],float)))
T=Z['T'][Z['t']];w=Z['w'].astype(float);pv=lambda A:(A[T]*w).sum(1)
C=np.zeros((n,3));hh=np.zeros(n);RO=np.full(n,.85);GL,LI=1.10,1.35;SK=FM.want(np.array([[168,120,75.]])*GL,LI)[0]
sk=is_('head','arm_l','arm_r','leg','chest','hips','leg_cap');v=V[sk];C[sk]=SK*(1+.016*noi(6,v)+.005*noi(1.6,v))[:,None];RO[sk]=.60
red=np.zeros(n)
for q in 'lr':
    red+=.5*np.exp(-(np.linalg.norm(V-(H['calf_'+q]+[0,-5,0]),axis=1)/3.2)**2)*is_('leg');e=H['lowerarm_'+q];bk=nz(nz(e-H['upperarm_'+q])-nz(H['hand_'+q]-e));red+=.6*np.exp(-(np.linalg.norm(V-(e+bk*4),axis=1)/2.6)**2)*is_('arm_'+q)
# ---- hands: knuckles, folds, palms, nails
HK=D['K']['hand'];KH=D['K']['size']
for q in 'lr':
    m=np.where(is_('arm_'+q))[0];v=V[m];nn=nr[m];Q='_'+q;M=np.array(HK['M'][q]);HN=H['hand'+Q];up=M[:,2];L=(v-HN)@M;palm=sm((-(nn@up)-.1)/.5)*sm((L[:,0]+.3)/1.2);C[m]*=1+palm[:,None]*np.array([.12,.17,.20])
    ii=np.abs(L[:,0]);hh[m]-=.045*(np.exp(-((L[:,0]+.1)/.10)**2)+.7*np.exp(-((L[:,0]+.75)/.09)**2))*sm((-(nn@up)-.2)/.3)
    kI,kP=np.array(HK['K']['index']),np.array(HK['K']['pinky']);X=(L-kI)@nz(kP-kI)/np.linalg.norm(kP-kI);Y=L[:,0]/HK['K']['middle'][0]
    for cur in(lambda x:.80-.10*x+.10*(x-.5)**2,lambda x:.72-.42*x+.05*np.sin(3*x),lambda x:.80-1.25*np.clip(x,0,.55)**.8):g=np.exp(-((Y-cur(X))/.02)**2)*palm*((X>-.1)&(X<1.05)&(Y<.98));hh[m]-=.05*g;C[m]*=1-.10*g[:,None]
    FN=['thumb','index','middle','ring','pinky'];JJ={f:np.array(HK['J'][f]) for f in FN}
    def dist(J):
        b=np.full(len(v),1e9)
        for a_,b_ in zip(J[:-1],J[1:]):t=np.clip((L-a_)@(b_-a_)/((b_-a_)@(b_-a_)),0,1);b=np.minimum(b,np.linalg.norm(L-a_-np.outer(t,b_-a_),axis=1))
        return b
    DD=np.stack([dist(JJ[f]) for f in FN],1);own=DD.argmin(1)
    for k,f in enumerate(FN):
        J=JJ[f];fg=(own==k)&(DD[:,k]<1.78);Dd=[nz(J[i+1]-J[i]) for i in range(3)];dor=np.array(HK['UP'][f][2]);nl=nn@M;sd=np.cross(Dd[2],dor);x=(L-J[2])@Dd[2];y=(L-J[2])@sd;e_=x[fg].max()
        for p_,dj,ud in((J[1],nz(Dd[0]+Dd[1]),HK['UP'][f][1]),(J[2],nz(Dd[1]+Dd[2]),HK['UP'][f][2])):
            a_=(L-p_)@dj;top=sm((nl@np.array(ud)-.1)/.5)*fg;bot=sm((-(nl@np.array(ud))-.1)/.5)*fg;red[m]+=.55*np.exp(-(a_/.55)**2)*top;hh[m]+=-.010*np.cos(a_*2*np.pi/.28)*np.exp(-(a_/.36)**2)*top-.045*np.exp(-(a_/.075)**2)*bot
        if f!='thumb':red[m]+=.4*np.exp(-(np.linalg.norm(L-J[0],axis=1)/1.3)**2)*sm((nn@up-.2)/.5)
        red[m]+=.5*sm((x/e_-.45)/.5)*fg
        hw=(.46 if f=='thumb' else .37 if f!='pinky' else .31)*KH;x0,x1=e_*.42,e_*.93;xc,hl=(x0+x1)/2,(x1-x0)/2;kk=(np.abs(y/hw)**2.6+np.abs((x-xc)/hl)**2.6)**(1/2.6);ds=(1-kk)*hw;on_=sm((nl@dor-.02)/.22)*fg;na=(sm(ds/.11+.5)*on_)[:,None];ri=np.exp(-((ds+.05)/.06)**2)*on_
        moon=sm((x0+.17-x)/.12)[:,None];fre=sm((x-(x1-.10))/.11)[:,None];ca=np.array([178,122,98.])*(1-moon*.5)+np.array([190,150,130.])*moon*.5;ca=ca*(1-fre)+np.array([194,164,146.])*fre;C[m]=C[m]*(1-na)+ca*na;red[m]*=1-na[:,0];hh[m]+=.035*na[:,0]-.05*ri*(1-na[:,0]*.5);C[m]*=(1-.16*ri*(1-na[:,0]))[:,None];RO[m]=RO[m]*(1-na[:,0])+.36*na[:,0]
C[sk]*=1-np.clip(red[sk],0,1)[:,None]*np.array([0,.08,.09])
# ---- face: colours of her own sheet, looked up at the place where each dot lay when it was traced
import headpaint as HPT
hm=is_('head');m=np.where(hm)[0];h0=of['head'];HV=np.zeros((len(B['V']),3));HV[h0:h0+len(HD['V'])]=HD['V'];PO_=np.stack([pv(HV[:,k]) for k in range(3)],1)[m];c=FM.want(HPT.face(PO_[None],nr[m][None])[0]*GL,LI)
lu_=c.mean(1);ax_=np.abs(PO_[:,0])
k=.62*np.exp(-(((ax_-4.6)/3.6)**2+((PO_[:,2]-157.4)/2.6)**2)**2)*sm((lu_-50)/22);k=np.maximum(k,.5*np.exp(-((ax_/2.4)**2+((PO_[:,2]-159.5)/3.)**2)**2))*(PO_[:,1]<-5);c=c*(1-k[:,None])+SK*np.array([.96,.93,.90])*k[:,None]      # the lid is round itself, so its painted shadow is only half needed
c=c*(1+sm((62-lu_)/20)[:,None]*np.array([.10,-.02,-.16]))
k=sm((PO_[:,2]-138.5)/3.)[:,None];C[m]=C[m]*(1-k)+c*k;tag=np.array([str(t) for t in HD['tag']])
at=lambda A:pv(np.r_[np.zeros(h0),A,np.zeros(len(B['V'])-h0-len(A))])
for q,s_ in(('l',1),('r',-1)):
    e=at((tag=='ball'+q)*1.)[m]>.98;C[m[e]]=FM.want(HPT.eye(PO_[e][None],HD['CJ']*[s_,1,1],float(HD['RJ']),s_)[0]*1.06,LI);RO[m[e]]=.25;ao[m[e]]=1
# skin at temple and ear lies under the side locks: root colour there, strictly behind the face, so nothing bright looks out between two locks
m=np.where(is_('head'))[0];k=.94*(sm((np.abs(V[m,0])-np.interp(V[m,1],[-5,0],[9.3,5.]))/1.6)*sm((V[m,1]+5.)/2.2)*sm((V[m,2]-141.)/2.5))[:,None];C[m]=C[m]*(1-k)+np.array([36,30,28.])*k;RO[m]=np.where(k[:,0]>.5,.8,RO[m])
m=is_('scalp');nn_=T[m]-of['scalp'];lv=((nn_//37)*w[m]).sum(1);az_=np.degrees(np.abs(np.arctan2(V[m,0],-(V[m,1]-2.5))));k=sm((lv-np.interp(az_,[0,60,125,150,180],[3.2,3.2,2.4,.4,.2]))/.8)[:,None];C[m]=SK*(1-k)+np.array([36,30,28.])*k;RO[m]=.8;ao[m]=np.maximum(ao[m],.7)
A=np.arctan2(V[:,0],-(V[:,1]-1.0))
# plain undershorts on the body inside the pants, blue like the inside of the denim, so an open cuff shows no black spot
m=is_('hips','leg');z=V[m,2];k=(sm((z-66)/.25)*sm((93-z)/.25))[:,None];C[m]=C[m]*(1-k)+np.array([38,66,98.])*k;RO[m]=np.where(k[:,0]>.5,.92,RO[m])
# ---- tee: purple cotton, my own fat block letters in three lines, each line taller than the last
def print_():
    Q=60;X0,Z1=-12.4,128.2;Wd,Hd=int(24.8*Q),int(36.4*Q);im=Image.new('L',(Wd,Hd),0);d=ImageDraw.Draw(im)
    def let(ch,x,z,w_,h):      # lower left corner x,z, cm
        g=lambda u,v_:((x+u*w_-X0)*Q,(Z1-(z+v_*h))*Q);po=lambda *p,f=255:d.polygon([g(*a) for a in p],fill=f);rc=lambda a,b,c_,e,f=255,r=0,co=(1,1,1,1):d.rounded_rectangle([*g(a,e),*g(c_,b)],r*w_*Q,fill=f,corners=tuple(bool(i) for i in co))
        t=.40;b_=.155*7.5/h if h<8 else .15 if h<12 else .125
        if ch=='E':rc(0,0,t+.03,1);rc(0,0,1,b_+.02);rc(0,1-b_-.02,1,1);rc(0,.5-b_/2,.90,.5+b_/2)
        elif ch=='V':po((0,1),(.40,1),(.5,.36),(.60,1),(1,1),(.70,0),(.30,0))
        elif ch=='N':rc(0,0,.36,1);rc(.64,0,1,1);po((0,1),(.36,1),(1,0),(.64,0))
        elif ch=='I':rc(0,0,1,1)
        elif ch=='R':rc(0,.40,1,1,r=.22,co=(0,1,1,0));rc(0,0,t,1);rc(t,.57,.62,1-b_,0,r=.08,co=(0,1,1,0));po((.40,.44),(.80,.44),(1,0),(.60,0));rc(.6,0,1,.36);rc(.60,.30,1,.46,r=.1,co=(0,1,0,0))
        elif ch=='G':rc(0,0,1,1,r=.30);rc(t,b_,.60,1-b_,0,r=.09);rc(.58,.52,1.02,.64,0);rc(.5,.36,1,.50);rc(.62,0,1,.42);rc(.60,b_,.60,.36,0)
        elif ch=='U':rc(0,0,1,1,r=.34,co=(0,0,1,1));rc(t,b_,.60,1.02,0,r=.09,co=(0,0,1,1))
        elif ch=='P':rc(0,.36,1,1,r=.30,co=(0,1,1,0));rc(0,0,t,1);rc(t,.36+b_,.62,1-b_,0,r=.09,co=(0,1,1,0))
    for word,z,h,ws in(('NEVER',117.6,6.9,(1.12,.86,1.14,.86,1.02)),('GIVE',107.3,9.4,(1.12,.50,1.18,.88)),('UP',92.6,13.8,(1,.98))):
        ga=.62;tw=23.4-ga*(len(word)-1);x=-11.7
        for c_,w_ in zip(word,ws):w_=w_*tw/sum(ws);let(c_,x,z,w_,h);x+=w_+ga
    M=np.asarray(im)/255.;return nd.gaussian_filter(M,1.5),nd.gaussian_filter(nd.binary_dilation(M>.5,iterations=5).astype(float),1.5),Q,X0,Z1
m=np.where(is_('tank'))[0];v=V[m];c=np.array([88,43,110.])*(1+.018*noi(5,v)+.010*noi(.5,v))[:,None];LT,LO,LQ,X0,Z1=print_();arc=v[:,0]*(1+.0009*v[:,0]**2);out_=(T[m]-of['tank']<D['nt']).all(1);fr=(v[:,1]<0)*(nr[m,1]<-.05)*out_
g=lambda M:nd.map_coordinates(M,[(Z1-v[:,2])*LQ,(arc-X0)*LQ],order=1,mode='constant')*fr;po,pr_=g(LO)[:,None],g(LT)[:,None]
c=c*(1-.8*po)+np.array([214,150,84.])*.8*po;c=c*(1-pr_)+np.array([206,142,12.])*(1+.02*noi(2.,v))[:,None]*pr_
hx=v[:,2]-80.8;k=np.exp(-((hx-1.9)/.09)**2)*(v[:,2]<86)*out_;dash=lambda t:sm((np.sin(t*2*np.pi/.62)+.35)/.35);c=c*(1-.22*k)[:,None];hh[m]+=-.07*k
C[m]=c;RO[m]=np.where(pr_[:,0]>.5,.70,.93);hh[m]+=.02*pr_[:,0]
# collar and cuffs: a rib of the same purple with one row of thread
TV=B['V'][of['tank']:of['tank']+D['nt']];S_=np.concatenate([TV[l] for l in (lambda r:(r['collar'],r['cuff_l'],r['cuff_r']))(pickle.load(open('parts.pkl','rb'))['RG'])]);S_=np.concatenate([S_]);TF=pickle.load(open('parts.pkl','rb'))['RG'];E=[]
for l,wd in((TF['collar'],1.5),(TF['cuff_l'],1.3),(TF['cuff_r'],1.3)):
    q=TV[np.r_[l,l[:1]]];S=np.concatenate([a+(b-a)*np.linspace(0,1,12,False)[:,None] for a,b in zip(q[:-1],q[1:])]);dd=cKDTree(S).query(v)[0];k=np.exp(-((dd-wd)/.09)**2);C[m]*=(1-.24*k)[:,None];hh[m]+=-.08*k+.05*sm((wd-dd)/.3);C[m]*=(1+.07*sm((wd-dd)/.12+.5))[:,None]
# ---- denim shorts with a lighter rolled cuff
SHN=pickle.load(open('parts.pkl','rb'))['SHN'];m=np.where(is_('shorts'))[0];v=V[m];z=v[:,2];s=np.sign(v[:,0]);X=v[:,0];al=np.arctan2((X-12.5*s)*s,-(v[:,1]-1.2));mm_=SHN['cols'];fo=SHN['first']+of['shorts'];NRv=(B['F'][B['FP']==nm.index('shorts')].max()+1-fo)//2;fr_=((T[m]-fo)%NRv//mm_);rg_=np.where(T[m].min(1)>=fo,fr_.min(1),-1);NL_=SHN['NL'];cu=rg_>=NL_
tw=np.sin((al*9.5+z)*2*np.pi/.16)*.5;fade=np.exp(-((al)/.8)**2)*np.exp(-((z-74)/7.)**2);DN=np.array([44,68,94.]);c=DN*(1+.03*noi(4,v)+.02*noi(.35,v)+.03*tw)[:,None];c+=(np.array([72,102,130.])-c)*(.38*fade)[:,None];c=np.where(cu[:,None],np.array([74,104,134.])*(1+.03*noi(3,v)+.04*noi(.3,v)-.05*tw)[:,None],c)
ST=np.array([134,162,190.])
def line(d,t,w=.075,am=.8,groove=.05):
    global c;k=np.exp(-(d/w)**2)*dash(t)*am;c=c*(1-k[:,None])+ST*k[:,None];hh[m]+=-groove*np.exp(-(d/.12)**2)
def seam(d,on_,w=.09):
    global c;k=np.exp(-(d/w)**2)*on_;c=c*(1-.30*k)[:,None];hh[m]+=-.07*k
bk_=v[:,1]>1;ft_=v[:,1]<-2
sd_=(np.abs(al)-np.pi/2)*9;ons=(~cu)*(al>0);seam(np.where(ons,sd_,9),1.);line(np.where(ons,sd_-.45,9),z)
sa=(np.abs(al)-np.pi/2)*9.8;k=np.exp(-(np.maximum(np.abs(sa)-.42,0)/.10)**2)*cu;hh[m]+=.07*k;c=c*(1+.10*k)[:,None]
HT=SHN['z'][1]+(np.abs(X)-3.2)/18.4*2.3;hm_=np.where(cu,HT-z,9);line(hm_-.7,al*9.8,.075,.8);line(hm_-1.02,al*9.8,.075,.8)
c=c*(1-.30*np.exp(-np.clip(z-HT,0,9)/.45)*(~cu)*(z>HT-.4))[:,None]      # the cuff throws a small shade
seam(np.where(bk_&(z>70),X,9),1.);line(np.where(bk_&(z>70),X-.42,9),z)
seam(np.where(ft_&(z>70),X,9),1.);fx=np.interp(z,[73.5,74.4,76,78],[.2,1.35,2.0,2.1]);line(np.where(ft_&(z>73.5),X-fx,9),z,.08);line(np.where(ft_&(z>73.5),X-fx+.38,9),z,.08)
pk_=np.abs(X)-np.interp(z,[73.,76.,79.,82.],[18.0,15.6,13.4,12.0]);seam(np.where(ft_&(z>73.),pk_,9),1.);line(np.where(ft_&(z>73.),pk_+.45,9),z)
PK=np.load('pocket.npz');s_=np.interp(np.abs(X),PK["g"],PK["s"])
CU_,CZ_=9.6,75.
PO=np.array([(-4.6,0),(4.6,0),(4.2,7.6),(0,9.6),(-4.2,7.6)])
def inside(p):      # way to the edge of a pocket, plus inside; way along the edge; which side
    D1=np.full(len(p),1e9);T1=np.zeros(len(p));E1=np.zeros(len(p),int);ins=np.ones(len(p),bool)
    for ei,(a_,b_) in enumerate(zip(PO,np.roll(PO,-1,0))):
        d_=b_-a_;Ln=np.linalg.norm(d_);d_=d_/Ln;t_=np.clip((p-a_)@d_,0,Ln);dd=np.linalg.norm(p-a_-t_[:,None]*d_,axis=1);b2=dd<D1;D1=np.where(b2,dd,D1);T1=np.where(b2,t_,T1);E1=np.where(b2,ei,E1);ins&=((p-a_)[:,0]*d_[1]-(p-a_)[:,1]*d_[0])<0
    return np.where(ins,D1,-D1),T1,E1
ta=np.radians(5.);du,dz=s_-CU_,z-CZ_;sg,_,_=inside(np.c_[du*np.cos(ta)+dz*np.sin(ta),du*np.sin(ta)-dz*np.cos(ta)]);on_=bk_&(~cu)
c=c*(1-.34*np.exp(-np.maximum(-sg-.05,0)/.30)*(sg>-2)*on_)[:,None]
C[m]=c;RO[m]=.92
# the back pockets
m=np.where(is_('pocket'))[0];v=V[m];z=v[:,2];ti=T[m]-of['pocket'];X=v[:,0];tx=(PK['tex'][ti]*w[m][...,None]).sum(1);pu,pw=tx.T;inn=(ti>=PK['outer']).any(1)&(ti.min(1)%PK['one']<PK['one'])&((ti%PK['one'])>=PK['outer']).any(1)
tw=np.sin((pu+pw)*2*np.pi/.16)*.5;c=np.array([47,72,98.])*(1.035+.035*noi(4,v)+.04*noi(2.2,v)+.025*noi(.35,v)+.035*tw)[:,None];hh[m]=0
sg,T1,E1=inside(np.c_[pu,pw]);side=(E1>0)&~inn
fa=np.exp(-((pu/2.9)**2+((pw-4.8)/3.0)**2));c=c+(np.array([88,118,146.])-c)*(.26*fa*(1+.35*noi(1.2,v)).clip(0,2))[:,None]      # the middle rubs pale
wr=np.exp(-((sg+.02)/.10)**2)*(.6+.5*noi(.5,v).clip(-1,1));c=c+(np.array([120,140,168.])-c)*(.42*wr.clip(0,1))[:,None]      # the edges are worn pale
pk2=np.sin(T1*2*np.pi/.95+1.3*np.sin(T1*1.7))*np.exp(-((sg-.42)/.30)**2)*side;hh[m]+=.024*pk2;c=c*(1+.05*pk2)[:,None]      # the seam pulls small waves into the cloth
line(np.where(side,sg-.24,9),T1,.06,.68);line(np.where(side,sg-.64,9),T1,.06,.68)                   # two rows of thread on sides and bottom
hq=np.where((sg>.1)&~inn,pw,9.);line(hq-1.08,pu,.06,.68);c=c*(1-.22*np.exp(-((hq-1.32)/.10)**2))[:,None]      # the folded hem of the opening
for q_ in(-1,1):      # a short dense row of thread holds each corner of the opening
    k=(sm((.60-np.abs(pw-.68))/.08)*sm((.12-np.abs(pu-q_*4.10))/.06)*~inn)[:,None];c=c*(1-.85*k)+ST*(.88+.12*np.sin(pw*2*np.pi/.16))[:,None]*.85*k;hh[m]+=.05*k[:,0]
c=np.where(inn[:,None],np.array([88,120,150.])*np.clip(.62+pw*.10+.4,.28,.8)[:,None]*(1+.04*noi(.4,v))[:,None],c)      # inside: the pale back of the denim, dark toward the depth
c=c*(1-.30*sm((-sg-.12)/.25)*side)[:,None]
C[m]=c;RO[m]=.92
# ---- strap of the bag, rubber bands, slippers
m=np.where(is_('strap_b'))[0];v=V[m];C[m]=np.array([232,228,232.])*(1+.012*noi(2,v))[:,None];RO[m]=.7;ti=(T[m]-of['strap_b'])%9;a=np.array([-1,-.93,-.45,0,.45,.93,1,.6,-.6])[ti];a=(a*w[m]).sum(1)*1.75;k=np.exp(-((np.abs(a)-1.30)/.06)**2);C[m]*=(1-.14*k)[:,None];hh[m]+=-.05*k
m=is_('band_w');C[m]=np.array([232,226,220.])*(1+.012*noi(1.6,V[m]))[:,None];RO[m]=.55
m=is_('band_r');C[m]=np.array([172,40,36.])*(1+.02*noi(1.6,V[m]))[:,None];RO[m]=.55
m=is_('sole_l','sole_r');C[m]=np.array([90,46,112.])*(1+.02*noi(1.6,V[m]))[:,None]*(1+.10*(nr[m,2]>.6))[:,None];RO[m]=.8
m=is_('strap');C[m]=np.array([206,146,16.])*(1+.02*noi(.8,V[m]))[:,None];RO[m]=.6
# ---- folds, the same nine sets as on the first hero
WIDE=2.5
def fold(p,a,b,w,amp,bow=0.,per=None):
    a,b=np.array(a,float),np.array(b,float);q=p-a;w=w*WIDE*1.15;amp=amp*1.25
    if per:q[:,0]=(q[:,0]+per/2)%per-per/2
    d=b-a;L=np.linalg.norm(d);d/=L;t=q@d/L;s=q@np.array([-d[1],d[0]])-bow*4*t*(1-t);k=np.exp(-(s/w)**2)-.55*np.exp(-((s-1.55*w)/(.8*w))**2)-.25*np.exp(-((s+1.6*w)/(.9*w))**2);return amp*k*sm(t/.22)*sm((1-t)/.45)
F9=np.zeros((n,9));r3=np.random.default_rng(3);m=np.where(is_('tank'))[0];v=V[m];ph=A[m];K_=17.;PER=2*np.pi*K_;p=np.c_[ph*K_,v[:,2]];acc=np.zeros((len(m),9))
for r,z in enumerate((97.,105.)):
    for j in range(2):c=(-1)**(r+j)*r3.uniform(3.,11.);l=r3.uniform(3.5,7.5);t_=r3.uniform(.4,2.6)*np.sign(c);acc[:,1]+=fold(p,(c-l,z-t_),(c+l,z+t_),r3.uniform(.7,1.2),r3.uniform(.16,.34),-.7,PER);c=PER/2+(-1)**(r+j)*r3.uniform(1.5,6.5);acc[:,2]+=fold(p,(c-l,z+.9),(c+l,z+r3.uniform(.2,1.6)),r3.uniform(.55,.8),r3.uniform(.25,.4),-.9,PER)
for r,s0 in enumerate(np.arange(-PER/2,PER/2,PER/4)+r3.uniform(-3,3,4)):
    for j in range(1):z=102+j*10.5+r3.uniform(-3,3);l=r3.uniform(5,11);k=r3.uniform(.45,1.05);w_,a_=r3.uniform(.75,1.5),r3.uniform(.22,.5);c=s0+r3.uniform(-4.2,4.2)+j*3.5;acc[:,3]+=fold(p,(c-l*.8,z-l*k),(c+l*.8,z+l*k),w_,a_,.5,PER);acc[:,4]+=fold(p,(-(c-l*.8),z-l*k),(-(c+l*.8),z+l*k),w_,a_,-.5,PER)
for S,ch in((1,5),(-1,6)):
    for s0,dirs in((18.5,(228,246)),(29.5,(-52,-68))):
        for a in dirs:a=np.radians(a+r3.uniform(-5,5));l=r3.uniform(9,14);h0=109.;acc[:,ch]+=fold(p,(S*(s0+np.cos(a)),h0+np.sin(a)),(S*(s0+np.cos(a)*l),h0+np.sin(a)*l),r3.uniform(.75,1.05),r3.uniform(.16,.28),r3.uniform(-.7,.9)*S,PER)
# the rope gathers the cloth: short upright folds above and under it, always there; they grow with the hips
for i in range(9):
    s0=-PER/2+(i+.5+r3.uniform(-.34,.34))*PER/9;l=r3.uniform(6,12);x=fold(p,(s0,89.0),(s0+r3.uniform(-1.2,1.2),89.0+l),r3.uniform(.5,.8),r3.uniform(.14,.26),.3,PER);s1=s0+r3.uniform(-.8,.8);x+=fold(p,(s1,85.4),(s1+r3.uniform(-1.6,1.6),85.4-l*.8),r3.uniform(.5,.9),r3.uniform(.18,.34),-.4,PER);acc[:,0]+=x;acc[:,7]+=.8*x
acc[:,0]+=.35*(acc[:,5]+acc[:,6])+.2*acc[:,1];zt=v[:,2];lo=80.6;acc*=(sm((zt-lo-.2)/1.8)*.8+.2)[:,None];acc*=(1-sm((zt-119)/6))[:,None];F9[m]=acc
m=np.where(is_('shorts'))[0];v=V[m];s=np.sign(v[:,0]);al=np.arctan2((v[:,0]-12.5*s)*s,-(v[:,1]-1.2));acc=np.zeros((len(m),9));q=np.c_[al*9.5,v[:,2]];per=19*np.pi
for i in range(5):c=-per/2+(i+r3.uniform(.2,.8))*per/5;acc[:,8]+=fold(q,(c,r3.uniform(76,80)),(c+r3.uniform(-3,3),r3.uniform(66,69)),r3.uniform(.6,.9),r3.uniform(.2,.32),.6,per)
for a in(-60,-105):a=np.radians(a+r3.uniform(-6,6));acc[:,8]+=fold(q,(-9+np.cos(a)*1.5,78+np.sin(a)*1.5),(-9+np.cos(a)*11,78+np.sin(a)*11),.7,.26,.5,per)
# the leg sits on the roll: soft flat folds above the cuff
for i in range(4):c=-per/2+(i+r3.uniform(.2,.8))*per/4;l=r3.uniform(3.5,6);acc[:,0]+=fold(q,(c-l,66.6+r3.uniform(0,1.5)),(c+l,67.0+r3.uniform(0,2)),.42,.20,-.4,per)
acc[:,0]+=.5*acc[:,8];acc*=(~cu)[:,None];F9[m]=acc;F9=np.clip(F9,-.6,.6)
k=np.zeros((R,R),bool);k[I[:,0],I[:,1]]=1;dt,(IY,IX_)=nd.distance_transform_edt(~k,return_indices=True);MK=dt<9
def put(v,fill):v=v.reshape(n,-1);o=np.zeros((R,R,v.shape[1]),np.float32);o[I[:,0],I[:,1]]=v;return np.where(MK[...,None],o[IY,IX_],np.array(fill,np.float32))
AOs=np.clip(ao,0,1);soft=hm*sm((-V[:,1]+1)/8.5)*sm((V[:,2]-142)/3);AOs=AOs+(1-AOs)*.80*soft;er=hm*sm((V[:,2]-150)/3)*sm((V[:,1]+6)/2);AOs=np.maximum(AOs,.74*er);AOs=np.where(is_('scalp'),np.maximum(AOs,.66),AOs);sh=(.62+.38*np.clip(AOs/.92,0,1))
cav=np.clip(-F9[:,0]/.35,0,1);C*=(sh*(1-.18*cav))[:,None]*np.where(sk[:,None],np.array([1,1,1.])+(1-sh)[:,None]*np.array([.24,.02,-.05]),1)
im=put(C,(150,120,100));Image.fromarray(im.clip(0,255).astype(np.uint8)).save('site/a.png')
Wm=nd.gaussian_filter(put(F9[:,1:],0.),(1,1,0));enc=lambda a:np.clip(127.5+a/.6*127.5,0,255).round().astype(np.uint8);half=lambda a:a.reshape(1024,2,1024,2,-1).mean((1,3));e=enc(half(Wm))
for i,c in enumerate(((0,1,2),(3,4,5),(6,7,7))):
    q_=e[...,list(c)].copy()
    if i==2:q_[...,2]=127      # this layer belongs to crunch.py: run it now, a bake empties it
    Image.fromarray(q_).save(f'site/w{i}.png')
hb=nd.gaussian_filter(put(F9[:,0]+hh,0.)[...,0],.6)
# weave of the cloth in the sheet itself: threads of 4 dots, very low
yy,xx=np.mgrid[0:R,0:R];cl=put((is_('tank','shorts','strap_b'))*1.,0.)[...,0];hb+=cl*.0045*(np.sin(xx*np.pi/1.5)*np.sin(yy*np.pi/1.5))
gy,gx=np.gradient(hb);gy=-gy;TU=Z['TU'];Vv=B['V'];Tt=Z['T'];e1,e2=Vv[Tt[:,1]]-Vv[Tt[:,0]],Vv[Tt[:,2]]-Vv[Tt[:,0]];a,b=TU[:,1]-TU[:,0],TU[:,2]-TU[:,0];Dt=a[:,0]*b[:,1]-a[:,1]*b[:,0];Dt=np.where(np.abs(Dt)<1e-14,1e-14,Dt)[:,None];cu=np.linalg.norm((e1*b[:,1:2]-e2*a[:,1:2])/Dt,axis=1)/R;cv=np.linalg.norm((e2*a[:,:1]-e1*b[:,:1])/Dt,axis=1)/R;sc=put(np.c_[np.clip(cu[Z['t']],.02,1),np.clip(cv[Z['t']],.02,1)],(.11,.11))
nx,ny=np.clip(-gx/sc[...,0],-1.6,1.6),np.clip(-gy/sc[...,1],-1.6,1.6);N=np.stack([nx,ny,np.ones_like(nx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);Image.fromarray(((N+1)*127.5).round().astype(np.uint8)).save('site/n.png')
Image.fromarray((put(RO,.8)[...,0].clip(0,1)*255).astype(np.uint8)).resize((1024,1024),Image.BOX).save('site/r.png')
print('painted')
