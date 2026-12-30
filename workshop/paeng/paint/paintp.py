"""Paeng: paint of skin, face, stubble, sando, shorts and slippers"""
import json,pickle,numpy as np,collections,sys
from geo_ import *
from PIL import Image
from scipy import ndimage as nd
from scipy.special import erf
from scipy.spatial import cKDTree
import film as FM,facep as FC
from bodyp import ZM
R=2048;B=np.load('body.npz');nm=[str(x) for x in B['parts']];of=dict(zip(nm,B['of']));HD=np.load('head.npz',allow_pickle=True);D=json.load(open('site/paeng.json'));H=dict(zip(D['names'],np.array(D['H'],float)));SHN=pickle.load(open('b2.pkl','rb'))['SHN'];NT=D['nt'];GL,LI=1.0,1.35
SK=FM.want(FC.SKIN[None],LI)[0];want=lambda c:FM.want(np.atleast_2d(np.asarray(c,float)),LI)
izm=lambda z:np.interp(z,ZM(np.linspace(42,124,400)),np.linspace(42,124,400))      # height on hero 3, for his set of folds
lab=np.array([str(x) for x in HD['lab']]);nh=len(lab);rows={q:HD['r'+q] for q in 'lr'};oo={'l':int(HD['ol']),'r':int(HD['or_'])}
def noi_(rng):return lambda s,q:(lambda a:(a-a.mean())/a.std())(sum(np.sin(q@(rng.normal(size=3)/s)+rng.uniform(0,6.3)) for _ in range(9)))
def sheet(fn):
    Z=np.load(fn);return dict(I=Z['I'].astype(int),P=Z['part'],V=Z['pos'].astype(float),nr=Z['nr'].astype(float),ao=Z['ao'].astype(float),T=Z['T'][Z['t']],w=Z['w'].astype(float),t=Z['t'],TT=Z['T'],TU=Z['TU'])
_h=np.load('hk0.npz');_i=np.unique(_h['F'][_h['ears']]);_v=_h['V'][_i[_i>=0]];_e=_v[(np.abs(_v[:,0])>14.3)&(_v[:,2]<np.interp(np.abs(_v[:,0]),[14.3,15.2,16],[149.8,151,152.5]))];EAR=cKDTree(_e)
from scipy.spatial import ConvexHull
_HE=[ConvexHull(_e[_e[:,0]*s_>0]).equations for s_ in(1,-1)]
EM=FC.TR.mask(FC.TR.EAR_IN,-19,-12,139,153,64,blur=.16)
def TR_smp(P):return nd.map_coordinates(EM,[(153-P[:,2])*64-.5,(19-np.abs(P[:,0]))*64-.5],order=1,mode='constant')*(np.abs(P[:,0])>12.9)*sm((P[:,1]+3.6)/1.2)
def hollow(P):      # how deep a point lies inside the outer shell of the ear, in cm
    o=np.zeros(len(P))
    for e,s_ in zip(_HE,(1,-1)):
        i=np.where(P[:,0]*s_>13)[0]
        for a in range(0,len(i),60000):j=i[a:a+60000];o[j]=np.clip(-(P[j]@e[:,:3].T+e[:,3]).max(1),0,3)
    return o
def hood(S,rng):
    """colour, height and roughness of the head on one sheet"""
    m=np.where(S['P']==nm.index('head'))[0];P,N,T,w=S['V'][m],S['nr'][m],S['T'][m],S['w'][m];pv=lambda A:(np.r_[A,np.zeros(len(B['V'])-nh)][T]*w).sum(1);one=lambda *k:pv(np.isin(lab,k)*1.);lb=dict(lip=one('lip','lip0','lipin'),lipin=np.clip(one('lipin')*1.6-.6,0,1),cave=one('cave'),gum=one('gum'),tongue=one('tongue'),tooth=one('tooth'))
    ru,rl,ein=np.zeros(nh),np.zeros(nh),np.zeros(nh)
    for q in 'lr':
        r=rows[q];o=oo[q];up=np.arange(r.shape[1]);iu=(up>1)&(up<o);
        for k,g in((6,.55),(7,1.),(8,1.)):ru[r[k][iu]]=g;rl[r[k][~iu]]=1.
        ein[r[7:].ravel()]=1.
    lb.update(rimu=pv(ru),riml=np.clip(pv(rl)*1.5-.5,0,1),eyein=pv(ein))
    ear=sm((1.35-EAR.query(P)[0])/.9);noi=noi_(np.random.default_rng(7));sk=np.ones((len(m),3))*FC.SKIN*(1+.014*noi(6,P))[:,None]
    # ears: warm and red inside where the light comes through
    k=ear*np.clip(1.0-S["ao"][m],0,1)*1.7*(.25+.75*sm((-N[:,1]+.25)/.5))*sm((153.0-P[:,2])/3.)*sm((np.abs(P[:,0])-13.4)/1.);k=np.clip(k,0,.72)[:,None];sk=sk*(1-k)+np.array([138,66,46.])*k;k_=np.clip(TR_smp(P)*1.9,0,1)*sm((-N[:,1]+.75)/.5);hd_=hollow(P);k=(.35*ear*sm((hd_-.12)/.75)*sm((-N[:,1]+.55)/.6)*sm((np.abs(P[:,0])-13.6)/.8)*.62)[:,None];sk=sk*(1-k)+np.array([136,68,48.])*k;k=k_[:,None]*.78;sk=sk*(1-k)+np.array([122,56,40.])*k;k=ear*.18;sk=sk*(1-k[:,None])+np.array([188,116,86.])*k[:,None]
    return m,P,N,T,w,pv,lb,ear,sk,noi
