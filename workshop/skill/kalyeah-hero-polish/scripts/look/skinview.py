"""Skin paint and normal map seen from the side, without any light. python3 skinview.py ing|jum OUT"""
import sys
from wearlib import *
from PIL import Image
h=sys.argv[1];f=dict(jum='jumong',ing='inggo')[h];SITE=f'../new_{h}/site/'
J,v,nn,T,sr,p=load(SITE+f+'.json');uv=np.frombuffer(base64.b64decode(J['uv']),np.float32).reshape(-1,2);T=T.reshape(-1,3);print(J['grp'])
al=np.asarray(Image.open(SITE+'a.png').convert('RGB'));no=np.asarray(Image.open(SITE+'n.png').convert('RGB'))
t=T[:J['grp'][0][1]//3];t=t[np.isin(p[t],['head','chest','arm_l','arm_r']).all(1)]
def view(img,az,c,K=28,R=700):
    a=np.radians(az);r=np.array([np.cos(a),np.sin(a),0]);d=np.array([np.sin(a),-np.cos(a),0])
    q=v-np.array(c);x=q@r*K+R/2;y=R/2-q[:,2]*K;z=q@d;n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])@d
    o=np.full((R,R,3),90,np.uint8);Z=np.full((R,R),-1e9);H=img.shape[0]
    for a_ in t[n>0]:
        X=np.c_[x[a_],y[a_]];lo=np.maximum(np.floor(X.min(0)).astype(int),0);hi=np.minimum(np.ceil(X.max(0)).astype(int)+1,R)
        if (hi<=lo).any():continue
        gy,gx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]];M=np.array([X[1]-X[0],X[2]-X[0]]).T;D=np.linalg.det(M)
        if abs(D)<1e-9:continue
        w=np.einsum('ij,j...->i...',np.linalg.inv(M),np.array([gx-X[0,0],gy-X[0,1]]));b=np.array([1-w[0]-w[1],w[0],w[1]]);k=(b>-1e-6).all(0);zz=np.tensordot(z[a_],b,1);k&=zz>Z[gy,gx]
        u=np.tensordot(uv[a_].T,b,1);Z[gy[k],gx[k]]=zz[k];o[gy[k],gx[k]]=img[(np.clip(1-u[1][k],0,.9999)*H).astype(int),(np.clip(u[0][k],0,.9999)*H).astype(int)]
    return o
if __name__=='__main__':
    z=124 if h=='ing' else 126;V=[(75,(9,-2,z)),(125,(9,2,z)),(30,(8,-3,z-5)),(-110,(-9,2,z))]
    Image.fromarray(np.vstack([np.hstack([view(i,*q) for q in V]) for i in(al,no)])).save(sys.argv[2])
