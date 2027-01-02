"""Oriang, sheet A: paint of skin, face, hands, feet, cream shirt, purple undershirt, bag and strap. Method of the other heroes"""
import json,pickle,numpy as np
from geo_ import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import film as FM
R=2048;Z=np.load('rasA.npz');B=np.load('sheetA.npz');nm=[str(x) for x in B['parts']];of=dict(zip(nm,B['of']));I=Z['I'].astype(int);P=Z['part'];V=Z['pos'].astype(float);nr=Z['nr'].astype(float);ao=Z['ao'].astype(float);n=len(P);HD=np.load('headj.npz',allow_pickle=True);is_=lambda *a:np.isin(P,[nm.index(x) for x in a])
rng=np.random.default_rng(7);noi=lambda s,q:(lambda a:(a-a.mean())/a.std())(sum(np.sin(q@(rng.normal(size=3)/s)+rng.uniform(0,6.3)) for _ in range(9)))
D=json.load(open('site/oriang.json'));H=dict(zip(D['names'],np.array(D['H'],float)))
T=Z['T'][Z['t']];w=Z['w'].astype(float);pv=lambda A:(A[T]*w).sum(1)
C=np.zeros((n,3));hh=np.zeros(n);RO=np.full(n,.85);GL,LI=1.10,1.35;SK=FM.want(np.array([[171,120,79.]])*GL,LI)[0]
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
        moon=sm((x0+.17-x)/.12)[:,None];fre=sm((x-(x1-.10))/.11)[:,None];ca=np.array([172,114,88.])*(1-moon*.5)+np.array([190,150,130.])*moon*.5;ca=ca*(1-fre)+np.array([194,164,146.])*fre;C[m]=C[m]*(1-na)+ca*na;red[m]*=1-na[:,0];hh[m]+=.035*na[:,0]-.05*ri*(1-na[:,0]*.5);C[m]*=(1-.16*ri*(1-na[:,0]))[:,None];RO[m]=RO[m]*(1-na[:,0])+.36*na[:,0]
C[sk]*=1-np.clip(red[sk],0,1)[:,None]*np.array([0,.08,.09])
# ---- face: colours of her own sheet, looked up at the place where each dot lay when it was traced
import headpaint as HPT
C[is_('arm_l','arm_r','leg')]*=np.array([.945,.905,.86])      # arms and feet in the warm tone of the face
m=np.where(is_('head','chest'))[0];C[m]*=np.exp(.95*HPT.NECK*(sm((V[m,2]-105.)/12.)*(1-sm((V[m,2]-118.2)/2.2))*sm((2.-V[m,1])/5.))[:,None])      # shadow under the chin, one and the same on head and body
hm=is_('head');m=np.where(hm)[0];h0=of['head'];HV=np.zeros((len(B['V']),3));HV[h0:h0+len(HD['V'])]=B['V'][h0:h0+len(HD['V'])];PO_=np.stack([pv(HV[:,k]) for k in range(3)],1)[m];c=FM.want(HPT.face(PO_[None],nr[m][None])[0]*GL,LI)
lu_=c.mean(1);ax_=np.abs(PO_[:,0])
k=.62*np.exp(-(((ax_-4.6)/3.6)**2+((PO_[:,2]-132.4)/2.6)**2)**2)*sm((lu_-50)/22);k=np.maximum(k,.5*np.exp(-((ax_/2.4)**2+((PO_[:,2]-134.2)/3.)**2)**2))*(PO_[:,1]<-5);c=c*(1-k[:,None])+SK*np.array([.96,.93,.90])*k[:,None]      # the lid is round itself, so its painted shadow is only half needed
c=c*(1+sm((62-lu_)/20)[:,None]*np.array([.10,-.02,-.16]))
k=sm((PO_[:,2]-114.5)/3.)[:,None];C[m]=C[m]*(1-k)+c*k;tag=np.array([str(t) for t in HD['tag']])
at=lambda A:pv(np.r_[np.zeros(h0),A,np.zeros(len(B['V'])-h0-len(A))]);EB=np.maximum(at((tag=='balll')*1.),at((tag=='ballr')*1.))>.98
# iris, white and the soft shade on them come straight from the sheet; what lies under the lids goes on from the edge of the opening
SHT=np.asarray(Image.open('t/fs.png').convert('RGB')).astype(float)
EYC=[]
def sheet_eye(P_,old,q):
    k=(tag=='eye'+q)&(HD['row']==4);r=HD['V'][k][:,[0,2]];c0=np.array([5.22 if q=='l' else -5.18,132.6]);a=np.arctan2(r[:,1]-c0[1],r[:,0]-c0[0]);o=np.argsort(a);a=a[o];l=np.hypot(*(r-c0).T)[o]
    d=P_[:,[0,2]]-c0;t=np.arctan2(d[:,1],d[:,0]);L_=np.hypot(*d.T);lim=np.interp(t,np.r_[a-2*np.pi,a,a+2*np.pi],np.tile(l,3))*.95;s=np.minimum(1,lim/np.maximum(L_,1e-6));p=c0+d*s[:,None]
    c=np.stack([nd.map_coordinates(SHT[...,i],[(145-p[:,1])*40-.5,(p[:,0]+15)*40-.5],order=1) for i in range(3)],1);c=FM.want(c*1.06,LI);w_=sm((6.3-L_)/.6)[:,None]*(P_[:,1]<HD['CJ'][1])[:,None];return old*(1-w_)+c*w_
