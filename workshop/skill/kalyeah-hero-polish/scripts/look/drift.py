import json,sys,numpy as np
from midl import load
for f,dd in((a.split('=')) for a in sys.argv[1:]):
    J,v,nn,T,sr,p=load(f);D=json.load(open(dd));q=np.array(D['p']).reshape(-1,3)[:len(v)];loc=(q-D['o'])@np.array(D['R']).reshape(3,3)+D['h'];k=np.isin(p,['head','chest'])&(v[:,2]>119)&(v[:,2]<133)&(abs(v[:,0])<9);m=loc-v;m=m-np.median(m[k],0);bad=np.where(k&(abs(m[:,2])>.9))[0];print(f,len(bad));print({(tuple(v[i].round(1).tolist())):m[i].round(1).tolist() for i in bad[:14]})
