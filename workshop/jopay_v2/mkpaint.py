"""makes paintk.py: Jopay's own paint. Hands, denim threads, pockets and the way to the sheet are the same method as on Inggo"""
s=open('/home/user/characters4kalyeah/workshop/inggo/work/painti.py').read()
def cut(a,b):i=s.index(a);return s[i:s.index(b,i)]
head='''"""Jopay: paint of skin, face, tee with its print, denim, strap, rubber bands and slippers. Written by mkpaint.py"""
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
'''
hands=cut("# ---- hands","# ---- face").replace("KH=1.30","KH=D['K']['size']").replace("[214,150,122.]","[178,122,98.]").replace("[228,184,162.]","[190,150,130.]").replace("[232,200,180.]","[194,164,146.]")
mid='''C[sk]*=1-np.clip(red[sk],0,1)[:,None]*np.array([0,.08,.09])
# ---- face: colours of her own sheet, looked up at the place where each dot lay when it was traced
import headpaint as HPT
hm=is_('head');m=np.where(hm)[0];h0=of['head'];HV=np.zeros((len(B['V']),3));HV[h0:h0+len(HD['V'])]=HD['V'];PO_=np.stack([pv(HV[:,k]) for k in range(3)],1)[m];c=FM.want(HPT.face(PO_[None],nr[m][None])[0]*GL,LI)
lu_=c.mean(1);ax_=np.abs(PO_[:,0])
k=.62*np.exp(-(((ax_-4.6)/3.6)**2+((PO_[:,2]-157.4)/2.6)**2)**2)*sm((lu_-50)/22);k=np.maximum(k,.5*np.exp(-((ax_/2.4)**2+((PO_[:,2]-159.5)/3.)**2)**2))*(PO_[:,1]<-5);c=c*(1-k[:,None])+SK*np.array([.96,.93,.90])*k[:,None]      # the lid is round itself, so its painted shadow is only half needed
c=c*(1+sm((62-lu_)/20)[:,None]*np.array([.10,-.02,-.16]))
for x_,z_ in((-5.35,148.35),(5.6,149.75)):k=(.75*np.exp(-(((PO_[:,0]-x_)/.75)**2+((PO_[:,2]-z_)/.75)**2)**2)*(PO_[:,1]<-5))[:,None];c=c*(1-k)+SK*np.array([.90,.84,.80])*k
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
'''
defs=cut("def line(d,t","bk_=v[:,1]>1")
mid2='''bk_=v[:,1]>1;ft_=v[:,1]<-2
sd_=(np.abs(al)-np.pi/2)*9;ons=(~cu)*(al>0);seam(np.where(ons,sd_,9),1.);line(np.where(ons,sd_-.45,9),z)
sa=(np.abs(al)-np.pi/2)*9.8;k=np.exp(-(np.maximum(np.abs(sa)-.42,0)/.10)**2)*cu;hh[m]+=.07*k;c=c*(1+.10*k)[:,None]
HT=SHN['z'][1]+(np.abs(X)-3.2)/18.4*2.3;hm_=np.where(cu,HT-z,9);line(hm_-.7,al*9.8,.075,.8);line(hm_-1.02,al*9.8,.075,.8)
c=c*(1-.30*np.exp(-np.clip(z-HT,0,9)/.45)*(~cu)*(z>HT-.4))[:,None]      # the cuff throws a small shade
seam(np.where(bk_&(z>70),X,9),1.);line(np.where(bk_&(z>70),X-.42,9),z)
seam(np.where(ft_&(z>70),X,9),1.);fx=np.interp(z,[73.5,74.4,76,78],[.2,1.35,2.0,2.1]);line(np.where(ft_&(z>73.5),X-fx,9),z,.08);line(np.where(ft_&(z>73.5),X-fx+.38,9),z,.08)
pk_=np.abs(X)-np.interp(z,[73.,76.,79.,82.],[18.0,15.6,13.4,12.0]);seam(np.where(ft_&(z>73.),pk_,9),1.);line(np.where(ft_&(z>73.),pk_+.45,9),z)
PK=np.load('pocket.npz');s_=np.interp(np.abs(X),PK["g"],PK["s"])
'''
pok=cut("PO=np.array([(-4.6,0)","ch=np.where((rg_>=11)").replace("z-71.7","z-CZ_").replace("s_-8.0","s_-CU_")
pok2=cut("C[m]=c;RO[m]=.92\n# the back pockets","# goggles, strap").replace("[43,62,90.]","[47,72,98.]").replace("[86,107,136.]","[88,118,146.]").replace("[101,121,148.]","[88,120,150.]")
mid3='''# ---- strap of the bag, rubber bands, slippers
m=np.where(is_('strap_b'))[0];v=V[m];C[m]=np.array([232,228,232.])*(1+.012*noi(2,v))[:,None];RO[m]=.7;ti=(T[m]-of['strap_b'])%9;a=np.array([-1,-.93,-.45,0,.45,.93,1,.6,-.6])[ti];a=(a*w[m]).sum(1)*1.75;k=np.exp(-((np.abs(a)-1.30)/.06)**2);C[m]*=(1-.14*k)[:,None];hh[m]+=-.05*k
m=is_('band_w');C[m]=np.array([232,226,220.])*(1+.012*noi(1.6,V[m]))[:,None];RO[m]=.55
m=is_('band_r');C[m]=np.array([172,40,36.])*(1+.02*noi(1.6,V[m]))[:,None];RO[m]=.55
m=is_('sole_l','sole_r');C[m]=np.array([90,46,112.])*(1+.02*noi(1.6,V[m]))[:,None]*(1+.10*(nr[m,2]>.6))[:,None];RO[m]=.8
m=is_('strap');C[m]=np.array([206,146,16.])*(1+.02*noi(.8,V[m]))[:,None];RO[m]=.6
'''
f=cut("# ---- folds, the same nine","# trims: a pale band");f=f.replace("K_=14.","K_=17.")
import re
f=f.replace("(90.5,98.)","(97.,105.)").replace("z=95+j*10.5","z=102+j*10.5").replace("h0=102.","h0=109.").replace("83.4","89.0").replace("81.2","85.4").replace("lo=71.6","lo=80.6").replace("(zt-112)/6","(zt-119)/6").replace("81.2-l*.8","85.4-l*.6")
f=f.replace("acc[:,0]+=.35*(acc[:,5]","acc[:,0]+=.35*(acc[:,5]")
g=cut("m=np.where(is_('shorts'))[0];v=V[m];s=np.sign(v[:,0]);al=np.arctan2((v[:,0]-11.8*s)","# ---- to the sheet").replace("11.8*s","12.5*s").replace("v[:,1]+1.2","v[:,1]-1.2").replace("r3.uniform(62,67)","r3.uniform(76,80)").replace("r3.uniform(52,55)","r3.uniform(66,69)").replace("64+np","78+np").replace("58.4","66.6").replace("58.8","67.0")
t=cut("k=np.zeros((R,R),bool);k[I[:,0]","er=hm*sm((ax")
t+='''AOs=np.clip(ao,0,1);soft=hm*sm((-V[:,1]+1)/8.5)*sm((V[:,2]-142)/3);AOs=AOs+(1-AOs)*.80*soft;er=hm*sm((V[:,2]-150)/3)*sm((V[:,1]+6)/2);AOs=np.maximum(AOs,.74*er);AOs=np.where(is_('scalp'),np.maximum(AOs,.66),AOs);sh=(.62+.38*np.clip(AOs/.92,0,1))
'''
t+=cut("cav=np.clip(","# weave").replace("(150,120,100)","(150,120,100)")+cut("# weave of the cloth","print('painted')").replace("is_('tank','shorts','ribbon')","is_('tank','shorts','strap_b')")+"print('painted')\n"
import re
cc=re.search(r"CU,CZ=()()|$","")
open('paintk.py','w').write(head+hands+mid+defs+mid2+f"CU_,CZ_=7.9,75.4\n"+pok+pok2+mid3+f+g+t)