for q,s_ in(('l',1),('r',-1)):
    e=at((tag=='ball'+q)*1.)[m]>.98;c=HPT.eye2(PO_[e][None],HD['CJ']*[s_,1,1],float(HD['RJ']),s_)[0];gl=sm((c.min(1)-225)/20)[:,None]
    # the lids throw a soft shade on the eye: deepest under the upper lid and toward the two corners
    k=(tag=='eye'+q)&(HD['row']==4);r=HD['V'][k][:,[0,2]];c0=np.array([5.22 if q=='l' else -5.18,132.6]);a=np.arctan2(r[:,1]-c0[1],r[:,0]-c0[0]);o=np.argsort(a);a=a[o];l=np.hypot(*(r-c0).T)[o];d=PO_[e][:,[0,2]]-c0;t=np.arctan2(d[:,1],d[:,0]);x_=np.hypot(*d.T);lim=np.interp(t,np.r_[a-2*np.pi,a,a+2*np.pi],np.tile(l,3))
    w_=sm(1-(lim-x_)/.55)*(.20+.26*np.clip(np.sin(t),0,1)+.20*np.abs(np.cos(t))**3);c=c*(1-w_[:,None]*np.array([.85,1.,1.]))
    dk_=1-sm((c.mean(1)-20)/70);C[m[e]]=FM.want(c.clip(0,225),LI)*(1-dk_[:,None]*np.array([.30,.42,.50]))*(1-gl)+np.array([250,248,244.])*gl;RO[m[e]]=.85;ao[m[e]]=1;EYC.append((m[e],C[m[e]].copy()))
# skin at temple and ear lies under the side locks, the scalp under the hair: root colour, strictly behind the face
m=np.where(is_('head'))[0];k=.94*(sm((V[m,1]+3.)/2.2)*sm((V[m,2]-136.)/2.5))[:,None];C[m]=C[m]*(1-k)+np.array([30,26,25.])*k;RO[m]=np.where(k[:,0]>.5,.8,RO[m])
m=np.where(is_('head'))[0];x_,y_,z_=V[m].T;u_=np.abs(x_);G2=lambda cx,cz,sx,sz:np.exp(-((u_-cx)/sx)**2-((z_-cz)/sz)**2)*(y_<-7)      # the soft sheen of the sheet: nose, lips, cheekbones, brow
RO[m]=np.where(RO[m]==.60,np.clip(.56+.16*np.exp(-(u_/2.6)**4-((z_-128.6)/2.)**4)*(y_<-8)-.0*G2(0,132,1.6,2.)-.10*G2(0,123.2,2.6,.55)+.30*np.exp(-(u_/1.3)**4-((z_-132.2)/2.2)**4)*(y_<-8)+.15*G2(3.6,130.6,1.6,.8)+.25*np.exp(-((z_-np.interp(x_,[-4.3,0,2.5,4.9],[124.5,124.0,124.25,125.05]))/.42)**2)*(u_<5.6)*(y_<-8)+.03*G2(5.6,129.8,3.2,1.9)-.07*G2(0,138,5.,3.)-.05*G2(0,120.8,2.6,1.4),.34,.8),RO[m])
RO[m]=np.where(RO[m]>.5,RO[m]+.2*(1-sm((z_-119.5)/2.5))*(RO[m]<.7),RO[m])      # no cold shine in the shadow under the chin
m=np.where(is_('chest'))[0];RO[m]=.74
m=is_('scalp');C[m]=np.array([30,26,25.]);RO[m]=.8;ao[m]=np.maximum(ao[m],.7)
A=np.arctan2(V[:,0],-(V[:,1]-.2))
# dark red cloth on the body inside the trousers, so an open cuff shows no skin above the shin
m=is_('hips','leg');z=V[m,2];k=sm((z-44)/.3)[:,None];C[m]=C[m]*(1-k)+np.array([62,17,17.])*k;RO[m]=np.where(k[:,0]>.5,.92,RO[m])
# ---- feet: nails, folds of the toes, a little red at toes and heel, dust-free sole a little paler
exec(open('feeto.py').read())
# ---- cream shirt
KP=pickle.load(open('parts.pkl','rb'));m=np.where(is_('tank'))[0];v=V[m];c=np.array([213,196,168.])*(1+.010*noi(5,v)+.004*noi(.5,v))[:,None];c+=(noi(9,v)*.25).clip(-1,1)[:,None]*np.array([3,0,-4.]);out_=(T[m]-of['tank']<D['nt']).all(1)
C[m]=c;RO[m]=.93;TV=B['V'][of['tank']:of['tank']+D['nt']];TF=KP['RG'];dash=lambda t:sm((np.sin(t*2*np.pi/.62)+.35)/.35)
for l,wds in((TF['collar'],(1.75,)),(TF['cuff_l'],(1.7,2.05)),(TF['cuff_r'],(1.7,2.05)),(TF['hem'],(1.8,2.15))):
    q=TV[np.r_[l,l[:1]]];S=np.concatenate([a+(b-a)*np.linspace(0,1,12,False)[:,None] for a,b in zip(q[:-1],q[1:])]);dd,ii=cKDTree(S).query(v);pit=1-sm((np.hypot(np.abs(v[:,0])-TV[TF['cuff_l']][TV[TF['cuff_l']][:,2].argmin()][0],v[:,2]-TV[TF['cuff_l']][:,2].min())-2.5)/3.5) if l is not TF['hem'] and l is not TF['collar'] else 0*dd;t_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))][ii]
    for wd in wds:k=np.exp(-((dd-wd)/.07)**2)*dash(t_)*out_*(1-pit);C[m]=C[m]*(1-.55*k)[:,None]+np.array([176,140,104.])*.55*k[:,None];hh[m]+=-.05*np.exp(-((dd-wd)/.14)**2)*out_*(1-pit)
    k=np.exp(-((dd-wds[-1]-.25)/.16)**2)*out_*(1-pit);C[m]*=(1-.13*k)[:,None];hh[m]+=-.05*k+.04*sm((wds[0]-dd)/.3)*out_
