"""the soft shadow the hair throws on the skin: from each dot of the skin 40 short ways go out to the light, those that meet hair within 6 cm count. Writes hsh.npy, one value 0..1 for each dot of sheet A. python3 hairshade.py"""
import numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
from scipy import ndimage as nd
Z=np.load('rasA.npz');P=Z['pos'].astype(np.float32);N=Z['nr'].astype(np.float32);pt=Z['part'];parts=[str(x) for x in np.load('sheetA.npz')['parts']]
H=np.load('ha_q.npz');V,F=H['V'],H['F'][:,:4];T=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];r=np.random.default_rng(1);c=V[T];a=np.linalg.norm(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=1);i=r.choice(len(T),3000000,p=a/a.sum());u=r.random((len(i),2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);S=c[i,0]+(c[i,1]-c[i,0])*u[:,:1]+(c[i,2]-c[i,0])*u[:,1:]
O=np.array([-20,-20,104.]);h=.14;G=np.zeros((290,290,350),np.float32);k=((S-O)/h).round().astype(int);k=k[((k>=0)&(k<G.shape)).all(1)];G[k[:,0],k[:,1],k[:,2]]=1;G=nd.gaussian_filter(nd.binary_dilation(G>0).astype(np.float32),.6)
m=np.where(np.isin(pt,[parts.index('head'),parts.index('chest')])&(P[:,2]>108))[0]
D=r.normal(size=(40,3));D/=np.linalg.norm(D,axis=1,keepdims=True);st=np.r_[np.arange(.3,1.6,.16),np.arange(1.7,6.2,.3)];wt=np.exp(-np.maximum(st-1.8,0)/2.2)
def run(q):
    p,n=P[q],N[q];ax=n+np.array([0,-.35,.75],np.float32);ax/=np.linalg.norm(ax,axis=1,keepdims=True);s=np.zeros(len(q))
    for d in D:
        v=ax*1.05+d;v/=np.linalg.norm(v,axis=1,keepdims=True);b=np.zeros(len(q))      # most ways go up and to the front, where the light is
        for t,w in zip(st,wt):x=(p+n*.05+v*t-O)/h;b=np.maximum(b,nd.map_coordinates(G,x.T,order=1,mode='constant')*w)
        s+=b
    return s/len(D)
st2=m[::3];o=np.zeros(len(P),np.float32)
with TP(4) as ex:s=np.concatenate(list(ex.map(run,np.array_split(st2,16))))
from scipy.spatial import cKDTree
d,i=cKDTree(P[st2]).query(P[m],k=12,workers=-1);w=np.exp(-(d/.16)**2)+1e-6;o[m]=(s[i]*w).sum(1)/w.sum(1);
# a wide soft part goes on around the sharp one, as the sheet paints it: about 1 cm of warm half shade beside every lock
q=m[::12];d,i=cKDTree(P[q]).query(P[m],k=60,workers=-1);w=np.exp(-(d/.75)**2)+1e-6;b=(o[q][i]*w).sum(1)/w.sum(1);o[m]=np.maximum(o[m],.55*o[m]+.62*b);np.save('hsh.npy',o.clip(0,1));print('shadow mean',o[m].mean().round(3),'max',o[m].max().round(2))
