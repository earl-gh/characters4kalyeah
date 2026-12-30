"""how deep the skin of the hand goes into the wood, in cm. python3 touch.py FOLDER"""
import sys,json;from shape_v3 import *
from scipy.spatial import cKDTree
h=np.array(json.load(open(sys.argv[1]+'/hand.json'))['p']).reshape(-1,3);C,T,P=soft(HANDLE,.05);d=[]
for q in h:                                                    # distance to the flat cuts of the handle, across the middle line
    i=np.argmin(((C-q)**2).sum(1));X=nz(np.cross(V(0,1,0),T[i]));Y=np.cross(T[i],X);v=q-C[i];x,y=v@X/P[i,0],v@Y/P[i,1];a=np.arctan2(y,x);c=np.cos(a-HS.p);r=np.where(c>.3,HS.w/np.maximum(c,.3),9).min()*.965;l=np.hypot(v@X,v@Y);d.append(l*(1-r/max(np.hypot(x,y),1e-6)))
d=np.array(d);print('deepest',d.min().round(2),'| points deeper than 0.1:',(d<-.1).sum(),'of',len(d),'| touching within 0.15:',(np.abs(d)<.15).sum())
