"""Paeng's body: the finished, checked quad nets of hero 3 (arms, hands, legs, feet, chest, hips, sando, slippers) are carried bone by bone to Paeng's own joints and sizes,
then laid on the surface of his ORIGINAL model. Weights and the shapes of knee and elbow come along"""
import numpy as np,json,base64,pickle
from scipy.interpolate import PchipInterpolator as PC
from geo_ import *
P_='/home/user/characters4kalyeah/characters/'
I=json.load(open(P_+'C03_Inggo/polish/inggo.json'));J=json.load(open('old/site/hero.json'));names=J['names'];IX={n:i for i,n in enumerate(names)}
arr=lambda k,t,q:np.frombuffer(base64.b64decode(I[k]),t).reshape(-1,q)
B=np.load(P_+'C03_Inggo/polish/work/body.npz',allow_pickle=True);parts=[str(p) for p in B['parts']]
src=arr('src','i4',1).ravel();v_=arr('v','f4',3).astype(float);ok=src>=0;first=np.full(len(B['V']),-1);first[src[ok][::-1]]=np.where(ok)[0][::-1];assert (first>=0).all()
IV=v_[first];IW=np.zeros((len(IV),len(names)));wi,ww=arr('wi','u1',4)[first],arr('ww','f4',4)[first];[np.add.at(IW,(np.arange(len(IV)),wi[:,c]),ww[:,c]) for c in range(4)]
Hi=dict(zip(names,np.array(I['H'],float)));Ho=dict(zip(names,np.array(J['H'],float)));S=J['S']
# ---- joints of Paeng, both sides equal
H={}
for n in names:
    if n.endswith('_l'):r=n[:-1]+'r';p=(Ho[n]+Ho[r]*mir)/2;H[n]=p;H[r]=p*mir
    elif not n.endswith('_r'):H[n]=Ho[n].copy();H[n][0]=0 if n!='pouch_swing' else H[n][0]
SHX=17.6      # the straps of his sando reach to 15.3, so the joint sits a little further out, .32 of the torso as on the others
fr=lambda d,n:(lambda d,n:np.c_[d,n,np.cross(d,n)])(*(lambda d,n:(nz(d),nz(n-nz(d)*(n@nz(d)))))(np.asarray(d,float),np.asarray(n,float)))
GA,GF,GT,GC=1.10,1.10,1.08,1.08      # girth of upper arm, forearm, thigh, shin against hero 3
KH=1.02;FS=np.array([1.,1.,1.])
MP={};RH={}
def seg(b,na,nb,ja,jb,g):
    F0,F1=fr(nb-na,[0,-1,0]),fr(jb-ja,[0,-1,0]);L=np.linalg.norm(jb-ja)/np.linalg.norm(nb-na);MP[b]=(na,ja,F1@np.diag([L,g,g])@F0.T)
OC=np.load('comp0.npz');OV=OC['u'];OT=OC['t'];OL=OC['l'][OT[:,0]]
def footfit(lab,part,sg):
    """place, turn and size of a slipper seen from above"""
    def box(X):c=X.mean(0);e,w=np.linalg.eigh(np.cov((X-c).T));a=w[:,1]*np.sign(-w[1,1]);b=np.array([a[1],-a[0]]);b=b*np.sign(b[0]*sg+1e-9);p,q=(X-c)@a,(X-c)@b;return c+a*(p.max()+p.min())/2+b*(q.max()+q.min())/2,a,b,np.ptp(p),np.ptp(q)
    return box(OV[np.unique(OT[OL==lab])][:,:2]),box(IV[B['VP']==parts.index(part)][:,:2])
sl_=[l for l in(1,14)];cx=[OV[np.unique(OT[OL==l])][:,0].mean() for l in sl_];SOL=dict(l=sl_[int(np.argmax(cx))],r=sl_[int(np.argmin(cx))])
for q in 'lr':
    s=1 if q=='l' else -1;H['upperarm_'+q]=H['upperarm_'+q]*[0,1,1]+[s*SHX,0,0];g=lambda n,D:D[n+'_'+q]
    seg('upperarm_'+q,g('upperarm',Hi),g('lowerarm',Hi),g('upperarm',H),g('lowerarm',H),GA);seg('lowerarm_'+q,g('lowerarm',Hi),g('hand',Hi),g('lowerarm',H),g('hand',H),GF)
    R=fr(g('hand',H)-g('lowerarm',H),[0,-1,0])@fr(g('hand',Hi)-g('lowerarm',Hi),[0,-1,0]).T;RH[q]=R;MP['hand_'+q]=(Hi['hand_'+q],H['hand_'+q],R*KH)
    for n in names:
        if n.endswith('_'+q) and n.split('_')[0] in('thumb','index','middle','ring','pinky'):H[n]=KH*R@(Hi[n]-Hi['hand_'+q])+H['hand_'+q];MP[n]=MP['hand_'+q]
    (c1,a1,b1,l1,w1),(c0,a0,b0,l0,w0)=footfit(SOL[q],'sole_'+q,s)
    if q=='l':print('slipper long',l0.round(1),'to',l1.round(1),'wide',w0.round(1),'to',w1.round(1))
    M=np.eye(3);k=(l1/l0+w1/w0)/2;M[:2,:2]=np.outer(a1,a0)*l1/l0+np.outer(b1,b0)*(w1/w0*.6+l1/l0*.4);fz=1.02;M[2,2]=fz
    j=lambda p:np.r_[c1+M[:2,:2]@(p[:2]-c0),p[2]*fz]
    F_=j(Hi['foot_'+q]);print(q,'ankle by the slipper',F_.round(1),'old joint',H['foot_'+q].round(1));H['foot_'+q]=F_;H['ball_'+q]=j(Hi['ball_'+q]);MP['foot_'+q]=(Hi['foot_'+q],H['foot_'+q],M);MP['ball_'+q]=MP['foot_'+q]