SA,SC=sheet('ras.npz'),sheet('rasc.npz')
HA,HC=hood(SA,0),hood(SC,0)
# dots and cheeks on the whole head at once, so no line shows between the sheets
PA=np.r_[HA[1],HC[1]];NA=np.r_[HA[2],HC[2]];sub=np.zeros(len(PA),bool);skn=np.r_[*[np.clip(1-h[6]['lip']-h[6]['cave']-h[6]['gum']-h[6]['tongue']-h[6]['tooth']-h[6]['eyein'],0,1) for h in(HA,HC)]];bal=np.r_[*[h[5](np.char.startswith(lab,'ball')*1.) for h in(HA,HC)]];x,y,z=PA.T;ax=np.abs(x);fr=(y<-3)*(NA[:,1]<-.12)*(skn>.98)*(bal<.01)
rg=np.random.default_rng(12);dn=np.exp(-((x/2.4)**2+((z-146.3)/1.5)**2))*1.5+np.exp(-(((ax-6.4)/2.6)**2+((z-144.7)/1.35)**2))*1.15+.45*np.exp(-(((ax-8.6)/2.2)**2+((z-142.4)/2.2)**2));dn*=sm((ax*0+.0+np.abs(z-np.interp(ax,[3.4,6.4,9.6],[147.6,147.3,147.9]))-.15)/.3)*(z<np.interp(ax,[0,2.6,3.4,9.6,11],[149,149,147.4,147.4,148.6]))
FRK=FC.freckles(PA,NA,dn*fr+1e-12,rg,270,(.06,.20),.28,.8);FRK=np.maximum(FRK,FC.freckles(PA,NA,fr*(np.exp(-(((ax-4)/6.)**2+((z-157.6)/3.2)**2)))*(z>153.6)+1e-12,rg,130,(.05,.13),.25,.55))
CHK=.66*np.exp(-(((ax-8.8)/2.6)**2+((z-142.9)/2.2)**2)**1.1)*sm((-y-2)/3)*skn
G_=np.random.default_rng(5)
def grain(S,m,c):      # fine and even in cm: noise drawn on the surface itself
    im=np.zeros((R,R));im=G_.normal(size=(R,R));a=nd.gaussian_filter(im,.55);b=nd.gaussian_filter(im[::-1],1.15);a/=a.std();b/=b.std();return (.75*a+.5*b)[S['I'][m,0],S['I'][m,1]]
def headcolour(S,h,a,b):
    m,P,N,T,w,pv,lb,ear,sk,noi=h;c=FC.face(P,N,lb,sk,FRK[a:b],CHK[a:b]);f,d=FC.stubble(P,np.clip(ear*1.4,0,1));ea=pv(np.char.startswith(lab,'ball')*1.);g=grain(S,m,0);f=f*(ea<.01)
    big=noi(3.2,P);k=np.clip(f*(1+.05*big),0,1);u=.5*(1+erf(g/1.27));cov=sm((k*1.12-u)/.42+.5)*sm(k/.04);cov=np.maximum(.30*k+cov*.62,k**2.2*.93);top=sm((P[:,2]-150)/14);hc=FC.HAIR*(1+.16*(1-top)+.55*sm((P[:,1]-1)/9)*sm((166-P[:,2])/10))[:,None]*(1+.10*g*(.6+.4*k))[:,None]*np.array([1.,1.,1.]);thin=(1-.10*(1-top));c=c*(1-(cov*thin)[:,None])+hc*(cov*thin)[:,None]
    ro=np.full(len(m),.62);ro=ro*(1-k)+.95*k;L=np.clip(lb['lip']-lb['lipin'],0,1);ro=np.where(L>.5,.46,ro);ro=np.where(lb['tooth']>.5,.30,ro);ro=np.where(np.maximum(lb['gum'],lb['tongue'])>.5,.42,ro)
    out=want(c)
    for q,s in(('l',1),('r',-1)):
        e=pv((lab=='ball'+q)*1.)>.98;out[e]=want(FC.eye(P[e],HD['CJ']*[s,1,1],float(HD['RJ']),s)*1.05);ro[e]=.16
    hh=.016*g*cov*(k>.02)-.03*np.clip(FRK[a:b],0,1)*0;eye=ea>.5;return out,hh,ro,k,eye,lb
