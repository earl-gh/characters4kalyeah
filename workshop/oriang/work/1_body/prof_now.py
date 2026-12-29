import numpy as np
d=np.load('sculpt.npz');V=d['V'][:d['n']];m=V[(abs(V[:,0])<.12)&(V[:,1]<6)&(V[:,2]>-14)&(V[:,2]<10)]
z=np.arange(-13.8,10,.05);y=np.array([m[abs(m[:,2]-a)<.12,1].min() if (abs(m[:,2]-a)<.12).any() else 9 for a in z]);at=lambda a,b,f:(lambda k:np.array([y[k[f(y[k])]],z[k[f(y[k])]]]))(np.where((z>a)&(z<b))[0])
G=at(2,6,np.argmin);N=at(-1.5,1.5,np.argmax);P=at(-6,-3,np.argmin);S=at(-7.3,-5.6,np.argmax);Pg=at(-12.8,-10.8,np.argmin);Me=np.array([.9,-13.8]);E=np.array([10.4,-4.77])
an=lambda a,b,c:np.degrees(np.arccos(np.dot(a-b,c-b)/np.linalg.norm(a-b)/np.linalg.norm(c-b)))
for n,v,t in[('G-Sn-Pg',an(G,S,Pg),168.8),('G-Prn-Pg',an(G,P,Pg),147.8),('G-N-Prn',an(G,N,P),144),('N-ear-Sn',an(N,E,S),28.8),('Sn-ear-Me',an(S,E,Me),36.8)]:print(n,round(v,1),'target',t)
print(G,N,P,S,Pg)
