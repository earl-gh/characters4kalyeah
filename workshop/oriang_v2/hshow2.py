"""head, hair and clothes in one painted picture mesh: hs2.json and hs2.png"""
import json,base64,pickle,numpy as np
from PIL import Image
from mj import e
from ct import tri
from clotho import nrmv
d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
A=Image.new('RGB',(4096,2048),(200,200,200));A.paste(Image.open('head_c.png').convert('RGB'),(0,0));A.paste(Image.open('ha_c.png').convert('RGB'),(2048,0));A=A.resize((4096,2048));COL=dict(tank=(214,198,172),chest=(149,99,62),pcol=(84,30,58),sash=(120,122,120),strap_b=(40,42,46),arm_l=(149,99,62),arm_r=(149,99,62),psl_l=(84,30,58),psl_r=(84,30,58))
B=Image.new('RGB',(4096,2112));B.paste(A,(0,0))
h=json.load(open('hp.json'));V=[d(h['v'],'f4').reshape(-1,3)];N=[d(h['nn'],'f4').reshape(-1,3)];u=d(h['uv'],'f4').reshape(-1,2).copy();TT=[d(h['T'],'u4').astype(int)];o=len(V[0]);fix=lambda x,y0:np.stack([x[:,0],1-(y0)/2112],1)
U=[np.stack([u[:,0]*.5,1-((1-u[:,1])*2048)/2112],1)];z=np.load('ha_m.npz');V.append(z['v']);N.append(z['n']);U.append(np.stack([.5+z['u'][:,0]*.5,1-z['u'][:,1]*2048/2112],1));TT.append(z['i'].ravel()+o);o+=len(z['v']);P=pickle.load(open('parts.pkl','rb'))['P'];im=np.asarray(B).copy()
for k,(n,c) in enumerate(COL.items()):
    im[2048:,k*64:k*64+64]=c;v,f=P[n][:2];V.append(v);N.append(nrmv(v,f));U.append(np.tile([(k*64+32)/4096,1-2080/2112],(len(v),1)));TT.append(tri(f).ravel()+o);o+=len(v)
Image.fromarray(im).save('hs2.png');json.dump(dict(v=e(np.concatenate(V),'f4'),nn=e(np.concatenate(N),'f4'),uv=e(np.concatenate(U),'f4'),T=e(np.concatenate(TT),'u4'),wide=1),open('hs2.json','w'))
