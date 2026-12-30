"""the paint of Oriang's hair: the same strokes twice, once in soft black and once in copper, and a ragged border between them. The bangs turn copper along each lock, the rest by height: early at the sides, late in the middle of the back"""
from hairsculpt import *
import trimesh
BLACKO=((16,18,21),(28,31,35),(62,68,73),(44,49,54),(11,13,15),(12,13,15));COPPER=((74,35,19),(132,62,27),(196,103,46),(206,96,38),(52,25,16),(46,23,16))
def go(O):
    S=pickle.load(open(O+'_S.pkl','rb'));v,f=pickle.load(open(O+'_lo.pkl','rb'));SZ=int(os.environ.get('SIZE',2048));v,n,u,i=unwrap(trimesh.Trimesh(v,f,process=False),SZ);b=bake(S,v,n,u,i,SZ)
    paint(S,b,O+'k',BLACKO,.25,(92,101,107),.30,.075,hairs=.10);paint(S,b,O+'o',COPPER,.5,(226,142,78),.62,.07,hairs=.105)
    X=b['X'];own,al,ac,uu=b['own'],b['al'],b['ac'],b['u'];nm=len(S.M);seeds=np.array([m.seed for m in S.M]);R=np.random.default_rng(8);z=nd.gaussian_filter(R.standard_normal((900,900)),(70,5),mode='wrap');z/=z.std();o=R.uniform(0,900,(nm,2));ns=nd.map_coordinates(z,[(al*20+o[own,0])%900,(ac*20+o[own,1])%900],order=1,mode='grid-wrap')
    side=np.abs(np.degrees(np.arctan2(X[:,0],-(X[:,1]+2))));mid=np.interp(side,[0,70,95,125,150,180],[137.5,137.5,136.5,135.2,132.,129.]);off=R.uniform(-1.,1.,nm)
    kz=sm((mid+off[own]*1.3+2.*ns-X[:,2])/6.5+.5)
    bang=np.isin(seeds[own],[1,2,3,4,6,7,8,9,10,12,13]);st=np.select([seeds[own]==q for q in(1,2,3,4,6,7,8,9,10,12,13)],[.46,.50,.48,.62,1.2,.85,.46,.40,.52,1.2,.48],.5);kb=sm((uu-st+.05*ns)/.30);kb=np.maximum(kb,kz*(X[:,2]<137));cur=np.isin(seeds[own],[11,51]);k=np.where(bang,kb,kz);k=np.where(cur,np.maximum(k,.95),k)
    rs=np.random.default_rng(5).choice(len(X),min(90000,len(X)),False);k=k[rs][cKDTree(X[rs]).query(X,7,workers=-1)[1]].mean(1);k=k*(.90+.10*np.clip(ns,-1,1));m=b['m'];K=np.zeros((SZ,SZ),np.float32);K[m]=k;ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);K=K[tuple(ix)];K=nd.gaussian_filter(K,.5)[...,None]
    rd=lambda q:np.asarray(Image.open(q)).astype(np.float32)
    for c in 'cnr':a=rd(f'{O}k_{c}.png')*(1-K)+rd(f'{O}o_{c}.png')*K;Image.fromarray(a.clip(0,255).astype(np.uint8)).save(f'{O}_{c}.png')
    np.savez(O+'_m.npz',v=v,n=n,u=u,i=i);print('hair paint',v.shape,i.shape)
