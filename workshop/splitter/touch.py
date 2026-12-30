"""how deep the skin of the hand goes into the wood, in cm. python3 touch.py FOLDER"""
import sys,json;from shape import *
h=np.array(json.load(open(sys.argv[1]+'/hand.json'))['p']).reshape(-1,3);m=mid(h[:,2]);d=np.hypot(*(h-m)[:,:2].T)-bark(h[:,2],np.arctan2(h[:,1]-m[:,1],h[:,0]-m[:,0]))
print('deepest',d.min().round(2),'| points deeper than 0.1:',(d<-.1).sum(),'of',len(d),'| touching within 0.15:',(np.abs(d)<.15).sum(),'| hand from z',h[d<2][:,2].min().round(1),'to',h[d<2][:,2].max().round(1))
