"""quick colour picture of the body with the painted bag, before the real paint is there"""
import pickle,json,base64,numpy as np
from PIL import Image
Q=pickle.load(open('parts.pkl','rb'));g=pickle.load(open('gearj.pkl','rb'));P=Q['P'];b=np.load('bagout/bag.npz');e=lambda a,t:base64.b64encode(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes()).decode();nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
print(P.keys());C=dict(tank=(116,66,140),shorts=(74,102,132),cuffs=(84,112,142),rope=(206,176,126),leg=(214,166,124),upper=(214,166,124),arm_l=(214,166,124),arm_r=(214,166,124))
L=[(P[k][0],P[k][1],next((c for q,c in C.items() if k.startswith(q)),(214,166,124))) for k in P]+[(*g['strap_b'][:2],(236,232,232)),(*g['bands']['band_w'][:2],(232,226,222)),(*g['bands']['band_r'][:2],(192,62,58))]
V=[];N=[];T=[];K=[];U=[];o=0
for v,f,c in L:
    f=np.asarray(f);t=f[:,:3] if f.shape[1]==3 else np.r_[f[:,:3],f[f[:,3]>=0][:,[0,2,3]]];fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n=np.zeros_like(v,float);[np.add.at(n,t[:,i],fn) for i in range(3)];V.append(v);N.append(nz(n));T.append(t+o);K.append(np.tile((np.array(c)/255)**2.2,(len(v),1)));U.append(np.tile([.0008,1-.0008],(len(v),1)));o+=len(v)
B=g['bag'];V.append(B[0]);N.append(B[1]);T.append(B[3]+o);K.append(b['col']);U.append(np.c_[B[2][:,0],1-B[2][:,1]])
wo=np.load('bagout/wool.npz');V.append(wo['v']@g['RB'].T+g['BAGC']);N.append(wo['n']@g['RB'].T);T.append(wo['i']+o+len(B[0]));K.append(wo['col']);U.append(np.tile([.0008,1-.0008],(len(wo['v']),1)))
im=np.array(Image.open('bagout/prop_c.png').convert('RGB'));im[:5,:5]=255;Image.fromarray(im).save('col.png');c=np.concatenate
json.dump(dict(wide=1,v=e(c(V),'f4'),nn=e(c(N),'f4'),T=e(c(T),'u4'),uv=e(c(U),'f4'),vc=e(c(K),'f4')),open('col.json','w'))

import os;os.makedirs('bodyout',exist_ok=True);Image.fromarray(im).save('bodyout/prop_c.png');os.system('cp bagw/fur.png bodyout/');uv=c(U).copy();uv[:,1]=1-uv[:,1]
json.dump(dict(a=dict(v=e(c(V),'f4'),n=e(c(N),'f4'),u=e(uv,'f4'),c=e(c(K),'f4'),i=e(c(T),'u4'))),open('bodyout/show.json','w'))
