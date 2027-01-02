"""how the face turns to the side at mouth and cheek height (both sides, mean). python3 pw.py"""
import sys;sys.argv=['h360.py']
exec(open('h360.py').read().split("if 'pic'")[0])
C={'oriang':(119.3,13.42),'jopay':(141.56,16.38),'inggo':(123.73,13.9),'before':(119.3,13.42)};E['before']=(np.load('t/b4/headj.npz',allow_pickle=True)['V'],tri(z['F']))
X=np.array([0.03,1,2,3,3.6,4.2,4.8,5.4,6,6.6,7.2,7.8,8.4,9])
print('x        ',*[f'{a:6.1f}' for a in X])
for a in(.12,.2,.28,.36,.44,.52,.62,.75):
    print('height',a,'z',round(119.3+a*13.42,1))
    for n,(v,t) in E.items():
        zc,h=C[n];s=h/13.42;fr=t[v[t][:,:,1].max(1)<4];y=np.mean([-60+ray(v,fr,np.c_[g*X*s,np.full(len(X),-60.),np.full(len(X),zc+a*h)],np.tile([0,1.,0],(len(X),1)),'near') for g in(1,-1)],0);yb=-60+ray(v,fr,np.array([[.03,-60.,zc+1.2*h]]),np.array([[0,1.,0]]),'near')[0];print(f'  {n:7}',*[f'{q:6.2f}' for q in (y-yb)/s])
