# rest pose of the original hero as one flat list for the picture script
import numpy as np,json
z=np.load('../ORI/hero.npz',allow_pickle=True)
P=[];N=[];U=[];G=[]
for i in (0,1):
    v=z[f'v{i}'];T=z[f'T{i}'];lv=z[f'lv{i}'];P.append(v[lv]*151.93);N.append(z[f'cn{i}']);U.append(z[f'uv{i}'])
o=dict(p0=P[0].round(3).ravel().tolist(),n0=N[0].round(3).ravel().tolist(),u0=U[0].round(5).ravel().tolist(),p1=P[1].round(3).ravel().tolist(),n1=N[1].round(3).ravel().tolist())
json.dump(o,open('rest.json','w'));print(z['v0'].min(0),z['v0'].max(0),z['v1'].min(0),z['v1'].max(0))