n=len(SA['P']);C=np.zeros((n,3));hh=np.zeros(n);RO=np.full(n,.85);P_,V,nr,T,w=SA['P'],SA['V'],SA['nr'],SA['T'],SA['w'];ao=SA['ao'].copy();is_=lambda *a:np.isin(P_,[nm.index(x) for x in a]);noi=noi_(np.random.default_rng(7))
hA=headcolour(SA,HA,0,len(HA[0]));hC=headcolour(SC,HC,len(HA[0]),len(PA));m=HA[0];C[m],hh[m],RO[m]=hA[0],hA[1],hA[2];ao[m[hA[4]]]=1
# ---- skin of the body
sk=is_('arm_l','arm_r','leg','chest','hips','leg_cap');v=V[sk];C[sk]=SK*(1+.014*noi(6,v)+.005*noi(1.6,v))[:,None];RO[sk]=.62;red=np.zeros(n)
for q in 'lr':red+=.55*np.exp(-(np.linalg.norm(V-(H['calf_'+q]+[0,-5.5,0]),axis=1)/3.6)**2)*is_('leg');e=H['lowerarm_'+q];bk=nz(nz(e-H['upperarm_'+q])-nz(H['hand_'+q]-e));red+=.6*np.exp(-(np.linalg.norm(V-(e+bk*4.4),axis=1)/2.8)**2)*is_('arm_'+q)
HK=D['K']['hand'];KH=1.326
for q in 'lr':
    m=np.where(is_('arm_'+q))[0];v=V[m];nn=nr[m];Q='_'+q;M=np.array(HK['M'][q]);HN=H['hand'+Q];up=M[:,2];L=(v-HN)@M;palm=sm((-(nn@up)-.1)/.5)*sm((L[:,0]+.3)/1.2);C[m]*=1+palm[:,None]*np.array([.12,.17,.20])
    hh[m]-=.045*(np.exp(-((L[:,0]+.1)/.10)**2)+.7*np.exp(-((L[:,0]+.75)/.09)**2))*sm((-(nn@up)-.2)/.3)
    kI,kP=np.array(HK['K']['index']),np.array(HK['K']['pinky']);X=(L-kI)@nz(kP-kI)/np.linalg.norm(kP-kI);Y=L[:,0]/HK['K']['middle'][0]
    for cur in(lambda x:.80-.10*x+.10*(x-.5)**2,lambda x:.72-.42*x+.05*np.sin(3*x),lambda x:.80-1.25*np.clip(x,0,.55)**.8):g=np.exp(-((Y-cur(X))/.02)**2)*palm*((X>-.1)&(X<1.05)&(Y<.98));hh[m]-=.05*g;C[m]*=1-.10*g[:,None]
    FN=['thumb','index','middle','ring','pinky'];JJ={f:np.array(HK['J'][f]) for f in FN}
    def dist(J_):
        b=np.full(len(v),1e9)
        for a_,b_ in zip(J_[:-1],J_[1:]):t=np.clip((L-a_)@(b_-a_)/((b_-a_)@(b_-a_)),0,1);b=np.minimum(b,np.linalg.norm(L-a_-np.outer(t,b_-a_),axis=1))
        return b
    DD=np.stack([dist(JJ[f]) for f in FN],1);own=DD.argmin(1)
    for k,f in enumerate(FN):
        J_=JJ[f];fg=(own==k)&(DD[:,k]<1.80);Dd=[nz(J_[i+1]-J_[i]) for i in range(3)];dor=np.array(HK['UP'][f][2]);nl=nn@M;sd=np.cross(Dd[2],dor);x_=(L-J_[2])@Dd[2];y_=(L-J_[2])@sd
        if not fg.any():continue
        e_=x_[fg].max()
        for p_,dj,ud in((J_[1],nz(Dd[0]+Dd[1]),HK['UP'][f][1]),(J_[2],nz(Dd[1]+Dd[2]),HK['UP'][f][2])):
            a_=(L-p_)@dj;top=sm((nl@np.array(ud)-.1)/.5)*fg;bot=sm((-(nl@np.array(ud))-.1)/.5)*fg;red[m]+=.55*np.exp(-(a_/.55)**2)*top;hh[m]+=-.010*np.cos(a_*2*np.pi/.28)*np.exp(-(a_/.36)**2)*top-.045*np.exp(-(a_/.075)**2)*bot
        if f!='thumb':red[m]+=.4*np.exp(-(np.linalg.norm(L-J_[0],axis=1)/1.3)**2)*sm((nn@up-.2)/.5)
        red[m]+=.5*sm((x_/e_-.45)/.5)*fg
        hw=(.46 if f=='thumb' else .37 if f!='pinky' else .31)*KH;x0,x1=e_*.42,e_*.93;xc,hl=(x0+x1)/2,(x1-x0)/2;kk=(np.abs(y_/hw)**2.6+np.abs((x_-xc)/hl)**2.6)**(1/2.6);ds=(1-kk)*hw;on_=sm((nl@dor-.02)/.22)*fg;na=(sm(ds/.11+.5)*on_)[:,None];ri=np.exp(-((ds+.05)/.06)**2)*on_
        moon=sm((x0+.17-x_)/.12)[:,None];fre=sm((x_-(x1-.10))/.11)[:,None];ca=np.array([178,122,98.])*(1-moon*.5)+np.array([190,150,130.])*moon*.5;ca=ca*(1-fre)+np.array([194,164,146.])*fre;C[m]=C[m]*(1-na)+ca*na;red[m]*=1-na[:,0];hh[m]+=.035*na[:,0]-.05*ri*(1-na[:,0]*.5);C[m]*=(1-.16*ri*(1-na[:,0]))[:,None];RO[m]=RO[m]*(1-na[:,0])+.36*na[:,0]
