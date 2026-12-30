# half width of head and ears, sheet against model, height by height. python3 outl.py
import numpy as np,sil2
from scipy import ndimage as nd
im,pid=sil2.ren();K=36.3;s=nd.gaussian_filter(sil2.sheet().astype(float),(1.5,1.5,0));m=((s.max(2)-s.min(2))/s.max(2)>.16)|(s.mean(2)<150);m=nd.binary_fill_holes(nd.binary_opening(m,iterations=3));b=np.isin(pid,[1,2]);f=lambda M,z:np.ptp(np.where(M[int(750-(z-147)*K)])[0])/2/K;D=[]
for z in np.arange(167,133,-1.5):D.append((z,f(m,z),f(b,z)))
D=np.array(D);d=D[:,2]-D[:,1];print('off by, mean',np.abs(d).mean().round(2),'most',np.abs(d).max().round(2),'at',D[np.abs(d).argmax(),0]);print(' '.join(f'{z:.0f}:{e:+.2f}' for z,e in zip(D[:,0],d)));a,c=m[:900],b[:900]
print('chin',147-(np.where(b[:,750])[0].max()-750)/K)
