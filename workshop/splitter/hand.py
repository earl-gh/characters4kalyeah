"""cuts the closed left hand out of hero.json and lays it on the grip line of the slingshot. python3 hand.py FOLDER (after grab.js), writes hand.json"""
import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(sys.argv[1])
import json,base64,numpy as np
d=json.load(open('hero.json'));N=json.load(open(HERE+'/../../characters/C01_Narda/polish/narda.json'))
f=lambda k,t:np.frombuffer(base64.b64decode(d[k]),t)
pos=f('pos','f4').reshape(-1,3).astype(float);nor=f('nor','f4').reshape(-1,3).astype(float);uv=f('uv','f4').reshape(-1,2);T=f('T','u4').reshape(-1,3)
co=np.array(d['sl']['co']).reshape(-1,3);o=d['sl']['o'];m=len(co);A=pos[o:o+m]
part=np.array(N['part']);print('height',pos[:,2].max()-pos[:,2].min(),np.unique(part))
# wood only: rigid part
from numpy.linalg import svd
w=np.ones(m)
for _ in range(30):
    ca=(co*w[:,None]).sum(0)/w.sum();cb=(A*w[:,None]).sum(0)/w.sum();U,s,Vt=svd(((co-ca)*w[:,None]).T@(A-cb));D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]);R=Vt.T@D@U.T;e=np.linalg.norm((co-ca)@R.T+cb-A,axis=1);w=1/(1+(e/.05)**4)
print('rigid',np.median(e),e.max(),(e<.05).mean())
d0=d;PW,NW=pos,nor;P=(pos-cb)@R+ca;Q=nor@R
h=(np.array(d['hand'])-cb)@R+ca;el=(np.array(d['low']['lowerarm_l'])-cb)@R+ca;print('hand',h,'elbow',el)
ax=(el-h)/np.linalg.norm(el-h);g0=T[:d['grp'][0][1]//3];print(np.unique(part[g0]))
W=np.array(['arm' in p or 'hand' in p or 'skin' in p for p in part])
t=(P-h)@ax;rad=np.linalg.norm(P-h-np.outer(t,ax),axis=1)
ok=(t<15)&(rad<16)&(np.arange(len(P))<d['sl']['o'] )
F=g0[ok[g0].all(1)];print(len(F),np.unique(part[F]))
np.savez('hand.npz',P=P,N=Q,uv=uv,F=F,sl=np.arange(o,o+m),part=part,T=T)
d=np.load('hand.npz');P,N,F=d['P'],d['N'],d['F']
z=np.array([-.071,.008,.997]);z/=np.linalg.norm(z);y=np.array([0,1,0.]);x=np.cross(y,z);x/=np.linalg.norm(x);y=np.cross(z,x);B=np.stack([x,y,z],1);o=np.array([-.06,-.09,1.11])
u,i=np.unique(F,return_inverse=True);ob=d0.get('ob')
if ob:B=np.array(ob['R']).reshape(3,3);o=np.array(ob['p']);P,N=PW,NW
json.dump(dict(p=((P[u]-o)@B).round(4).ravel().tolist(),n=(N[u]@B).round(4).ravel().tolist(),i=i.ravel().tolist()),open('hand.json','w'))
