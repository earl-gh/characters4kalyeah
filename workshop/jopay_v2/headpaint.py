import numpy as np,cv2,sys
from bake import *
from fit import BS,pn
from PIL import Image
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
FP=np.load('facepic.npy');SKIN=np.array([168,120,75.]);LIFT=1.0;LIP=([186,90,66.],.80)
OZ=np.array([140.72,141.0,141.4,142.4,143.7,145.0,146.4,147.7,149.0,150.3,151.7,154.3,157.0,160,170]);OX=np.array([0,2.3,3.9,5.7,7.65,9.4,10.65,11.6,12.2,12.7,13.0,13.2,13.25,13.2,13.])
def samp(img,x,z):
    sh=x.shape;n=x.size;k=-n%1024;f=lambda a:np.pad(a.ravel(),(0,k)).reshape(-1,1024).astype(np.float32)
    return cv2.remap(img,f((x+16)*40-.5),f((168-z)*40-.5),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3)[:n].reshape(*sh,3)
def skin(P,N):
    x,y,z=P[...,0],P[...,1],P[...,2];c=np.ones(P.shape)*SKIN
    warm=np.exp(-(((np.abs(x)-9)/4)**2+((z-148)/4)**2))*(y<0);c*=1+warm[...,None]*np.array([.02,-.05,-.03])
    ear=sm((np.abs(x)-13.8)/1.5)*(z>149)*(z<163);c=c*(1-.55*ear[...,None])+.55*ear[...,None]*np.array([176,112,72.])
    return c
from scipy.spatial import cKDTree
def face(P,N):
    x,y,z=P[...,0],P[...,1],P[...,2];b=skin(P,N);f=samp(FP,x,z)
    ho=np.interp(z,OZ,OX);w=sm((ho-.9-np.abs(x))/2.6)*sm((z-141.3)/1.6)*sm((-N[...,1]-.12)/.35)*sm((166.2-z)/2.2)*(y<-3)
    # the middle of the forehead is hidden by hair on the sheet: plain skin
    hid=np.maximum(sm((z-161.2)/2.)*sm((4.0-np.abs(x))/2.4),sm((z-163.9)/1.5));w=w*(1-hid)
    # hair shadow of the sheet is no skin: only the brow itself is taken over, plain skin over it and at both ends. The dirty patch over each corner of the mouth is mostly taken out
    u=np.abs(x);bz=np.interp(u,[2.7,3.4,5.8,8.5,10.7,11.6],[160.9,161.55,163.0,163.75,163.15,162.6]);th=np.interp(u,[2.7,3.4,5.8,8.5,10.7,11.6],[.62,.72,.72,.58,.28,.1])
    w=w*(1-sm((z-bz-th)/.34));w=w*(1-sm((3.35-u)/.4)*sm((z-159.7)/.9));w=w*(1-sm((u-10.9)/.7)*sm((z-159.6)/.8))
    for mx,mz in((6.5,150.9),(-6.4,149.6)):w=w*(1-.96*np.exp(-(((x-mx)/1.9)**2+((z-mz)/1.35)**2)**2))
    # the short dark tick of the sheet across each end of the mouth looks like a cut in 3D: plain skin, the corner itself is soft
    for mx,mz in((6.0,149.2),(-5.8,147.9)):w=w*(1-.95*np.exp(-(((x-mx)/1.15)**2+((z-mz)/1.2)**2)**2))
    for mx,mz in((5.6,150.0),(-5.4,148.7)):w=w*(1-.95*np.exp(-(((x-mx)/1.1)**2+((z-mz)/.62)**2)**2))
    # cheeks and sides of the jaw: the soft shade of the sheet turns into a gray patch in the light of the page, so plain skin there. Mouth, nose and eyes keep the sheet
    ed=np.interp(z,[142,146,148.4,151.5,154.5],[2.6,3.6,6.9,6.9,6.0]);w=w*(1-sm((u-ed)/1.5)*sm((155.2-z)/1.4))
    w=w*(1-.30*sm((z-158.9)/.8)*sm((bz-th-z)/.6)*(y<0))      # the lid is a little less red, the light of the page warms it already
    c=b*(1-w[...,None])+f*w[...,None]
    # the lips: the sheet draws them almost in the color of the skin and in the light of the page they looked pale. Natural rose brown inside the outline of the sheet, its light and dark stay
    lu=np.interp(x,[-5.2,-4.3,-3,-2,-1.2,0,1,2,3,4,4.7,5.5],[147.55,147.75,148.0,148.25,148.42,148.42,148.6,148.75,148.75,148.6,148.5,148.8]);ld=np.interp(x,[-5.2,-4.4,-3.5,-2,-.8,1,2.2,3.2,4.2,5.0,5.5],[147.5,147.1,146.85,146.55,146.45,146.5,146.75,147.05,147.55,148.2,148.75])
    lp=sm((lu-z)/.22+.5)*sm((z-ld)/.30+.5)*sm((x+5.3)/.9)*sm((5.6-x)/.9)*(y<-5)*LIP[1];lm=(c@np.array([.3,.59,.11]))/(SKIN@np.array([.3,.59,.11]))
    c=c*(1-lp[...,None])+lp[...,None]*np.array(LIP[0])*np.clip(.25+.75*lm,.3,1.12)[...,None]
    # the lash line of the sheet: thin at the nose, thick to the outside, ends in a small point
    L=np.array([(602,569),(609,556),(618,545),(630,534),(645,526),(660,522.5),(675,522.5),(688,526),(700,532),(712,535),(723,531)],float);L=np.c_[(L[:,0]-547)/15.1,156.3-(L[:,1]-570)/15.1];q=np.linspace(0,1,120);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];s_/=s_[-1];Q=np.c_[np.interp(q,s_,L[:,0]),np.interp(q,s_,L[:,1])+.10]
    d,i=cKDTree(Q).query(np.stack([np.abs(x),z],-1));wd=np.interp(q[i],[0,.1,.4,.75,.9,1],[.03,.10,.20,.30,.24,.02]);k=sm((wd-d)/.10+.5)*(y<-6)*.88
    return c*(1-k[...,None])+np.array([44,24,16.])*k[...,None]
