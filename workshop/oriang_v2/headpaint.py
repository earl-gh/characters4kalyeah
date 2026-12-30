"""Oriang's face paint: the sheet inside the traced outline, plain skin around it, eyes on their balls. face(P,N) and eye(P,C,R,s) give colors for points in space"""
import numpy as np,cv2,earo
from bake import *
from PIL import Image
from scipy.spatial import cKDTree
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
FP=np.load('facepic.npy');SKIN=np.array([176,119,75.])
OZ=np.array([119.0,119.15,119.5,120,121,122,123,124,125,126,127,128,129,131,133,135,140]);OX=np.array([0,2.,3.,4.1,5.7,6.9,7.9,8.65,9.15,9.6,9.9,10.05,10.15,10.2,10.1,9.9,9.6])
def samp(img,x,z):
    sh=x.shape;n=x.size;k=-n%1024;f=lambda a:np.pad(a.ravel(),(0,k)).reshape(-1,1024).astype(np.float32)
    return cv2.remap(img,f((x+16)*40-.5),f((145-z)*40-.5),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3)[:n].reshape(*sh,3)
def skin(P,N):
    x,y,z=P[...,0],P[...,1],P[...,2];c=np.ones(P.shape)*SKIN;u=np.abs(x)
    warm=np.exp(-(((u-6.6)/2.6)**2+((z-127.8)/2.4)**2))*(y<-6);c*=1+warm[...,None]*np.array([.03,-.05,-.05])
    ear=sm((u-10.0)/.8)*sm((z-125.3)/.8)*(z<135.5)*sm((y+6.2)/.8);d,l=earo.shade(y,z);o=np.clip(N[...,0]*np.sign(x)*2+.2,0,1)*ear;c=c*(1+ear[...,None]*np.array([.02,-.05,-.04]))
    c=c*(1-(o*d)[...,None]*np.array([.36,.50,.56]));return c*(1+(o*l)[...,None]*np.array([.07,.08,.09]))
LUP=np.array([(2.6,131.45),(2.75,131.6),(3.0,131.98),(3.3,132.5),(3.6,132.98),(4.0,133.42),(4.5,133.75),(5.0,133.88),(5.5,133.92),(6.0,133.87),(6.5,133.72),(7.0,133.48),(7.5,133.2),(8.0,132.93),(8.5,132.72),(8.75,132.72)])
def face(P,N):
    x,y,z=P[...,0],P[...,1],P[...,2];u=np.abs(x);b=skin(P,N);f=samp(FP,x,z);ho=np.interp(z,OZ,OX)
    w=sm((ho-.9-u)/2.2)*sm((z-119.9)/1.6)*np.maximum(sm((-N[...,1]-.10)/.35),sm((6-u)/1.)*sm((z-122.5)/1)*sm((130.5-z)/1))*(y<-6)
    top=np.interp(u,[0,1.7,2.0,2.6,3.2,4.2,5.5,7.,8.,8.8],[134.6,134.8,135.8,136.12,136.42,136.68,136.78,136.5,136.0,135.2]);w=w*(1-sm((z-top)/.28))
    w=w*(1-sm((u-8.5)/.7)*sm((z-133.0)/.6))      # hair shadow of the sheet beside the brow is no skin
    w=np.where(u<1.9,w*(1-.75*sm((z-133.4)/1.6)),w)
    # rested eyes: half of the shade under them goes. No marks outside the corners of the mouth, soft wings of the nose
    q=.55*np.exp(-(((u-5.6)/3.2)**2+((z-130.55)/.75)**2)**2)*(z<131.45);w=w*(1-q);q=.8*np.exp(-((u-8.0)/1.3)**2-((z-130.9)/.8)**2)*(z<np.interp(u,[7,8.45,9],[131.7,132.5,132.6]));w=w*(1-q)
    q=np.maximum(np.exp(-(((x-5.75)/.72)**2+((z-125.25)/.8)**2)**1.5),np.exp(-(((x+4.95)/.72)**2+((z-124.7)/.8)**2)**1.5));w=w*(1-.8*q)
    c=b*(1-w[...,None])+f*w[...,None]
    # lash line of the sheet, thin at the nose, thicker to the outside
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LUP,axis=0),axis=1))];s/=s[-1];q=np.linspace(0,1,160);Q=np.c_[np.interp(q,s,LUP[:,0]),np.interp(q,s,LUP[:,1])+.05];d,i=cKDTree(Q).query(np.stack([u,z],-1));wd=np.interp(q[i],[0,.08,.35,.75,.93,1],[.02,.06,.13,.20,.15,.02]);k=sm((wd-d)/.08+.5)*(y<-6)*.85
    return c*(1-k[...,None])+np.array([46,24,18.])*k[...,None]