# ---- purple undershirt
m=np.where(is_('pcol','psl_l','psl_r'))[0];v=V[m];C[m]=np.array([86,27,52.])*(1+.03*noi(3,v)+.02*noi(.4,v))[:,None];RO[m]=.92;hi=sm((ao[m]-.75)/.25)[:,None];C[m]=C[m]*(1+.18*hi)
m=np.where(is_('pcol'))[0];U0=KP['P']['pcol'][0];nq=56;r_=(T[m]-of['pcol'])//nq;r_=(r_*w[m]).sum(1);k=np.exp(-((r_-2.35)/.10)**2);C[m]*=(1-.22*k)[:,None];hh[m]-=.05*k
# ---- black leather bag, dark strap
BG=KP['BAG'];tag=np.asarray(BG['tag']);fo=np.where(np.arange(len(B['F']))>=0,0,0);bf=np.where(B['FP']==nm.index('bag'))[0];ftag=np.zeros(len(B['F']),int);ftag[bf]=tag[:len(bf)];q4=np.where(B['F'][:,3]>=0)[0];tt=np.r_[ftag,ftag[q4]][Z['t']]
m=np.where(is_('bag'))[0];v=V[m];g=tt[m];lo_=(v-BG['cen'])@np.asarray(BG['R']);c=np.array([25,26,30.])*(1+.05*noi(2.5,v)+.03*noi(.3,v))[:,None];edge=sm((ao[m]-.80)/.2);c=c+(np.array([50,52,58.])-c)*(.35*edge)[:,None];c=np.where((g==2)[:,None],np.array([150,148,144.]),c);c=np.where((g==3)[:,None],np.array([21,21,25.]),c)
C[m]=c;RO[m]=np.where(g==2,.34,.56);hh[m]+=.006*noi(.16,v)*(g!=2)
m=np.where(is_('strap_b'))[0];v=V[m];ti=(T[m]-of['strap_b'])%8;a=np.array([-1,-1,-.72,.72,1,1,.72,-.72])[ti];a=(a*w[m]).sum(1);C[m]=np.array([33,33,34.])*(1+.03*noi(1.5,v)+.03*noi(.25,v))[:,None];RO[m]=.72;k=np.exp(-((np.abs(a)-.68)/.07)**2);C[m]*=(1+.22*k)[:,None];hh[m]-=.03*k
# the purple shirt goes on under the light one: all of the chest below its collar, and the arm inside the sleeve
co=V[is_('pcol')];ca=np.arctan2(co[:,0],-(co[:,1]-.2));B_=np.linspace(-np.pi,np.pi,25);cz=np.array([np.median(co[np.abs(np.angle(np.exp(1j*(ca-b))))<.25][:,2]) for b in B_]);va=np.arctan2(V[:,0],-(V[:,1]-.2))
und=(is_('chest')&(V[:,2]<np.interp(va,B_,cz)-5.5*sm((V[:,1]+5.)/4.)))      # at the back the line lies deeper, so a bent neck shows calm skin inside the collar
LN_=np.interp(va,B_,cz)-5.5*sm((V[:,1]+5.)/4.)
und=und|(is_('arm_l','arm_r')&(np.abs(V[:,0])<24.5)&(V[:,2]>94))
C[und]=FM.wantf(np.tile(np.array([72,24,42.]),(und.sum(),1)),1.45)*.8
m=~sk;C[m]=FM.wantf(C[m].clip(2,247),1.45);C[is_('scalp')]=np.array([30,26,25.])
# ---- folds, the same nine sets as on the first hero
WIDE=2.5
def fold(p,a,b,w,amp,bow=0.,per=None):
    a,b=np.array(a,float),np.array(b,float);q=p-a;w=w*WIDE*1.15;amp=amp*1.25
    if per:q[:,0]=(q[:,0]+per/2)%per-per/2
    d=b-a;L=np.linalg.norm(d);d/=L;t=q@d/L;s=q@np.array([-d[1],d[0]])-bow*4*t*(1-t);k=np.exp(-(s/w)**2)-.55*np.exp(-((s-1.55*w)/(.8*w))**2)-.25*np.exp(-((s+1.6*w)/(.9*w))**2);return amp*k*sm(t/.22)*sm((1-t)/.45)
