"""weights for the new shape: shoulder and armpit new, face only on the head bone, the rest as it was"""
import numpy as np
from bodyg_locked import slab,TR,limb,sy,SH,EL,U,neck,O,cap,S0,S1,HP,KN,leg
from sculpt_locked import head,sm
from net1 import nb
N=np.load('net.npz');D=np.load('w0.npz');W=D['W'].copy();V=N['V'];F1=N['F1'];VP=N['VP'];nm=[str(x) for x in D['names']];ix={k:i for i,k in enumerate(nm)};pn=[str(p) for p in N['parts']];root=N['root'];W=W[root]
A=nb(F1,len(V));x=sy(V);P=lambda *k:np.isin(VP,[pn.index(a) for a in k])
ta=np.array([[r[0],r[1],r[2],r[3]] for r in TR]);dt=slab(x,TR);da=limb(x);X=(x-SH)@U;TRK=P('chest','hips');X=np.where(TRK,np.minimum(X,6.),X)
for q,s in(('l',1),('r',-1)):
    arm=[ix[k+q] for k in('upperarm_','upperarm_twist_01_','upperarm_twist_02_','lowerarm_','lowerarm_twist_01_','lowerarm_twist_02_','hand_')]
    arm+=[i for i,k in enumerate(nm) if k.endswith('_'+q) and k.split('_')[0] in('index','middle','ring','pinky','thumb')]
    m=(P('chest','hips')&(V[:,0]*s>0))|P('arm_'+q);a=sm(.42+(dt-da)/8.5)*sm((X+3.2)/7.5);a=np.where(X>9,1,a);a=np.where(TRK,a*sm((x[:,2]-93)/6),a)
    a=np.where(m,a,0)
    for _ in range(14):b=A@a;a=np.where(m&(X<11),.5*a+.5*b,a)
    old=W[:,arm].sum(1);rest=W.copy();rest[:,arm]=0;r=rest.sum(1);up=np.zeros(len(nm));
    # what does not follow the arm follows collar bone and upper back
    cl=np.clip(sm((x[:,0]-3)/9)*sm((x[:,2]-98)/7),0,1)*.62;gb=np.zeros_like(W);gb[:,ix['clavicle_'+q]]=cl;gb[:,ix['spine_05']]=1-cl
    g=np.where((r>.25)[:,None],rest/np.maximum(r,1e-9)[:,None],gb);k=sm((x[:,2]-97)/5)[:,None];g=g*(1-k)+gb*k
    g=np.where((x[:,2]>110.5)[:,None]&(r>.6)[:,None],rest/np.maximum(r,1e-9)[:,None],g)
    ar=np.zeros_like(W);ar[:,arm]=W[:,arm];t=ar.sum(1);u=np.zeros_like(W);u[:,ix['upperarm_'+q]]=1;ar=np.where((t>.3)[:,None],ar/np.maximum(t,1e-9)[:,None],u)
    z=m&(X<13);W[z]=(ar*a[:,None]+g*(1-a)[:,None])[z]
# face
h=P('head');p=V-O;f=h&(head(p)<.35)&(neck(p)>1.2);W[f]=0;W[f,ix['head']]=1
import numpy as _n
tag=np.load('head.npz',allow_pickle=True)['tag'].astype(str);i=np.where(tag!='')[0];W[i]=0;W[i,ix['head']]=1;W[P('scalp','teeth')]=0;W[P('scalp','teeth'),ix['head']]=1
z=h&~f;z[i]=0
for _ in range(5):W[z]=.5*W[z]+.5*(A@W)[z]
z=P('chest')|(P('arm_l','arm_r')&(X<11));
for _ in range(3):W[z]=.5*W[z]+.5*(A@W)[z]
o=np.argsort(-W,1);k=np.zeros_like(W);np.put_along_axis(k,o[:,:4],1,1);W=W*k;W[W<.004]=0;W/=W.sum(1)[:,None];W=W[root];np.savez('w1.npz',W=W,names=D['names'],pa=D['pa'],H=D['H']);print('most bones for a point',(W>0).sum(1).max(),'without',(W.sum(1)<.99).sum())