if 1:      # equal sides again
    for n in('foot','ball'):p=(H[n+'_l']+H[n+'_r']*mir)/2;H[n+'_l']=p;H[n+'_r']=p*mir
    Ml=(MP['foot_l'][2]+np.diag(mir)@MP['foot_r'][2]@np.diag(mir))/2;MP['foot_l']=MP['ball_l']=(Hi['foot_l'],H['foot_l'],Ml);MP['foot_r']=MP['ball_r']=(Hi['foot_r'],H['foot_r'],np.diag(mir)@Ml@np.diag(mir))
for q in 'lr':
    g=lambda n,D:D[n+'_'+q];seg('thigh_'+q,g('thigh',Hi),g('calf',Hi),g('thigh',H),g('calf',H),GT);seg('calf_'+q,g('calf',Hi),g('foot',Hi),g('calf',H),g('foot',H),GC)
    for n,(a,b,t) in dict(upperarm_twist_01=('upperarm','lowerarm',1/3),upperarm_twist_02=('upperarm','lowerarm',2/3),lowerarm_twist_02=('lowerarm','hand',1/3),lowerarm_twist_01=('lowerarm','hand',2/3),thigh_twist_01=('thigh','calf',1/3),thigh_twist_02=('thigh','calf',2/3),calf_twist_02=('calf','foot',1/3),calf_twist_01=('calf','foot',2/3)).items():H[n+'_'+q]=H[a+'_'+q]*(1-t)+H[b+'_'+q]*t;MP[n+'_'+q]=MP[a+'_'+q]
# ---- torso: height, width and depth over the height, read from both sandos
ZM=PC([40,60,66,73.3,77,82.3,95,103,112.3,118.8,121.5,124.5],[40,60.3,66.3,73.5,79,84.8,99.8,109.5,121.4,128.1,130.8,133.8])
SXm=PC([60,73,82,93,104,109,113,121],[1.24,1.25,1.28,1.29,1.28,1.25,1.22,1.18])
YC0=PC([60,75,82,95,105,112,118,121],[-1.4,-1.8,-1.8,-1.8,-.8,.8,2.2,2.4]);YC1=PC([60,75,82,95,105,112,118,121],[2.3,1.9,1.3,.5,1.0,2.4,3.4,3.6])
SYm=PC([60,75,82,95,105,112,118,121],[1.24,1.24,1.27,1.22,1.18,1.18,1.12,1.10])
def torso(p):x,y,z=p.T;return np.c_[x*SXm(z),YC1(z)+(y-YC0(z))*SYm(z),ZM(z)]
def carry(V,W):
    o=np.zeros_like(V);t=np.zeros(len(V));T=torso(V)
    for n,i in IX.items():
        w=W[:,i]
        if w.max()<=0:continue
        if n in MP:a,j,M=MP[n];o+=w[:,None]*((V-a)@M.T+j)
        else:o+=w[:,None]*T
    return o/W.sum(1)[:,None]
def get(p,keep=None):
    f=B['FP']==parts.index(p);F=B['F'][f];v=np.where(B['VP']==parts.index(p))[0];m=np.full(len(IV)+1,-1);m[v]=np.arange(len(v));return IV[v],np.where(F>=0,m[F],-1),IW[v],B['UV'][f],v
PT={}
for p in('arm_l','arm_r','leg','chest','hips','leg_cap','tank','shorts','sole_l','sole_r','strap'):
    V,F,W,U,id_=get(p);W2=W
    if p=='tank' or p=='shorts':      # cloth goes with the torso alone
        X=torso(V)
    else:X=carry(V,W)
    PT[p]=[X,F,W,U,id_]
if __name__=='__main__':
    print({n:H[n].round(1).tolist() for n in('upperarm_l','lowerarm_l','hand_l','thigh_l','calf_l','foot_l','ball_l')})
    d=lambda D,a,b:np.linalg.norm(D[a]-D[b]);print('hand to tip orig',d(Ho,'hand_l','middle_01_l').round(2),d(Ho,'middle_01_l','middle_03_l').round(2),'inggo',d(Hi,'hand_l','middle_01_l').round(2),d(Hi,'middle_01_l','middle_03_l').round(2))
    pickle.dump(dict(PT=PT,H=H,MP=MP,RH=RH,KH=KH),open('b0.pkl','wb'))
    from vj import vj
    col=dict(tank=(.36,.5,.3),shorts=(.1,.2,.45),sole_l=(.5,.5,.5),sole_r=(.5,.5,.5),strap=(.2,.4,.25));VV=[];FF=[];C=[];o=0
    for p,(V,F,W,U,_) in PT.items():
        if p=='shorts':continue
        VV.append(V);FF.append(np.where(F>=0,F+o,-1));C.append(np.tile(col.get(p,(.62,.40,.27)),(len(V),1)));o+=len(V)
    vj('b0.json',np.concatenate(VV),np.concatenate(FF),np.concatenate(C))
    k=np.zeros(3);V=OV;vj('ob.json',OV,OT,np.tile([.3,.5,.9],(len(OV),1)))