F9=np.zeros((n,9));r3=np.random.default_rng(3);m=np.where(is_('tank'))[0];v=V[m];ph=A[m];K_=14.5;PER=2*np.pi*K_;p=np.c_[ph*K_,v[:,2]];acc=np.zeros((len(m),9))
for r,z in enumerate((86.,93.)):
    for j in range(2):c=(-1)**(r+j)*r3.uniform(3.,11.);l=r3.uniform(3.5,7.5);t_=r3.uniform(.4,2.6)*np.sign(c);acc[:,1]+=fold(p,(c-l,z-t_),(c+l,z+t_),r3.uniform(.7,1.2),r3.uniform(.16,.34),-.7,PER);c=PER/2+(-1)**(r+j)*r3.uniform(1.5,6.5);acc[:,2]+=fold(p,(c-l,z+.9),(c+l,z+r3.uniform(.2,1.6)),r3.uniform(.55,.8),r3.uniform(.25,.4),-.9,PER)
for r,s0 in enumerate(np.arange(-PER/2,PER/2,PER/4)+r3.uniform(-3,3,4)):
    for j in range(1):z=90+j*10.5+r3.uniform(-3,3);l=r3.uniform(4,9);k=r3.uniform(.45,1.05);w_,a_=r3.uniform(.75,1.5),r3.uniform(.22,.5);c=s0+r3.uniform(-4.2,4.2)+j*3.5;acc[:,3]+=fold(p,(c-l*.8,z-l*k),(c+l*.8,z+l*k),w_,a_,.5,PER);acc[:,4]+=fold(p,(-(c-l*.8),z-l*k),(-(c+l*.8),z+l*k),w_,a_,-.5,PER)
for S,ch in((1,5),(-1,6)):
    for s0,dirs in((16.0,(228,246)),(24.5,(-52,-68))):
        for a in dirs:a=np.radians(a+r3.uniform(-5,5));l=r3.uniform(9,14);h0=96.;acc[:,ch]+=fold(p,(S*(s0+np.cos(a)),h0+np.sin(a)),(S*(s0+np.cos(a)*l),h0+np.sin(a)*l),r3.uniform(.75,1.05),r3.uniform(.16,.28),r3.uniform(-.7,.9)*S,PER)
# the rope gathers the cloth: short upright folds above and under it, always there; they grow with the hips
for i in range(9):
    s0=-PER/2+(i+.5+r3.uniform(-.34,.34))*PER/9;l=r3.uniform(6,12);x=fold(p,(s0,79.3),(s0+r3.uniform(-1.2,1.2),79.3+l),r3.uniform(.5,.8),r3.uniform(.14,.26),.3,PER);s1=s0+r3.uniform(-.8,.8);x+=fold(p,(s1,76.9),(s1+r3.uniform(-1.6,1.6),76.9-l*.5),r3.uniform(.5,.9),r3.uniform(.18,.34),-.4,PER);acc[:,0]+=x;acc[:,7]+=.8*x
# the calm folds of the sheet, always there: pulls from both shoulders and armpits, slack over the hem, front and back
for a_,b_,w_,h_,bo in(((-13.5,106),(-6.5,82),1.0,.46,1.2),((-10.,104),(-2.5,84),.8,.34,.9),((-15.5,98),(-9.5,80),.9,.38,-.8),((13.,105),(10.,84),.9,.40,-1.),((16.,98),(12.,80),.8,.34,.8),((-13.,84),(-1.5,77.5),.8,.40,-.8),((-6.,81),(6.,76.),.7,.34,-.7),((11.,84),(2.,78),.7,.34,.7),
  ((PER/2-12,106),(PER/2-6,84),.95,.42,-1.),((PER/2+12,106),(PER/2+7,84),.95,.42,1.),((PER/2-10,83),(PER/2+1,77),.8,.38,-.8),((PER/2+12,82),(PER/2+2,76.5),.7,.34,.7),((PER/2-6,111),(PER/2+6,110),.9,.26,-1.6)):acc[:,0]+=fold(p,a_,b_,w_*.62,h_,bo,PER)