C[sk]*=1-np.clip(red[sk],0,1)[:,None]*np.array([0,.08,.09])
# freckles on shoulders, upper arms, a few on chest and nape
i=np.where(is_('arm_l','arm_r','chest'))[0];p=V[i];sh_=np.minimum(np.linalg.norm(p-(H['upperarm_l']+[2.4,-1.5,1.5]),axis=1),np.linalg.norm(p-(H['upperarm_r']+[-2.4,-1.5,1.5]),axis=1));d=np.exp(-(sh_/6.2)**2)*(nr[i,2]>-.2)*(np.abs(p[:,0])>13)+.14*np.exp(-((p[:,0]/7)**2+((p[:,2]-116)/4.5)**2))*(p[:,1]<0);f=FC.freckles(p,nr[i],d+1e-12,np.random.default_rng(3),230,(.07,.17),.25,.62);C[i]=C[i]*(1-f[:,None])+C[i]*np.array([.70,.56,.46])*f[:,None]
# plain undershorts and undershirt under the clothes, so an open hem shows cloth
A=np.arctan2(V[:,0],-(V[:,1]-2.))
m=is_('hips','leg');z=V[m,2];BL=want([40,62,96])[0];k=(sm((z-60)/.25))[:,None];C[m]=C[m]*(1-k)+BL*.8*k;RO[m]=np.where(k[:,0]>.5,.92,RO[m])
# ---- sando: green cotton, darker trims, one light green stripe across the front
def fold(p,a,b,w,amp,bow=0.,per=None,WIDE=2.5):
    a,b=np.array(a,float),np.array(b,float);q=p-a;w=w*WIDE*1.15;amp=amp*1.25
    if per:q[:,0]=(q[:,0]+per/2)%per-per/2
    d=b-a;L=np.linalg.norm(d);d/=L;t=q@d/L;s=q@np.array([-d[1],d[0]])-bow*4*t*(1-t);k=np.exp(-(s/w)**2)-.55*np.exp(-((s-1.55*w)/(.8*w))**2)-.25*np.exp(-((s+1.6*w)/(.9*w))**2);return amp*k*sm(t/.22)*sm((1-t)/.45)
