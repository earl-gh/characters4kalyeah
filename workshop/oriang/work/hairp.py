"""color of the hair: black crown, copper ends. The two paints meet along the strands, never on a level line. Writes hair/h_c, h_n, h_r .png and hair/net.npz"""
import sys,pickle;sys.path.insert(0,'../../skill/scripts/wear')
from hairsculpt import *
import trimesh
O='hair/h';S=pickle.load(open(O+'_S.pkl','rb'));v,f=pickle.load(open(O+'_lo.pkl','rb'));SZ=2048
v,n,u,i=unwrap(trimesh.Trimesh(v,f,process=False),SZ);b=bake(S,v,n,u,i,SZ)
INK_=((17,18,20),(31,34,38),(56,64,72),(43,49,57),(8,8,10),(10,10,12));COP=((92,38,17),(146,63,25),(196,98,42),(172,70,24),(58,22,11),(40,16,9))
from concurrent.futures import ThreadPoolExecutor as TP
with TP(2) as e:list(e.map(lambda a:paint(S,b,O+a[0],a[1],a[2],a[3],a[4],a[5],hairs=.06),(('k',INK_,.3,(96,108,122),.20,.06),('o',COP,.6,(232,146,78),.70,.10))))
A=np.asarray(Image.open(O+'k_c.png')).astype(float);B=np.asarray(Image.open(O+'o_c.png')).astype(float);m=b['m'];X,own,ac,al,uu=b['X'],b['own'],b['ac'],b['al'],b['u']
R=np.random.default_rng(8);z=nd.gaussian_filter(R.standard_normal((900,900)),(50,2.4),mode='wrap');z/=z.std();o=R.uniform(0,900,(len(S.M),2));st=nd.map_coordinates(z,[(al*20+o[own,0])%900,(ac*20+o[own,1])%900],order=1,mode='grid-wrap');lot=R.uniform(-1,1,len(S.M))[own]
az=np.abs(np.degrees(np.arctan2(X[:,0],-(X[:,1]-.4))));edge=np.interp(az,[0,18,35,55,75,95,125,180],[136.6,139.0,140.6,139.6,137.4,135.0,133.4,131.2])      # from the sheet: height where black turns to copper, way round
k=sm((edge-X[:,2]+1.5*st+1.6*lot)/6.5+.18);k=np.maximum(k,.0);mid=(np.abs(X[:,0])<3.4)&(X[:,1]<-8);k=np.where(mid&(X[:,0]>-.8),k*.25,k)      # the lock in the middle of the forehead stays black
from scipy.spatial import cKDTree
s_=slice(None,None,9);tr=cKDTree(X[s_]);k=np.concatenate([e for e in TP(4).map(lambda q:(lambda di:(np.exp(-(di[0]/.30)**2)*k[s_][di[1]]).sum(1)/np.maximum(np.exp(-(di[0]/.30)**2).sum(1),1e-9))(tr.query(q,k=28)),np.array_split(X,16))])      # no step between two locks
K=np.zeros(m.shape);K[m]=k;ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);K=nd.gaussian_filter(K[tuple(ix)],1.2)[...,None]
C=A*(1-K)+B*K+np.array([70,16,4.])*(K*(1-K))*1.0;Image.fromarray(C.clip(0,255).astype(np.uint8)).save(O+'_c.png')
import shutil;shutil.copy(O+'k_n.png',O+'_n.png');shutil.copy(O+'k_r.png',O+'_r.png');np.savez('hair/net.npz',v=v,n=n,u=u,i=i)