acc[:,0]+=.35*(acc[:,5]+acc[:,6])+.2*acc[:,1];zt=v[:,2];lo=71.4;acc*=(sm((zt-lo-.2)/1.8)*.8+.2)[:,None];acc*=(1-sm((zt-104)/6))[:,None];F9[m]=acc
F9=np.clip(F9,-.6,.6)*.8
k=np.zeros((R,R),bool);k[I[:,0],I[:,1]]=1;dt,(IY,IX_)=nd.distance_transform_edt(~k,return_indices=True);MK=dt<9
def put(v,fill):v=v.reshape(n,-1);o=np.zeros((R,R,v.shape[1]),np.float32);o[I[:,0],I[:,1]]=v;return np.where(MK[...,None],o[IY,IX_],np.array(fill,np.float32))
AOs=np.clip(ao,0,1);soft=hm*sm((-V[:,1]+1)/8.5)*sm((V[:,2]-120)/3);AOs=AOs+(1-AOs)*.80*soft;er=hm*sm((V[:,2]-126)/3)*sm((V[:,1]+6)/2);AOs=np.maximum(AOs,.74*er);AOs=AOs+np.maximum(.72-AOs,0)*is_('head','chest')*(1-sm((V[:,2]-113.)/7.));nz_=hm*np.exp(-(V[:,0]/2.9)**4-((V[:,2]-128.)/1.9)**4)*(V[:,1]<-8);AOs=AOs+(1-AOs)*.9*nz_;AOs=np.where(is_('scalp'),np.maximum(AOs,.66),AOs);sh=np.where(sk,.62+.38*np.clip(AOs/.92,0,1),.78+.22*np.clip(AOs/.92,0,1))
cav=np.clip(-F9[:,0]/.30,0,1);ridge_=np.clip(F9[:,0]/.35,0,1)
# valleys and backs of the real folds: how far the cloth lies under or over its own smooth form
def relief(nm_,it,wd):
    i0=of[nm_];X=B['V'][i0:i0+len(KP['P'][nm_][0])];F_=np.asarray(KP['P'][nm_][1]);import scipy.sparse as sp;e=np.r_[F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,3]],F_[:,[3,0]]];e=np.r_[e,e[:,::-1]];A_=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(X),)*2).tocsr();A_.data[:]=1;A_=sp.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_;Y=X.copy()
    for _ in range(it):Y=.4*Y+.6*(A_@Y)
    m=np.where(is_(nm_))[0];ti=T[m]-i0;ok=(ti>=0).all(1)&(ti<len(X)).all(1);ti=np.where(ok[:,None],ti,0);D=X-Y;d=(D[ti]*w[m][...,None]).sum(1);return m,np.where(ok,(d*nr[m]).sum(1),0)/wd
for s_ in('psl_l','psl_r'):m,q=relief(s_,14,.55);C[m]*=(1+.16*sm(q))[:,None]*(1-sm(-q)[:,None]*np.array([.15,.20,.16]))      # soft plum shade in the folds, never black: a bent arm pulls them wide open
# long soft creases of the shirt, traced from the sheet (cm round the body from the front middle, height): pulls from the armpits, slack that slants down to the hem. A soft dark line with a light edge beside it
m=np.where(is_('tank'))[0];v=V[m];p=np.c_[A[m]*14.5,v[:,2]];PR_=2*np.pi*14.5;H2=PR_/2;cr=np.zeros(len(m));lg=np.zeros(len(m))
CR=[(-17,97,-9,81,.55,.8,1.2),(-14.5,103,-7,86,.5,.6,1.),(-20,88,-4,80.4,.5,.9,-1.),(-19,84,2,80,.45,.7,-.8),(-20,77,0,73.6,.5,1.,-.8),(-12,76.6,8,72.8,.45,.8,-.7),(17,98,11,82,.55,.7,-1.),(20,86,7,80.6,.5,.7,.8),(19,77,6,73.4,.45,.8,.6),(-4,104,-1.5,90,.45,.35,.6),(5,102,3.5,88,.45,.35,-.6)]
CR+=[(H2-x0*s_,z0,H2-x1*s_,z1,w_,d_,b_*s_) for s_ in(1,) for x0,z0,x1,z1,w_,d_,b_ in CR]
for x0,z0,x1,z1,w_,d_,b_ in CR:
    qx=p[:,0]-x0;qx=(qx+PR_/2)%PR_-PR_/2;dx=x1-x0;dz=z1-z0;L_=np.hypot(dx,dz);dx,dz=dx/L_,dz/L_;t_=(qx*dx+(p[:,1]-z0)*dz)/L_;s_=(p[:,1]-z0)*dx-qx*dz-b_*4*t_*(1-t_);s_=s_*np.sign(dx);tp=sm(t_/.3)*sm((1-t_)/.45)*d_;cr=np.maximum(cr,tp*np.exp(-(s_/(w_*(.5+1.3*np.clip(t_,0,1))))**2));lg=np.maximum(lg,tp*np.exp(-((s_-1.5*w_)/(w_*1.1))**2))