def still(p,L):
    o=np.zeros(len(p))
    for a,b,c_,w,am in L:
        t=np.linspace(0,1,120)[:,None];a,b,c_=[np.array(q,float) for q in(a,b,c_)];Q=a*(1-t)**2+2*b*t*(1-t)+c_*t*t;d,i=cKDTree(Q).query(p);g=nz(np.gradient(Q,axis=0));k=((p-Q[i])*np.c_[-g[i,1],g[i,0]]).sum(1);e=t[i,0];f=sm(e/.35)*sm((1-e)/.45);o+=am*f*(-np.where(k<0,np.exp(-(k/(w*.30))**2),np.exp(-(k/w)**2))+.55*np.exp(-((k+w*.95)/(w*.55))**2))
    return o
FT=[((15.5,103),(12,92),(1,86.5),1.9,.085),((-15.5,102),(-12,94),(-3,90),1.7,.075),((13,110),(9.5,100),(9,91),1.3,.05),((-12.5,111),(-9.5,103),(-10,94),1.3,.05),((-16,86.5),(-6,81.5),(8,83.5),1.2,.08),((16,85),(9,80.5),(-2,80.2),1.0,.07)]
BT=[((14.5,101),(8,88),(-15,88.5),2.3,.095),((15.5,92),(6,83.5),(-12,84.5),1.6,.085),((-14.5,107),(-11,97),(-12.5,90),1.4,.055),((-15.5,86),(-8,81),(4,80.8),1.0,.07)]
FS=[((-1.5,64.5),(-7,67.5),(-13.5,72),1.3,.10),((1.5,64.5),(7,67.5),(13.5,72),1.3,.10),((-3,62.5),(-9,62.5),(-16,66),1.3,.08),((3,62.5),(9,63),(16,65),1.3,.08),((-5,60),(-9,56),(-10,51),1.2,.06),((5,60),(9,55),(11,51),1.2,.06)]
BS=[((-1.5,65),(-7,68),(-14,69),1.6,.10),((1.5,65),(7,68),(14,70),1.6,.10),((-3,62),(-8,58),(-14,55.5),1.5,.08),((3,62),(8,58.5),(14,56),1.5,.08)]
def lay(v,F_,B_,y0=2.):k=sm((v[:,1]-y0)/3+.5);return still(v[:,[0,2]],F_)*(1-k)+still(v[:,[0,2]],B_)*k
def thread(al,d,w=.055):return np.exp(-(d/w)**2)*sm((np.sin(al*2*np.pi/.62)+.35)/.5)
m=np.where(is_('tank'))[0];v=V[m];c=np.ones((len(m),3))*np.array([98,126,90.])*(1+.010*noi(7,v)+.004*noi(.5,v))[:,None];TV=B['V'][of['tank']:of['tank']+NT];fr_=(nr[m,1]<.25)*(v[:,1]<4.5)
side=sm((np.pi/2+.02-np.abs(A[m]))/.012);z0,z1=95.9,104.9;st=sm((v[:,2]-z0)/.10+.5)*sm((z1-v[:,2])/.10+.5)*side;c=c*(1-st[:,None])+np.array([164,192,118.])*(1+.02*noi(2.,v))[:,None]*st[:,None]
for q in(z0,z1):hh[m]-=.045*np.exp(-((v[:,2]-q)/.09)**2)*side
TF=B['F'][B['FP']==nm.index('tank')]-of['tank'];TF=TF[(TF<NT).all(1)];E=collections.Counter(tuple(sorted(e)) for f in TF for e in zip(f,np.roll(f,-1)));bd=[e for e,c_ in E.items() if c_==1];S=np.concatenate([TV[a]+(TV[b]-TV[a])*np.linspace(0,1,14)[:,None] for a,b in bd]);dd=cKDTree(S).query(v)[0];hem=v[:,2]<79;wd=np.where(hem,2.1,1.95);inn=(T[m]-of['tank']>=NT).any(1)
tr=np.maximum(sm((wd-dd)/.14+.5)*~hem,inn*1.*(v[:,2]>85))[:,None];c=c*(1-tr)+np.array([76,108,66.])*(1+.02*noi(1.2,v))[:,None]*tr;hh[m]+=(-.08*np.exp(-((dd-wd)/.10)**2)+.05*sm((wd-dd)/.25)*~hem);c*=(1-.14*np.exp(-((dd-wd-.06)/.09)**2))[:,None]
al_=np.where(hem,A[m]*18.,v[:,2]+.6*v[:,0]);th_=np.maximum(thread(al_,dd-wd+.22),thread(al_+.3,dd-wd+.52)*hem)*(~inn);c*=(1+.16*th_)[:,None];hh[m]+=.03*th_
stl=lay(v,FT,BT)*sm((dd-wd)/1.2)*(1-.6*st)*~inn;c*=(1+stl)[:,None];hh[m]+=.9*stl
sm_=np.exp(-(((np.abs(A[m])-np.pi/2)*19)/.09)**2)*(v[:,2]<108);hh[m]-=.06*sm_;c*=(1-.12*sm_)[:,None];C[m]=want(c);RO[m]=.93
F9=np.zeros((n,9));r3=np.random.default_rng(3);zi=izm(v[:,2]);K_=14.;PER=2*np.pi*K_;p=np.c_[A[m]*K_,zi];acc=np.zeros((len(m),9))
for r,z in enumerate((90.5,98.)):
    for j in range(2):c_=(-1)**(r+j)*r3.uniform(3.,11.);l=r3.uniform(3.5,7.5);t_=r3.uniform(.4,2.6)*np.sign(c_);acc[:,1]+=fold(p,(c_-l,z-t_),(c_+l,z+t_),r3.uniform(.7,1.2),r3.uniform(.16,.34),-.7,PER);c_=PER/2+(-1)**(r+j)*r3.uniform(1.5,6.5);acc[:,2]+=fold(p,(c_-l,z+.9),(c_+l,z+r3.uniform(.2,1.6)),r3.uniform(.55,.8),r3.uniform(.25,.4),-.9,PER)