E_=dict(R=1.36,z=.03,x=-.12)      # iris of the sheet: size, height and place against the middle of the ball
def eye(P,C,R,s):
    d=nz(P-C);X=d[...,0]*R;dx=X*s-E_['x'];dz=d[...,2]*R-E_['z'];r=np.hypot(dx,dz);r=np.where(d[...,1]>0,9,r);aa=lambda e,w=.045:sm((e-r)/w+.5);R1=E_['R']
    c=np.ones(P.shape)*np.array([206,176,156.]);c*=(1-.18*sm((np.abs(dx)-1.6)/1.2))[...,None];c*=(1-.55*sm((dz-.05)/1.0))[...,None]
    t=np.clip(r/R1,0,1);iris=np.array([66,34,16.])+(np.array([138,78,22.])-np.array([66,34,16.]))*sm((-dz+.15)/1.0)[...,None]*sm((1.03-t)/.3)[...,None];iris*=(1-.55*sm((dz+.02)/.75))[...,None]
    a=np.arctan2(dz,dx);iris*=(1+.05*np.sin(a*17+3*np.sin(a*5))*sm((t-.45)/.2)*sm((1-t)/.2))[...,None];iris*=(1-.40*sm((t-.86)/.12))[...,None]
    k=aa(R1,.07)[...,None];c=c*(1-k)+iris*k;p=aa(.55,.16)[...,None];c=c*(1-p)+np.array([40,20,14.])*p
    h=np.hypot(X-(-.13-.12*s*0-(.0)),dz-.36);g=sm((.18-h)/.05+.5)[...,None];c=c*(1-g)+252*g;h=np.hypot(dx,dz+.75);g=.28*sm((.5-h)/.45)[...,None];return c*(1-g)+np.array([190,118,48.])*g
if __name__=='__main__':
    from fit import BS,pn;from mj import out
    H=np.load('headj.npz',allow_pickle=True);V,F=H['V'],H['F'];fi=np.where(BS['FP']==pn.index('head'))[0];LB=np.load('../n43/lod0.npz');U=LB['UV'][fi].astype(float);m=F>=0
    u0=U[m].min(0);sc=.98/np.ptp(U[m],axis=0).max();U=(U-u0)*sc+.01;U[~m]=0;R=2048
    T,TU=tris(F,U);n=np.zeros_like(V);k=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);[np.add.at(n,T[:,i],k) for i in range(3)];n=nz(n)
    B,I=raster(TU,R);ok=I>=0;t=T[I[ok]];b=B[ok];P=(V[t]*b[...,None]).sum(1);N=nz((n[t]*b[...,None]).sum(1));tg=H['tag'];im=np.zeros((R,R,3));c=face(P[None],N[None])[0]
    # the edge of the lids inside: dark over the eye, the soft rose rim under it, then the white of the eye in shade where it meets the ball
    lid=np.isin(tg,['eyel','eyer']);r_=np.where(lid,H['row'],0).astype(float);rr=(r_[t]*b).sum(1);k=sm((rr-2.75)/.35);s_=np.sign(P[:,0]);C=H['CJ'];up=sm((P[:,2]-np.interp(np.abs(P[:,0]),[2.7,4,7,8.6],[131.7,132.3,132.4,132.7]))/.5)[:,None]
    rim=np.array([150,92,70.])*(1-up)+np.array([62,36,27.])*up;c=c*(1-k[:,None])+rim*k[:,None]
    k=sm((rr-3.45)/.3)[:,None];c=c*(1-k)+(np.array([165,134,117.])*(1-up)+np.array([92,68,57.])*up)*k
    for q,s in(('l',1),('r',-1)):
        e=(tg[t]=='ball'+q).all(1);c[e]=eye(P[e][None],H['CJ']*[s,1,1],float(H['RJ']),s)[0]
    im[ok]=np.clip(c,0,255);im=grow(im,I);Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save('head_c.png');out('hp.json',V,F,None,U);out('hpb.json',V+H['bl'].sum(0),F,None,U)
