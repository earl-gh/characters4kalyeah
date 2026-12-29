from cloth import *
import json,base64,pickle,acc,hipso
from mj import out
NECK,P,CL,H_,FI,LMAP,ne,arm,inn,SK2,SK3,PSH_=pickle.load(open('base.pkl','rb'));H.update(H_)
acc.build(P,CL,H,NECK);P['hips']=hipso.hips(P)
def inside(k,g,m):
    A=list(P[k]);A[0]=tuck(A[0],A[1],CL,g,m,12,-1,6.);P[k]=tuple(A)
inside('hips',1.3,P['hips'][0][:,2]>73)      # nothing of the body looks out of the shirt at the armpit
for k in('chest','hips'):      # the hidden body stays 2 cm behind the cloth under the arm
    v=P[k][0].copy();ax=np.abs(v[:,0]);lim=13.6+2.6*sm((v[:,2]-97.5)/4);keep=np.zeros(len(v),bool)
    if k=='chest':
        for q in 'lr':keep[arm[q][0]]=True
    m=(v[:,2]>84)&(ax>lim)&~keep;v[m,0]=np.sign(v[m,0])*lim[m];P[k]=(v,*P[k][1:])
for q in 'lr':
    e=nz(H['lowerarm_'+q]-H['upperarm_'+q]);t=(P['arm_'+q][0]-H['upperarm_'+q])@e;ib,ia=arm[q];m=t<8;m[ia]=False;inside('arm_'+q,.9,m)
pickle.dump(dict(P=P,FI=FI,LMAP=LMAP,H=H,RH=RH,KH=KH,MP=MP,names=names,PSH=PSH_,SK2=SK2,SK3=SK3,SEAMS=dict(neck=ne,arm=arm),AC=acc.INFO,CL=CL,inn=inn),open('parts.pkl','wb'))
COL=dict(collar=(.25,.03,.09),sash=(.24,.25,.24),strap=(.02,.02,.025),bag=(.02,.02,.025),shirt=(.88,.80,.68),sleeve_l=(.25,.03,.09),sleeve_r=(.25,.03,.09),pants=(.3,.03,.04),skirt=(.2,.3,.05),skirt2=(.8,.2,.03),hips=(.5,.5,.6))
def show(fn,ks):
    VV=[];FF=[];C=[];o=0
    for k in ks:v,f=P[k][:2];VV.append(v);FF.append(np.where(f>=0,f+o,-1));C.append(np.tile(COL.get(k,(.62,.33,.19)),(len(v),1)));o+=len(v)
    out(fn,np.concatenate(VV),np.concatenate(FF),np.concatenate(C))
J=json.load(open('../../bag/prop.json'));D=lambda s,t:np.frombuffer(base64.b64decode(s),t);bv=D(J['p'],np.float32).reshape(-1,3).astype(float);bi=D(J['i'],np.uint32).reshape(-1,3).astype(int);g=acc.INFO['bag'];print('bag prop',bv.min(0).round(1),bv.max(0).round(1),'away',g['o'].round(2))
sd=g['side'];sd=sd if np.cross(sd,[0,0,1])@g['o']>0 else -sd      # x of the prop along the hip, its front (-y) looks away from the body
BG=g['c']+bv[:,:1]*sd-bv[:,1:2]*g['o']+bv[:,2:]*[0,0,1.];Bn=np.cross(BG[bi[:,1]]-BG[bi[:,0]],BG[bi[:,2]]-BG[bi[:,0]]);vol=(BG[bi[:,0]]*Bn).sum()
if vol<0:bi=bi[:,::-1]
P['bag']=(BG,np.c_[bi,-np.ones(len(bi),int)]);show('c1.json',list(P));del P['bag']
0 and show('c1.json',list(P));print({k:(len(v[0]),len(v[1])) for k,v in P.items()})
