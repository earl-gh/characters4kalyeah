import json,numpy as np,scipy.sparse as sp
from scipy.sparse.csgraph import connected_components as cc
from PIL import Image
B=json.load(open('old/site/hero.json'));Z=np.load('old/hero.npz');S=B['S']
OV=(Z['v0']-[0,0,Z['v0'][:,2].min()])*S;OT=Z['lv0'][Z['T0']];UV=Z['uv0'][Z['T0']];c=OV[OT].mean(1)
w=np.unique(np.round(OV,2),axis=0,return_inverse=True)[1].ravel();T=w[OT];e=np.r_[T[:,:2],T[:,1:]];L=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(w.max()+1,)*2))[1][T[:,0]]
n=np.bincount(L);o=np.argsort(-n,kind='stable');r=np.empty(len(n),int);r[o]=np.arange(len(n));P=r[L]
im=np.asarray(Image.open('old/alb.png').convert('RGB')).astype(float)
bw=np.array([(1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)]);u=np.einsum('kj,ijc->ikc',bw,UV);N=len(im);px=np.median(im[np.clip(((1-u[...,1])*N).astype(int),0,N-1),np.clip((u[...,0]*N).astype(int),0,N-1)],1)
if __name__=='__main__':
    nm=B['names'];
    for i in range(P.max()+1):
        m=P==i
        if m.sum()<4:continue
        v=OV[OT[m]].reshape(-1,3);print(i,m.sum(),v.min(0).round(1),v.max(0).round(1),np.median(px[m],0).round())
