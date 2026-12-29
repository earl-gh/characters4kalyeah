# picture of any part from a color rule in space: each dot of the sheet knows its place and direction on the resting body
import numpy as np,numba as nb
@nb.njit(cache=True)
def _r(U,T,R,B,I):
    for t in range(len(T)):
        a=U[t,0]*R;b=U[t,1]*R;c=U[t,2]*R;x0=int(max(np.floor(min(a[0],b[0],c[0]))-1,0));x1=int(min(np.ceil(max(a[0],b[0],c[0]))+1,R-1));y0=int(max(np.floor(min(a[1],b[1],c[1]))-1,0));y1=int(min(np.ceil(max(a[1],b[1],c[1]))+1,R-1));d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-12:continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px=x+.5;py=y+.5;u=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/d;v=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/d;w=1-u-v;m=min(u,v,w)
                if m>-1e-6 or (m>-.35 and I[y,x]<0 and False):B[y,x,0]=u;B[y,x,1]=v;B[y,x,2]=w;I[y,x]=t
def raster(uv,R):      # uv: triangles x 3 x 2, first line of the picture is v=1
    U=uv.copy();U[...,1]=1-U[...,1];B=np.zeros((R,R,3));I=np.full((R,R),-1,np.int64);_r(U.astype(np.float64),np.zeros((len(U),1)),R,B,I);return B,I
def grow(im,I,n=8):
    import cv2
    v=(I>=0).astype(np.float32);o=im.astype(np.float32).copy();k=np.ones((3,3),np.float32)
    for _ in range(n):
        s=cv2.filter2D(o*v[...,None],-1,k);w=cv2.filter2D(v,-1,k);m=(v==0)&(w>0);o[m]=s[m]/w[m][:,None];v[m]=1
    return o
def tris(F,U):
    q=F[:,3]>=0;return np.r_[F[:,:3],F[q][:,[0,2,3]]],np.r_[U[:,:3],U[q][:,[0,2,3]]]
