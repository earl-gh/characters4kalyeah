"""reads the pictures of round360.js: view(yaw,pitch) -> colors, and for every dot the number of the texel of sheet A (or -1)"""
import numpy as np,cv2
Z=np.load('rasA.npz');I=Z['I'].astype(int);N=2048;M=np.full((N,N),-1,int);M[I[:,0],I[:,1]]=np.arange(len(I))
def view(y,p=0):
    c=cv2.imread(f't/r360_{y}_{p}_c.png')[...,::-1].astype(np.float32);q=cv2.imread(f't/r360_{y}_{p}_p.png')[...,::-1].astype(int);u=(q[...,0]*16+q[...,2]//16)/4095;v=(q[...,1]*16+q[...,2]%16)/4095
    X=np.clip((u*N).astype(int),0,N-1);Y=np.clip(((1-v)*N).astype(int),0,N-1);e=M[Y,X].copy();e[q.sum(-1)==0]=-1;return c,e