for r,s0 in enumerate(np.arange(-PER/2,PER/2,PER/4)+r3.uniform(-3,3,4)):
    z=95+r3.uniform(-3,3);l=r3.uniform(5,11);k=r3.uniform(.45,1.05);w_,a_=r3.uniform(.75,1.5),r3.uniform(.22,.5);c_=s0+r3.uniform(-4.2,4.2);acc[:,3]+=fold(p,(c_-l*.8,z-l*k),(c_+l*.8,z+l*k),w_,a_,.5,PER);acc[:,4]+=fold(p,(-(c_-l*.8),z-l*k),(-(c_+l*.8),z+l*k),w_,a_,-.5,PER)
for S_,ch in((1,5),(-1,6)):
    for s0,dirs in((18.5,(228,246)),(29.5,(-52,-68))):
        for a in dirs:a=np.radians(a+r3.uniform(-5,5));l=r3.uniform(9,14);h0=102.;acc[:,ch]+=fold(p,(S_*(s0+np.cos(a)),h0+np.sin(a)),(S_*(s0+np.cos(a)*l),h0+np.sin(a)*l),r3.uniform(.75,1.05),r3.uniform(.16,.28),r3.uniform(-.7,.9)*S_,PER)
for i in range(9):
    s0=-PER/2+(i+.5+r3.uniform(-.34,.34))*PER/9;l=r3.uniform(6,12);x=fold(p,(s0,83.4),(s0+r3.uniform(-1.2,1.2),83.4+l),r3.uniform(.5,.8),r3.uniform(.14,.26),.3,PER);s1=s0+r3.uniform(-.8,.8);x+=fold(p,(s1,81.2),(s1+r3.uniform(-1.6,1.6),81.2-l*.8),r3.uniform(.5,.9),r3.uniform(.18,.34),-.4,PER);acc[:,0]+=x;acc[:,7]+=.8*x
