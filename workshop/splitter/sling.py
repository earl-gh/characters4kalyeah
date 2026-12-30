"""the finished slingshot as plain triangles for size pictures. python3 sling.py FOLDER"""
import numpy as np,json,sys,os
d=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../shared/props/polish/Slingshot/slingshot.npz'),allow_pickle=True);q=d['quad'];P=d['co'][q].reshape(-1,3);N=d['normal'].reshape(-1,3);k=np.arange(len(q))[:,None]*4;I=np.concatenate([k+[0,1,2],k+[0,2,3]])
json.dump(dict(p=P.round(4).ravel().tolist(),n=N.round(4).ravel().tolist(),i=I.ravel().tolist()),open(sys.argv[1]+'/sling.json','w'))