E_=dict(R=1.92)
def eye(P,C,R,s):      # white, iris, pupil and one light of the sheet, seen straight from the front
    d=nz(P-C);dx=d[...,0]*s*R;dz=d[...,2]*R;r=np.hypot(dx,dz);r=np.where(d[...,1]>0,9,r);aa=lambda e,w=.045:sm((e-r)/w+.5)
    c=np.ones(P.shape)*np.array([212,190,180.]);c*=(1-.10*sm((r-2.2)/1.4))[...,None];c*=(1-.45*sm((dz-.25)/1.4))[...,None]
    t=np.clip(r/E_['R'],0,1);iris=np.array([74,42,16.])+(np.array([146,86,26.])-np.array([74,42,16.]))*sm((-dz+.35)/1.6)[...,None]*sm((1.02-t)/.3)[...,None];iris*=(1-.45*sm((dz+.1)/1.3))[...,None]
    ang=np.arctan2(dz,dx);iris*=(1+.05*np.sin(ang*17+3*np.sin(ang*5))*sm((t-.45)/.2)*sm((1-t)/.2))[...,None];iris*=(1-.45*sm((t-.86)/.12))[...,None]
    c=c*(1-aa(E_['R'],.07)[...,None])+iris*aa(E_['R'],.07)[...,None];p=aa(.93,.09)[...,None];c=c*(1-p)+np.array([38,23,14.])*p
    X=d[...,0]*R;h=np.hypot(X+1.0,dz-.42);g=sm((.27-h)/.06+.5)[...,None];c=c*(1-g)+255*g;h=np.hypot(X-.75,dz+.95);g=.35*sm((.38-h)/.3)[...,None];return c*(1-g)+np.array([205,150,90.])*g
if __name__=='__main__':
    from mj import out
    H=np.load('headj.npz',allow_pickle=True);h0=np.load('h0.npz');V,F=H['V'],H['F'];fi=np.where(BS['FP']==pn.index('head'))[0];LB=np.load('../n43/lod0.npz');U=LB['UV'][fi].astype(float);m=F>=0
    u0=U[m].min(0);sc=.98/np.ptp(U[m],axis=0).max();U=(U-u0)*sc+.01;U[~m]=0;R=2048
    T,TU=tris(F,U);n=np.zeros_like(V);k=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);[np.add.at(n,T[:,i],k) for i in range(3)];n=nz(n)
    B,I=raster(TU,R);ok=I>=0;t=T[I[ok]];b=B[ok];P=(V[t]*b[...,None]).sum(1);N=nz((n[t]*b[...,None]).sum(1));tg=H['tag'];im=np.zeros((R,R,3));c=face(P[None],N[None])[0]
    for q,s in(('l',1),('r',-1)):
        e=(tg[t]=='ball'+q).all(1);c[e]=eye(P[e][None],H['CJ']*[s,1,1],float(H['RJ']),s)[0]
    # inside of the mouth and edge of the lids
    im[ok]=np.clip(c,0,255);im=grow(im,I);Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save('head_c.png');out('hp.json',V,F,None,U)
    BJ=H['bl'];out('hpb.json',V+BJ.sum(0),F,None,U)
