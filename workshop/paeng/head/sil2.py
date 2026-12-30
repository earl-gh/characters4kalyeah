# his painted rest head laid on the sheet: outline, ears, hairline, brows, eyes, mouth. python3 sil2.py out.png
import json,base64,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
K,MX,CZ,CY=18.15,543.,130.9,871.
J=json.load(open('site/paeng.json'));f=lambda k,t,w:np.frombuffer(base64.b64decode(J[k]),t).reshape(-1,w)
V=f('v',np.float32,len(base64.b64decode(J['v']))//4//J['n']).astype(float)[:,:3];T=f('T',np.uint16,3).astype(int);U=np.frombuffer(base64.b64decode(J['uv']),np.uint16 if len(base64.b64decode(J['uv']))//J['n']==4 else np.float32).reshape(J['n'],-1).astype(float)

def vn():
    n=np.zeros_like(V);k=np.round(V*50).astype(np.int64);_,q=np.unique(k,axis=0,return_inverse=True);q=q.ravel();f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);m=np.zeros((q.max()+1,3));[np.add.at(m,q[T[:,i]],f) for i in range(3)];n=m[q];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
NN=vn();LIT=1
KK=36.3;N_=1500;cz=147.
def ren(ax='front'):
    grp=np.zeros(len(T),int);
    for k,(a,n,_) in enumerate(J['grp']):grp[a//3:(a+n)//3]=k
    tx={0:np.asarray(Image.open('site/a.png').convert('RGB')).astype(float),4:np.asarray(Image.open('site/h.png').convert('RGB')).astype(float)}
    pt=np.array(J['part']);ok=np.isin(pt[T[:,0]],['head','scalp','chest','tank','arm_l','arm_r'])&((grp==0)|(grp==4))
    if ax=='front':X=N_/2+V[:,0]*KK;D=-V[:,1]
    elif ax=='back':X=N_/2-V[:,0]*KK;D=V[:,1]
    else:X=N_/2+(V[:,1]-2)*KK;D=V[:,0]
    Y=N_/2-(V[:,2]-cz)*KK;im=np.full((N_,N_,3),205.);zb=np.full((N_,N_),-1e9);pid=np.zeros((N_,N_),int)
    pn={p:i+1 for i,p in enumerate(['head','scalp','chest','tank','arm_l','arm_r'])}
    for t in np.where(ok)[0]:
        a,b,c=T[t];x=X[[a,b,c]];y=Y[[a,b,c]];de=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(de)<1e-9:continue
        x0,x1,y0,y1=max(0,int(np.ceil(x.min()))),min(N_-1,int(x.max())),max(0,int(np.ceil(y.min()))),min(N_-1,int(y.max()))
        if x1<x0 or y1<y0:continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));r=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/de;s=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/de;m=(r>=-1e-6)&(s>=-1e-6)&(r+s<=1+1e-6)
        z=D[a]*(1-r-s)+D[b]*r+D[c]*s;m&=z>zb[y0:y1+1,x0:x1+1]
        if not m.any():continue
        u=U[a][None]*(1-r-s)[...,None]+U[b][None]*r[...,None]+U[c][None]*s[...,None];A=tx[grp[t]];h,w=A.shape[:2];c_=A[(((1-u[...,1])%1)*(h-1)).astype(int),((u[...,0]%1)*(w-1)).astype(int)]
        
        if LIT:nq=NN[a]*(1-r-s)[...,None]+NN[b]*r[...,None]+NN[c]*s[...,None];l1=np.clip(nq@np.array([-.35,-.72,.60]),0,1);c_=np.clip(c_*(.50+.92*l1)[...,None],0,255)
        zb[y0:y1+1,x0:x1+1][m]=z[m];im[y0:y1+1,x0:x1+1][m]=c_[m];pid[y0:y1+1,x0:x1+1][m]=pn[pt[a]]
    return im.astype(np.uint8),pid
def sheet():
    S=Image.open('/home/user/characters4kalyeah/sheets/C6 Paeng.jpg').convert('RGB');cy=CY-(cz-CZ)*K;w=N_/2/KK*K;return np.asarray(S.crop((round(MX-w),round(cy-w),round(MX+w),round(cy+w))).resize((N_,N_),Image.LANCZOS))
if __name__=='__main__':
    im,pid=ren();a=sheet();np.savez('_sil.npz',im=im,pid=pid,sh=a);sd,_=ren('side')
    o=np.concatenate([a,(a*.5+im*.5).astype(np.uint8),im,sd],1);Image.fromarray(o).resize((2400,600),Image.LANCZOS).save(sys.argv[1])