off_=(1-sm((1.6-np.abs(v[:,2]-78.3))/.8));C[m]*=1-(cr*off_)[:,None]*np.array([.08,.10,.12]);C[m]=C[m]*(1+.03*(lg*(1-cr)*off_))[:,None]
C=C*(1+.05*ridge_)[:,None];C*=(sh*(1-.36*cav*(~is_('tank'))-.12*cav*is_('tank')))[:,None]*np.where(sk[:,None],np.array([1,1,1.])+(1-sh)[:,None]*np.array([.24,.02,-.05]),1)
for cx,cz in((4.95,125.10),(-4.15,124.62)):      # no dark tick at the corners of the mouth: there the lips run out into plain skin
    S=np.sign(cx);q=is_('head')&(V[:,1]<-8.5);dx=(V[:,0]-cx)*S;d=np.hypot(dx+.1,(V[:,2]-cz-.05)/1.1);dz_=V[:,2]-cz;ring=np.where(q&(d>1.75)&(d<2.15)&((dx>.2)|(np.abs(dz_)>1.5)))[0];ring=ring[::max(1,len(ring)//500)];zo=np.where(q&(d<1.8))[0];wt=1/(((V[zo][:,None]-V[ring][None])**2).sum(-1)+.02)**1.5;cs=C.copy();cs[zo]=wt@C[ring]/wt.sum(1)[:,None]      # filled from the skin all round, so it has the same light;lip=np.hypot(np.minimum(dx+.55,0),0*dx)
    g=(q*sm((1.75-d)/.8)*sm((dx+1.35)/.8))[:,None];hh*=1-g[:,0]
    cl_=HD['V'][(HD['tag']=='mouth')&(HD['row']==2)&(HD['V'][:,0]*S>3.2)];oz=np.argsort(cl_[:,0]*S);cl_=cl_[oz];lz=np.interp(V[:,0]*S,cl_[:,0]*S,nd.gaussian_filter1d(cl_[:,2],1.2,mode='nearest'))      # the crease itself stays a soft brown line that fades out at the corner, no pale speck
    e_=q*np.exp(-(np.abs(V[:,2]-lz)/.20)**2)*sm((.42-dx)/.5)*sm((dx+1.7)/.8);pass
# where hair lies on the skin it throws a narrow warm shadow, as on the sheet. Without it the hair floats like a cap
HSK=1.15;HQ=np.load('ha_q.npz');hc=HQ['V'][HQ['F'][:,:4].clip(0)];hc=np.concatenate([hc.mean(1)]+[.5*(hc[:,a_]+hc[:,(a_+1)%4]) for a_ in range(4)]+[HQ['V']]);m=np.where(is_('head')&(V[:,2]>122))[0];from scipy.spatial import cKDTree as KT_
d_=KT_(hc).query(V[m],workers=-1,distance_upper_bound=4.)[0];eye_=np.exp(-((np.abs(V[m,0])-5.4)/3.4)**4-((V[m,2]-132.5)/2.2)**4)*(V[m,1]<-7);pass
HSH=np.load('hsh.npy');m=np.where(is_('head','chest'))[0];s_=sm((HSH[m]-.05)/.85)*np.where((np.abs(V[m,0])<8.)&(V[m,1]<-6),sm((V[m,2]-132.6)/2.),1)*(1-.55*np.exp(-((np.abs(V[m,0])-5.4)/3.2)**4-((V[m,2]-132.2)/2.)**4)*(V[m,1]<-7));HS_=np.exp(-HSK*s_[:,None]*np.array([.68,.79,.80]));C[m]*=HS_;HSA=np.ones((n,3));HSA[m]=HS_;RO[m]=RO[m]+(.97-RO[m])*np.clip(s_*1.6,0,1)*.5      # no cold shine on skin in the shade of the hair
m=np.where(is_('head')&(V[:,1]<-9))[0];lx_=np.interp(V[m,0],[-4.15,-3.5,-3,-2,-1,0,1,2,3,4,4.5,4.95],[124.62,124.5,124.4,124.17,124.06,124.02,124.1,124.3,124.5,124.76,124.95,125.1]);en_=sm((np.abs(V[m,0]-.4)-2.6)/1.2);k=np.exp(-((V[m,2]-lx_+.07+.08*en_)/(.13+.10*en_))**2)*sm((V[m,0]+4.8)/.6)*sm((5.4-V[m,0])/.6);C[m]*=1-k[:,None]*(np.array([.34,.46,.48])*(1-en_[:,None])+np.array([.22,.24,.25])*en_[:,None])      # the edge of the lower lip looks up into the light: no white line there
# the last word has the eye: tonemap.py compares her face in the game with the sheet, dot by dot, and what still differs goes in here
import os
if os.path.exists('tone.npy'):
    TN_=np.load('tone.npy');m=np.where(is_('head'))[0];P_=np.stack([pv(HV[:,k]) for k in range(3)],1)[m];g=np.stack([nd.map_coordinates(TN_[...,i],[((145-P_[:,2])*20-.5),((P_[:,0]+15)*20-.5)],order=1,mode='nearest') for i in range(3)],1);w_=np.maximum(sm((-nr[m,1]-.12)/.55),sm((7.6-np.abs(P_[:,0]))/1.5)*sm((P_[:,2]-120.5)/1.5)*sm((-P_[:,1]-7.)/2.5))*sm((-P_[:,1]-5.)/2.)*sm((P_[:,2]-118.7)/1.2)*(1-sm((np.abs(P_[:,0])-8.9)/1.4))*(1-.75*sm((P_[:,2]-137.2)/1.8));g0=np.load('tone0.npy');sk2=is_('head','chest','arm_l','arm_r','leg')&~und;y_=V[m,1];kb=sm((6.-y_)/6.);C[sk2&~is_('head')]*=np.exp(g0)
    sd_=(sm((nr[m,1]+.75)/.5)*sm((P_[:,2]-117.5)/3.)*kb*(np.abs(P_[:,0])<11))[:,None];C[m]*=1+sd_*np.array([-.07,-.03,.0])      # the sides of the face as warm as the front, not redder
    C[m]*=np.exp(g0*kb[:,None]+(g-g0)*w_[:,None])      # the mean tone goes on over the whole head, neck, arms and feet; only the finer part ends where the front view ends
# sides, ears and neck: matched from all sides by around.py, so the front of the face is no mask
if os.path.exists('around.npz'):
    A_=np.load('around.npz');m=np.where(is_('head','chest')&~und&(V[:,2]>104))[0];q_=((V[m]-A_['O'])/A_['h']).T;g_=np.stack([nd.map_coordinates(A_['G'][...,i],q_,order=1,mode='nearest') for i in range(3)],1);a_=g_.mean(1,keepdims=True);rt_=HPT.root(V[m])*is_('head')[m];g_=a_*(1-sm(rt_/.55))[:,None]+np.clip(g_-a_,-.22,.22)*(1-sm(rt_/.12))[:,None];C[m]*=np.exp(g_);np.save('hs_.npy',np.where(is_('head','chest'),1,0).astype(np.int8))
    # head and body are two sheets of skin that meet on the neck: the body takes the tone of the head right at the seam, direction by direction, fading downward
    _az=np.arctan2(V[:,0],-(V[:,1]-0.));_c=np.linspace(-np.pi,np.pi,49);_hd,_ch=is_('head'),is_('chest')&~und;_tz=[];_rt=[]
    for q in _c:
        nb=np.abs(np.angle(np.exp(1j*(_az-q))))<.16;z1=np.quantile(V[nb&_hd&(V[:,2]<121),2],.01) if (nb&_hd&(V[:,2]<121)).any() else np.nan
        h_,b_=nb&_hd&(V[:,2]<z1+.9),nb&_ch&(V[:,2]>z1-.9);ok=h_.sum()>8 and b_.sum()>8;_tz.append(z1 if ok else np.nan);_rt.append(np.log(np.median(C[h_],0)/np.median(C[b_],0)) if ok else [np.nan]*3)
    _tz,_rt=np.array(_tz),np.array(_rt);g_=np.isfinite(_tz);print('seam of the neck: directions',g_.sum(),'of 49, off by',np.abs(np.exp(_rt[g_])-1).max(0).round(2));_rt=np.stack([nd.gaussian_filter1d(np.interp(_c,_c[g_],_rt[g_,k]),1.,mode='wrap') for k in range(3)],1);_tz=np.interp(_c,_c[g_],_tz[g_])
    m=np.where(_ch)[0];f_=1-.5*sm((np.interp(_az[m],_c,_tz)-V[m,2])/8.);C[m]*=np.exp(np.stack([np.interp(_az[m],_c,_rt[:,k]) for k in range(3)],1).clip(-.3,.3)*f_[:,None]);RO[m]=np.median(RO[_hd&(V[:,2]<119)])
    # the skin inside the collar takes the tone of the neck right above its line, direction by direction, so a bent neck shows no band
    _az=np.arctan2(V[:,0],-(V[:,1]-0.));_ln=LN_;_hi=np.where(is_('head','chest')&~und&(V[:,2]<_ln+1.6)&(V[:,2]>_ln+.3))[0];_lo=np.where(is_('chest')&und&~((V[:,2]<100)|((np.abs(V[:,0])>10.5)&(V[:,2]<107))))[0];_c=np.linspace(-np.pi,np.pi,49)
    _r=np.array([[np.median(C[_hi[np.abs(np.angle(np.exp(1j*(_az[_hi]-q))))<.3]],0)] for q in _c])[:,0];_r=nd.gaussian_filter1d(_r[:-1],1.5,axis=0,mode='wrap');_r=np.r_[_r,_r[:1]];print('inside the collar, was',np.median(C[_lo],0).round(3),'neck above',np.median(_r,0).round(3))
    C[_lo]=np.stack([np.interp(_az[_lo],_c,_r[:,k]) for k in range(3)],1)
    for _A in(RO,ao):_A[_lo]=np.median(_A[_hi])
# the last word at the line of the lips toward the corners: never lighter than the warm shade there, whatever the loops say
m=np.where(is_('head')&(V[:,1]<-9)&(np.abs(V[:,2]-124.5)<1.2)&(np.abs(V[:,0]-.4)<5.3))[0];lx_=np.interp(V[m,0],[-4.15,-3.5,-3,-2,-1,0,1,2,3,4,4.5,4.95],[124.62,124.5,124.4,124.17,124.06,124.02,124.1,124.3,124.5,124.76,124.95,125.1]);dz_=V[m,2]-lx_;cx_=np.abs(V[m,0]-.4);ref=np.median(C[m][(np.abs(dz_+.5)<.08)&(cx_>3.4)&(cx_<4.3)],0);lm_=ref*np.array([.66,.60,.58]);w_=(sm((.20-np.abs(dz_+.04))/.09)*sm((cx_-2.3)/.9)*sm((5.0-cx_)/.5))[:,None];C[m]=C[m]*(1-w_)+np.minimum(C[m],lm_)*w_
# the same recipe as the first four: painted light and shadow go out of the skin, the lines stay (family.py)
import family as FA
for e_,c_ in EYC:C[e_]=c_      # the eyes are drawn: no correction of the skin acts on them
q=np.where(sk&~und)[0];dk=np.zeros(n);mh=is_('head');dk[mh]=np.maximum(sm(HPT.root(V[mh])/.5),sm((V[mh,1]+3.)/2.2)*sm((V[mh,2]-136.)/2.5));PO2=V.copy();PO2[mh]=np.stack([pv(HV[:,k]) for k in range(3)],1)[mh]
q=q[~EB[q]&~is_('leg','hips')[q]|(is_('leg')[q]&(V[q,2]<44))];nail=RO[q]<.5;C0=C[q].copy();C[q]=FA.flat(C[q]/HSA[q],V[q],PO2[q],mh[q],dk[q])*HSA[q]**float(os.environ.get('HSF','.55'));print('skin',np.median(C[q],0).round(),'was',np.median(C0,0).round());FLESH=q
im=put(C,(150,120,100));Image.fromarray(im.clip(0,255).astype(np.uint8)).save('site/a.png')
Wm=nd.gaussian_filter(put(F9[:,1:],0.),(1,1,0));enc=lambda a:np.clip(127.5+a/.6*127.5,0,255).round().astype(np.uint8);half=lambda a:a.reshape(1024,2,1024,2,-1).mean((1,3));e=enc(half(Wm))
for i,c in enumerate(((0,1,2),(3,4,5),(6,7,7))):
    q_=e[...,list(c)].copy()
    if i==2:q_[...,2]=127      # this layer belongs to crunch.py: run it now, a bake empties it
    Image.fromarray(q_).save(f'site/w{i}.png')
hb=nd.gaussian_filter(put(F9[:,0]+hh,0.)[...,0],.6)
# weave of the cloth in the sheet itself: threads of 4 dots, very low
yy,xx=np.mgrid[0:R,0:R];cl=put((is_('tank','pcol','psl_l','psl_r'))*1.,0.)[...,0];hb+=cl*.0045*(np.sin(xx*np.pi/1.5)*np.sin(yy*np.pi/1.5))
gy,gx=np.gradient(hb);gy=-gy;TU=Z['TU'];Vv=B['V'];Tt=Z['T'];e1,e2=Vv[Tt[:,1]]-Vv[Tt[:,0]],Vv[Tt[:,2]]-Vv[Tt[:,0]];a,b=TU[:,1]-TU[:,0],TU[:,2]-TU[:,0];Dt=a[:,0]*b[:,1]-a[:,1]*b[:,0];Dt=np.where(np.abs(Dt)<1e-14,1e-14,Dt)[:,None];cu=np.linalg.norm((e1*b[:,1:2]-e2*a[:,1:2])/Dt,axis=1)/R;cv=np.linalg.norm((e2*a[:,:1]-e1*b[:,:1])/Dt,axis=1)/R;sc=put(np.c_[np.clip(cu[Z['t']],.02,1),np.clip(cv[Z['t']],.02,1)],(.11,.11))
nx,ny=np.clip(-gx/sc[...,0],-1.6,1.6),np.clip(-gy/sc[...,1],-1.6,1.6);N=np.stack([nx,ny,np.ones_like(nx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);Image.fromarray(((N+1)*127.5).round().astype(np.uint8)).save('site/n.png')
Image.fromarray((put(RO,.8)[...,0].clip(0,1)*255).astype(np.uint8)).resize((1024,1024),Image.BOX).save('site/r.png')
print('painted A')
