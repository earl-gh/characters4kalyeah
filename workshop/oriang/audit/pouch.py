# where the default pouch meets the black bag and the hand: pouch on the rope at an angle round the waist, rest pose
import numpy as np
from scipy.spatial import cKDTree as K
z=np.load('../ORI/hero.npz',allow_pickle=True);S=151.93;v=z['v0']*S;r=z['v1']*S;nm=list(z['names']);W=z['ww0'];I=z['wi0']
dom=np.array([nm[I[i][W[i].argmax()]] for i in range(len(v))])
bag=v[(v[:,0]<-8.9)&(v[:,0]>-22)&(v[:,2]>64)&(v[:,2]<78.1)&np.isin(dom,['bag_01','bag_02','bag_root'])]
c=bag.mean(0);print('bag middle',c.round(1),'size',np.ptp(bag,axis=0).round(1),'angle from the front',round(np.degrees(np.arctan2(c[0],-c[1])),0))
ring=r[(r[:,2]>79)];print('rope height',r[:,2].min().round(1),r[:,2].max().round(1),'width',np.ptp(ring[:,0]).round(1),'depth',np.ptp(ring[:,1]).round(1))
p=np.load('__REPO__/shared/polish_kit/assets/kit/narda/mesh/pouch3d.npz')['v0']
zc=np.median(ring[:,2]);th=np.degrees(np.arctan2(ring[:,0],-ring[:,1]))
t=K(bag)
body=v[np.char.startswith(dom,'pelvis')|np.char.startswith(dom,'spine')|np.char.startswith(dom,'skirt')]
for a in(-46,-60,-74,-90,-105,-120,-135):
    q=ring[abs(th-a)<8].mean(0);y=np.radians(a);o=np.array([np.sin(y),-np.cos(y),0]);s=np.array([np.cos(y),np.sin(y),0])
    P=q+o*1.0+p[:,:1]*s-(p[:,1:2]-p[:,1].max())*o*1+p[:,2:]*[0,0,1]
    lo=bag.min(0);hi=bag.max(0);ins=((P>lo)&(P<hi)).all(1).mean()
    print('pouch at',a,'place',q.round(1),'nearest to the bag %.1f cm'%t.query(P)[0].min(),'share inside the bag box %.0f%%'%(ins*100))
