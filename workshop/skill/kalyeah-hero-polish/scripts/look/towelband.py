"""Jumong: the towel lies on the strap with a soft rolled end, the headband lies on the temples. python3 towelband.py IN.json OUT.json"""
import sys,json,base64,numpy as np
from midl import load
from bk import samp
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import PchipInterpolator as PI
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));enc=lambda a:base64.b64encode(np.ascontiguousarray(a,np.float32).tobytes()).decode();nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def run(a,b):
    J,v,nn,T,sr,p=load(a);o=v.copy();w=J['tow'];W,H=w['w'],w['h'];tw=np.where(p=='towel')[0];s=sr[tw]-w['o'];net=np.zeros((H*W,3));net[s]=v[tw];net=net.reshape(H,W,3);new=net.copy()
    P=np.concatenate([samp(v,T,p,q,9) for q in('tank','chest','head')]);P=P[(P[:,2]<126)&(P[:,2]>112)&(P[:,1]>-9)];K=cKDTree(P[:,:2])
    def top(x,y):
        q=K.query_ball_point([x,y],.55);return P[q,2].max() if q else np.nan
    cw=np.array([1-sm((min(c,W-1-c)-4.5)/3.5) for c in range(W)]);R=8;Z=np.zeros((R+1,W))
    for c in range(W):      # straight rows from the back of the shoulder to one soft front end
        c1=min(c,W-1-c);y1=net[R,c,1];ye=-3.6+.10*(c1-3)**2*(c1<3)
        for r in range(R+1):
            u=r/R;new[r,c,0]=net[R,c,0]*(.985+.015*u);new[r,c,1]=ye+(y1-ye)*u;t=top(*new[r,c,:2]);Z[r,c]=t if t==t else np.nan
    for r in range(R+1):      # no strap under a point: the height of the nearest place that has one
        k=np.isfinite(Z[r]);Z[r]=np.interp(np.arange(W),np.where(k)[0],Z[r][k])
    S_=gaussian_filter(Z,(1.1,1.0),mode='nearest');g=np.interp(np.arange(R+1),[0,1,2.5,5,8],[.55,.95,1.2,1.15,.8])[:,None];S_=np.maximum(S_+g,Z+.5);S_=np.maximum(gaussian_filter(S_,(.6,.6),mode='nearest'),Z+.48);e=sm((np.arange(R+1)-6.)/2.)[:,None];new[:R+1,:,2]=S_*(1-e)+np.maximum(net[:R+1,:,2],Z+.6)*e
    D=(new-net)*cw[None,:,None];D=np.stack([gaussian_filter(D[...,k],(.3,.45),mode='nearest') for k in range(3)],2)
    o[tw]+=D.reshape(-1,3)[s];B=np.frombuffer(base64.b64decode(J['towb']['b']),np.float32).reshape(-1,4);n=J['towb']['n'];f=J['towb']['f'];r=B[:,1].copy();r[f:]=H-1
    j=J['towb']['o']+np.arange(n);o[j]+=np.stack([map_coordinates(D[...,k],[r,B[:,0]],order=1,mode='nearest') for k in range(3)],1)
    # normals of the towel from its new form
    t=T[np.isin(p,['towelskin'])[T].all(1)];_,Q=np.unique(np.round(v,3),axis=0,return_inverse=True);Q=Q.ravel()
    def nor(X,t):
        N=np.zeros((Q.max()+1,3));m=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);[np.add.at(N,Q[t[:,e]],m) for e in range(3)];return nz(N)[Q]
    k=np.isin(p,['towelskin']);nn[k]=nz(nn[k]+(nor(o,t)-nor(v,t))[k])
    # the band and the hair on it come in at the temples
    k=np.isin(p,['band','hair']);x,y,z=v[:,0],v[:,1]+1,v[:,2];R=np.hypot(x,y);an=np.degrees(np.arctan2(np.abs(x),-y));d=PI([0,48,64,75,86,97,110,180],[0,0,.45,1.05,1.15,.7,0,0])(an)*sm((R-12.2)/.9)*sm((z-133)/6)*(1-sm((z-150)/7))*k
    o[:,0]-=x/np.maximum(R,1e-6)*d;o[:,1]-=y/np.maximum(R,1e-6)*d
    J['v']=enc(o);J['nn']=enc(nn);json.dump(J,open(b,'w'),separators=(',',':'));print('towel up',D[...,2].max().round(2),'down',D[...,2].min().round(2),'band in',d.max().round(2))
if __name__=='__main__':run(*sys.argv[1:3])