acc[:,1:5]*=.42;acc[:,[0,5,6,7]]*=.6;acc[:,0]+=.35*(acc[:,5]+acc[:,6])+.2*acc[:,1];zt=v[:,2];acc*=(sm((zt-76.4)/1.8)*.8+.2)[:,None];acc*=(1-sm((zi-112)/6))[:,None];acc*=(1-.8*inn)[:,None];F9[m]=acc
# ---- shorts: blue sport cloth, two white lines along each side as on his sheet, a sewn hem
m=np.where(is_('shorts'))[0];v=V[m];s=np.sign(v[:,0]);x,y,z=v.T;c=np.ones((len(m),3))*np.array([38,62,102.])*(1+.010*noi(7,v)+.004*noi(.5,v))[:,None];ti=T[m]-of['shorts'];fo,m_=SHN['first'],SHN['cols'];NRv=(len(B['V'][B['VP']==nm.index('shorts')])-fo)//2;ring=np.where(ti.min(1)>=fo,((ti-fo)%NRv//m_).min(1),-1);inn=ring>=8
al=np.arctan2((x-12.9*s)*s,-(y-2.5));zz=np.linspace(47,87,41);Vs=B['V'][of['shorts']:of['shorts']+fo+2*NRv];hw=np.array([np.abs(Vs[np.abs(Vs[:,2]-q)<1.8][:,0]).max() for q in zz]);hw=np.convolve(np.pad(hw,2,mode='edge'),np.ones(5)/5,'valid');
def lineat(f):      # where a side line runs: its angle at every height, evened out along the leg, so the line is one calm stripe
    Fs=B['F'][B['FP']==nm.index('shorts')]-of['shorts'];VO=Vs[(Vs[:,0]>9)&(Vs[:,2]>46.4)&((Vs[:,1]>2.5) if f else (Vs[:,1]<=2.5))];o=[]
    for q,h in zip(zz,hw):
        w=np.exp(-((VO[:,2]-q)/2.2)**2-((VO[:,0]-.93*h)/1.1)**2);o.append((w@np.arctan2(VO[:,0]-12.9,-(VO[:,1]-2.5)))/(w.sum()+1e-9) if w.sum()>1e-6 else np.nan)
    o=np.array(o);o=np.interp(zz,zz[~np.isnan(o)],o[~np.isnan(o)]);A_=np.vander((zz-67)/20,3);co=np.linalg.lstsq(A_,o,rcond=None)[0];print('line',np.degrees(o[::8]).round(),'even',np.degrees(A_@co)[::8].round());return np.vander((z-67)/20,3)@co
rr_=np.hypot(np.abs(x)-12.9,y-2.5);u=np.where(y>2.5,al-lineat(1),al-lineat(0))*rr_
ds=u;sd=np.abs(x)>9;k=sm((.72-np.abs(ds))/.08+.5)*sd*~inn;c=c*(1-k[:,None])+np.array([206,214,228.])*(1+.012*noi(2.,v))[:,None]*k[:,None];hh[m]+=.02*k-.05*np.exp(-((np.abs(ds)-.76)/.07)**2)*sd*~inn
def seam(d,on_,w_=.09):
    global c;k=np.exp(-(d/w_)**2)*on_;c=c*(1-.30*k)[:,None];hh[m]+=-.07*k
