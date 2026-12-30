"""picture of the whole net, clothed: python3 netpic.py -> ../../oriang_mesh.png"""
import pickle,numpy as np,subprocess,os
from mj import out
P=dict(pickle.load(open('parts.pkl','rb'))['P']);h=np.load('headj.npz',allow_pickle=True);z=np.load('ha_q.npz');P['head']=(h['V'],h['F']);P['hair']=(z['V'],z['F'])
col=dict(hair=(.62,.42,.30),head=(.75,.6,.5),arm_l=(.75,.6,.5),arm_r=(.75,.6,.5),leg=(.75,.6,.5),tank=(.85,.82,.74),skA=(.8,.5,.3),skB=(.5,.58,.35),pants=(.55,.3,.3),sash=(.6,.64,.64),psl_l=(.5,.3,.42),psl_r=(.5,.3,.42),pcol=(.5,.3,.42),bag=(.4,.43,.47),strap_b=(.4,.43,.47),rope=(.8,.7,.5))
V=[];F=[];C=[];o=0;n=q=0
for k,c in col.items():
    v,f=P[k][0],np.asarray(P[k][1]);V.append(v);F.append(np.where(f<0,-1,f+o));C.append(np.tile(c,(len(v),1)));o+=len(v);n+=len(f);q+=(f[:,3]>=0).sum()
print('faces',n,'quads %.1f%%'%(100*q/n));out('t/net.json',np.concatenate(V),np.concatenate(F),np.concatenate(C))
subprocess.run(['node','still.js','t/net.json','ha_c.png','../../oriang_mesh.png','w:20:5:0:0:78:158','w:160:5:0:0:78:158','w:25:4:0:-2:134:44','w:160:6:0:0:134:44'],env=dict(os.environ,PX='1300',COL='2',FOV='14'))
