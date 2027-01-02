"""The original model in rest pose as one mesh for still.js. orig_still.py hero.npz hero.json out.json"""
import sys,json,base64,numpy as np
Z=np.load(sys.argv[1]);S=json.load(open(sys.argv[2]))['S']
b=lambda a,t:base64.b64encode(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes()).decode()
v=(Z['v0']-[0,0,Z['v0'][:,2].min()])*S;lv=Z['lv0']
json.dump(dict(v=b(v[lv],'f4'),nn=b(Z['cn0'],'f4'),uv=b(Z['uv0'],'f4'),T=b(Z['T0'],'u4'),wide=1),open(sys.argv[3],'w'))
print('height',np.ptp(v[:,2]).round(1),'points',len(v))