seam(x,(z>63)*~inn*1.);HT=46.6+.12*np.maximum(np.abs(x)-5,0);d=z-HT-2.9;k=np.exp(-(d/.09)**2)*~inn;hh[m]-=.07*k;c=c*(1-.20*k)[:,None];th_=np.maximum(thread(al*11,d+.22),thread(al*11+.3,d+.52))*~inn;c=c*(1+.22*th_)[:,None];hh[m]+=.03*th_
stl=lay(v,FS,BS,2.5)*sm(d/1.5)*(1-.7*(sd&(np.abs(ds)<.8)))*~inn;c=c*(1+stl)[:,None];hh[m]+=.9*stl;c=np.where(inn[:,None],c*.8,c);C[m]=want(c);RO[m]=.80
acc=np.zeros((len(m),9));q=np.c_[al*11.,z];per=22*np.pi
for i in range(5):c_=-per/2+(i+r3.uniform(.2,.8))*per/5;acc[:,8]+=fold(q,(c_,r3.uniform(66,70)),(c_+r3.uniform(-3,3),r3.uniform(53,57)),r3.uniform(.6,.9),r3.uniform(.2,.32),.6,per)
for a in(-60,-105):a=np.radians(a+r3.uniform(-6,6));acc[:,8]+=fold(q,(-9+np.cos(a)*1.5,67+np.sin(a)*1.5),(-9+np.cos(a)*12,67+np.sin(a)*12),.7,.26,.5,per)
acc[:,0]+=.5*acc[:,8];acc*=(~inn)[:,None]*(sm((z-HT-3.1)/1.5))[:,None];F9[m]=acc;F9=np.clip(F9,-.6,.6)
# ---- slippers: gray soles, green straps
m=np.where(is_('sole_l','sole_r'))[0];z=V[m,2];up=nr[m,2]>.6;c=np.ones((len(m),3))*np.array([128,126,118.]);c=np.where(up[:,None],np.array([146,143,133.]),c);k=np.exp(-((z-1.2)/.22)**2)*~up;c=c*(1-.55*k[:,None])+np.array([92,112,88.])*.55*k[:,None];C[m]=want(c)*(1+.02*noi(1.6,V[m]))[:,None];RO[m]=.82
hh[m]+=.02*np.sin(V[m,0]*2*np.pi/.55)*np.sin(V[m,1]*2*np.pi/.55)*up
m=is_('strap');C[m]=want([92,124,86])*(1+.02*noi(.8,V[m]))[:,None];RO[m]=.6
# ---- to the sheets
def write(S,C,hh,RO,ao,head,F9,cloth,na,nn_,nrg,soft_):
    I=S['I'];n=len(I);k=np.zeros((R,R),bool);k[I[:,0],I[:,1]]=1;dt,(IY,IX_)=nd.distance_transform_edt(~k,return_indices=True);MK=dt<(9 if S is SA else 1e9)
    def put(v,fill):v=v.reshape(n,-1);o=np.zeros((R,R,v.shape[1]),np.float32);o[I[:,0],I[:,1]]=v;return np.where(MK[...,None],o[IY,IX_],np.array(fill,np.float32))
    a=np.clip(ao,0,1);a=a+(1-a)*soft_;sh=.62+.38*np.clip(a/.92,0,1);cav=np.clip(-F9[:,0]/.35,0,1);C=C*(sh*(1-.18*cav))[:,None]*np.where(head[:,None],np.array([1,1,1.])+(1-sh)[:,None]*np.array([.24,.02,-.05]),1);im=put(C,(150,120,100));Image.fromarray(im.clip(0,255).astype(np.uint8)).save(na)
    hb=nd.gaussian_filter(put(F9[:,0]+hh,0.)[...,0],.6);yy,xx=np.mgrid[0:R,0:R];cl=put(cloth*1.,0.)[...,0];hb+=cl*.0045*(np.sin(xx*np.pi/1.5)*np.sin(yy*np.pi/1.5));gy,gx=np.gradient(hb);gy=-gy;TU,Vv,Tt=S['TU'],B['V'],S['TT'];e1,e2=Vv[Tt[:,1]]-Vv[Tt[:,0]],Vv[Tt[:,2]]-Vv[Tt[:,0]];a,b=TU[:,1]-TU[:,0],TU[:,2]-TU[:,0];Dt=a[:,0]*b[:,1]-a[:,1]*b[:,0];Dt=np.where(np.abs(Dt)<1e-14,1e-14,Dt)[:,None];cu=np.linalg.norm((e1*b[:,1:2]-e2*a[:,1:2])/Dt,axis=1)/R;cv=np.linalg.norm((e2*a[:,:1]-e1*b[:,:1])/Dt,axis=1)/R;sc=put(np.c_[np.clip(cu[S['t']],.02,1),np.clip(cv[S['t']],.02,1)],(.11,.11))
    nx,ny=np.clip(-gx/sc[...,0],-1.6,1.6),np.clip(-gy/sc[...,1],-1.6,1.6);N=np.stack([nx,ny,np.ones_like(nx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);Image.fromarray(((N+1)*127.5).round().astype(np.uint8)).save(nn_);Image.fromarray((put(RO,.8)[...,0].clip(0,1)*255).astype(np.uint8)).resize((1024,1024),Image.BOX).save(nrg);return put
def soft(P,lb):      # the face keeps little of the baked shade: no dark spots, the light of the page does the rest
    f=sm((-P[:,1]-1)/5)*sm((P[:,2]-133)/3);ins=np.clip(lb['cave']+lb['gum']+lb['tongue']+lb['tooth']+lb['lipin'],0,1);return np.where(ins>.4,.0,.72*f+.45*(1-f)*sm((P[:,2]-134)/4))
so=np.zeros(n);so[HA[0]]=soft(HA[1],hA[5]);skin=is_('head','arm_l','arm_r','leg','chest','hips','leg_cap');put=write(SA,C,hh,RO,ao,skin,F9,is_('tank','shorts'),'site/a.png','site/n.png','site/r.png',so)
nc=len(SC['P']);write(SC,hC[0],hC[1],hC[2],SC['ao'],np.ones(nc,bool),np.zeros((nc,9)),np.zeros(nc),'site/h.png','site/hn.png','site/hr.png',soft(HC[1],hC[5]))
Wm=nd.gaussian_filter(put(F9[:,1:],0.),(1,1,0));e=np.clip(127.5+Wm/1.0*127.5,0,255).round().astype(np.uint8);half=lambda a:a.reshape(1024,2,1024,2,-1).mean((1,3));e=np.clip(127.5+half(Wm)/1.0*127.5,0,255).round().astype(np.uint8)
for i,c in enumerate(((0,1,2),(3,4,5),(6,7,7))):
    q_=e[...,list(c)].copy()
    if i==2:q_[...,2]=127
    Image.fromarray(q_).save(f'site/w{i}.png')
print('painted')
