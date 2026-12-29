import numpy as np
from collections import defaultdict
z=np.load('../ORI/hero.npz',allow_pickle=True);nm=list(z['names']);S=151.93
from PIL import Image
im=np.asarray(Image.open('../ORI/site/a.png').convert('RGB')).astype(float);h,w=im.shape[:2]
v=z['v0']*S;TL=z['T0'];T=z['lv0'][TL];uv=z['uv0'];W=z['ww0'];I=z['wi0']
print('sheet',w,h,'verts',len(v),'tris',len(T))
# loose pieces, joined by place
k=np.round(v,2);_,j=np.unique(k,axis=0,return_inverse=True);j=j.ravel();p=np.arange(j.max()+1)
def f(a):
    while p[a]!=a:p[a]=p[p[a]];a=p[a]
    return a
for t in T:
    a,b,c=map(f,j[t]);p[b]=a;p[f(j[t[2]])]=f(a)
r=np.array([f(a) for a in j]);print('loose pieces',len(set(r)))
sz=[(int((r==q).sum()),q) for q in set(r)];sz.sort(reverse=True)
for n,q in sz[:14]:
    P=v[r==q];d=defaultdict(float)
    for i in np.where(r==q)[0]:
        for a,b in zip(I[i],W[i]):d[nm[a]]+=b
    print(n,P.min(0).round(1),P.max(0).round(1),sorted(d,key=d.get)[-3:][::-1])
E=np.sort(np.concatenate([j[T][:,[0,1]],j[T][:,[1,2]],j[T][:,[2,0]]]),1);u,c=np.unique(E,axis=0,return_counts=True);print('open edges',(c==1).sum(),'edges with 3+',(c>2).sum())
L=v[T];ar=.5*np.linalg.norm(np.cross(L[:,1]-L[:,0],L[:,2]-L[:,0]),axis=1);print('area',ar.sum().round(),'thin faces',((np.linalg.norm(L-np.roll(L,1,1),axis=2).max(1)**2/np.maximum(ar,1e-6))>14).mean().round(3))
UV=uv[TL];ua=.5*abs((UV[:,1,0]-UV[:,0,0])*(UV[:,2,1]-UV[:,0,1])-(UV[:,1,1]-UV[:,0,1])*(UV[:,2,0]-UV[:,0,0]));den=np.sqrt(ua/np.maximum(ar,1e-9))*w
bw=defaultdict(float)
for a,b in zip(I.ravel(),W.ravel()):bw[nm[a]]+=b
dom=np.array([nm[I[i][W[i].argmax()]] for i in range(len(v))])
def reg(s):return dom==s
C=UV.mean(1);px=im[np.clip(((1-C[:,1])*h).astype(int),0,h-1),np.clip((C[:,0]*w).astype(int),0,w-1)]
fd=dom[T[:,0]];ctr=L.mean(1)
def show(n,m):
    if m.sum():print('%-14s dots/cm %.1f  color %s'%(n,np.average(den[m],weights=ar[m]),np.average(px[m],axis=0,weights=ar[m]).round()))
sk=(px[:,0]>px[:,2]*1.35)&(px[:,0]>120)&(px[:,1]>75)
show('face',(fd=='head')&(ctr[:,1]<-7)&(ctr[:,2]>117)&(ctr[:,2]<128)&sk&(abs(ctr[:,0])<8))
for s in 'lr':
    show('forearm '+s,np.char.startswith(fd,'lowerarm')&np.char.endswith(fd,'_'+s)&sk&(ctr[:,2]<86));show('hand '+s,(fd=='hand_'+s)&sk);show('foot '+s,(fd=='foot_'+s)&sk)
show('sash/shirt',np.char.startswith(fd,'spine'));show('skirt',np.char.startswith(fd,'skirt'))
print('no weight on',[n for n in nm if bw[n]<1e-3])
# likeness of left and right
from scipy.spatial import cKDTree as K
m=v*[-1,1,1];d=K(v).query(m)[0]
for n,q in(('head',np.char.startswith(dom,'head')),('hands',np.array([any(x in s for x in('hand','thumb','index','middle','ring','pinky')) for s in dom])),('feet',np.array(['foot' in s or 'ball' in s for s in dom])),('calf',np.char.startswith(dom,'calf'))):print('left right',n,'mean %.2f worst %.2f cm'%(d[q].mean(),d[q].max()))
