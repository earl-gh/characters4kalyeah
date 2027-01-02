"""Oriang's face paint: the sheet inside the traced outline, plain skin around it, eyes on their balls. face(P,N) and eye(P,C,R,s) give colors for points in space"""
import numpy as np,cv2,earo
from bake import *
from PIL import Image
from scipy.spatial import cKDTree
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
FP=np.load('facepic.npy');SKIN=np.array([176,119,75.])
OZ=np.array([119.0,119.15,119.5,120,121,122,123,124,125,126,127,128,129,131,133,135,140]);OX=np.array([0,2.2,3.35,4.5,6.05,7.25,8.15,8.85,9.35,9.7,9.95,10.1,10.18,10.2,10.1,9.9,9.6])
def samp(img,x,z):
    sh=x.shape;n=x.size;k=-n%1024;f=lambda a:np.pad(a.ravel(),(0,k)).reshape(-1,1024).astype(np.float32)
    return cv2.remap(img,f((x+16)*40-.5),f((145-z)*40-.5),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3)[:n].reshape(*sh,3)
def root(P):
    x,y,z=P[...,0],P[...,1],P[...,2];u=np.abs(x)
    # the roots of the hair on the skin, soft at the edge: temple, sideburn, behind the ear, nape. So no bare skin shows between hair and ear
    yl=np.interp(z,[127.2,128.5,131,134,137,140,143],[-5.2,-6.1,-6.7,-7.2,-8.0,-9.4,-11.5])+.10*np.sin(z*1.1);e=(u<np.interp(z,[126,130,134,136],[11.2,11.0,11.2,12.5]))*(u>5)
    t=sm((y-yl)/1.9)*sm((z-129.0)/2.6)*e*np.where(z<135.3,1-sm((y+5.6)/.7),1);t=np.maximum(t,sm((y-2.0)/3.2)*sm((z-119.6-.7*np.cos(x*1.1)-.12*np.sin(x*4.3))/7.)*(z<150));t=np.maximum(t,sm((z-143.5)/2.))
    return t
def skin(P,N):
    x,y,z=P[...,0],P[...,1],P[...,2];c=np.ones(P.shape)*SKIN;u=np.abs(x)
    warm=np.exp(-(((u-6.6)/2.6)**2+((z-127.8)/2.4)**2))*(y<-6);c*=1+warm[...,None]*np.array([.03,-.05,-.05])
    ear=sm((u-10.0)/.8)*sm((z-125.3)/.8)*(z<135.5)*sm((y+6.2)/.8);d,l=earo.shade(y,z);o=np.clip(N[...,0]*np.sign(x)*2+.2,0,1)*ear;c=c*(1+ear[...,None]*np.array([.02,-.05,-.04]))
    c=c*(1-(o*d)[...,None]*np.array([.44,.50,.50]));c=c*(1+(o*l)[...,None]*np.array([.07,.08,.09]))
    t=root(P)
    st=1+.10*np.sin(y*9+z*2.1)*np.sin(z*.9);return c*(1-.93*t[...,None])+np.array([44,30,27.])*st[...,None]*.93*t[...,None]
LUP=np.array([(2.62,131.48),(2.78,131.6),(3.0,131.95),(3.3,132.4),(3.6,132.84),(4.0,133.24),(4.5,133.6),(5.0,133.77),(5.5,133.82),(6.0,133.75),(6.5,133.55),(7.0,133.24),(7.5,132.92),(8.05,132.68),(8.6,132.72)])
import os
SHADE=np.load('shade.npy') if os.path.exists('shade.npy') else None      # light and shadow of the sheet (shademap.py)
NECK=np.array([-.34,-.44,-.48])      # warm shadow under the chin; painto.py puts the same one on the body part of the neck
def light(P,N,k=.95):
    from scipy.ndimage import map_coordinates as mc
    x,y,z=P[...,0],P[...,1],P[...,2];lx=np.interp(z,OZ,OX)-1.1;xs_=np.where(np.abs(x)<lx*.8,x,np.sign(x)*(lx*.8+lx*.2*np.tanh((np.abs(x)-lx*.8)/(lx*.2))));R=np.stack([mc(SHADE[...,i],[((142-z)*20-.5).ravel(),((xs_+14)*20-.5).ravel()],order=1,mode='nearest').reshape(x.shape) for i in range(3)],-1)
    fr=np.maximum(sm((-N[...,1]+.15)/.75),sm((7.6-np.abs(x))/1.5)*sm((z-120.5)/1.5)*sm((-y-7.)/2.5));side=np.array([-.17,-.24,-.26]);R=np.clip(R,[-.62,-.72,-.76],[.03,.03,.03])
    up=sm((z-136.5)/3.);R=R*(1-.6*up[...,None]);R=R*fr[...,None]+np.maximum(R,side)*(1-fr[...,None])      # from the side the edge of the front view is no edge: calm warm skin there
    al=sm((z-124.9)/.5)*sm((127.-z)/.5)*(1-sm((np.abs(x)-3.5)/1.5));R=np.where(R>0,R*(1-al[...,None]),R)
    low=sm((z-118.2)/2.2);R=R*low[...,None]+NECK*(1-low)[...,None]*sm((z-105.)/12.)[...,None];bk=sm((2.-y)/5.)
    u=np.abs(x);g=lambda cx,cz,sx,sz:np.exp(-((u-cx)/sx)**2-((z-cz)/sz)**2)
    w=.16*g(5.4,129.9,3.2,1.5)+.09*g(0,131.6,1.3,2.0)+.05+.17*g(5.4,131.2,2.7,.55)      # the game light is strongest and coldest on cheekbone and bridge: warmer and deeper there, as on the sheet
    ls=np.exp(-((x+2.1)/.95)**2-((z-128.2)/1.3)**2)*(y<-8);R=R-(.26*ls)[...,None]*np.array([.9,1.25,1.3])      # the side of the nose that the game light hits
    R=R-(w*fr*low)[...,None]*np.array([.75,1.05,1.35])
    return np.exp(k*R*bk[...,None])
def face(P,N):
    x,y,z=P[...,0],P[...,1],P[...,2];u=np.abs(x);b=skin(P,N);f=samp(FP,x,z);ho=np.interp(z,OZ,OX)
    w=sm((ho-.9-u)/2.2)*sm((z-119.9)/1.6)*np.maximum(sm((-N[...,1]-.10)/.35),sm((6-u)/1.)*sm((z-122.5)/1)*sm((130.5-z)/1))*(y<-6)
    top=np.interp(u,[0,1.7,2.0,2.6,3.2,4.2,5.5,7.,8.,8.8],[134.6,134.8,135.8,136.12,136.42,136.68,136.78,136.5,136.0,135.2]);w=w*(1-sm((z-top)/.28))
    bw=sm((z-np.interp(u,[2,4,6,8,9.2],[134.6,135.1,135.4,134.9,134.0]))/.25)*(1-sm((z-top)/.28))*sm((9.3-u)/.6)*sm((u-1.8)/.5)*(y<-6);w=np.maximum(w,bw)
    w=w*(1-sm((u-8.9)/.6)*sm((z-133.0)/.6))      # hair shadow of the sheet beside the brow is no skin
    w=np.where(u<1.9,w*(1-.75*sm((z-133.4)/1.6)),w)
    # rested eyes: half of the shade under them goes. No marks outside the corners of the mouth, soft wings of the nose
    q=.55*np.exp(-(((u-5.6)/3.2)**2+((z-130.55)/.75)**2)**2)*(z<131.45);w=w*(1-q);q=.8*np.exp(-((u-8.0)/1.3)**2-((z-130.9)/.8)**2)*(z<np.interp(u,[7,8.45,9],[131.7,132.5,132.6]));w=w*(1-q)
    w=w*(1-.75*np.exp(-((u-2.45)/.7)**2-((z-131.15)/.75)**2)*(1-sm((z-131.45)/.2)*sm((u-2.7)/.2)))      # no light spot in the inner corner
    w=w*(1-.90*sm((126.95-z)/.45)*sm((z-125.35)/.25)*np.exp(-(u/2.6)**6))      # plain skin between nose and lip: no dark wedge, no pale band
    w=w*(1-.95*np.exp(-(((u-2.72)/.50)**2+((z-127.0)/.55)**2)**1.5));w=w*(1-.60*np.exp(-((x-.2)/2.6)**2-((z-122.35)/.75)**2)*(z<123.05+.02*x*x))
    c=b*(1-w[...,None])+f*w[...,None]
    # no light band above the lip: in this zone the sheet may only be darker than plain skin, never lighter
    ml=np.interp(x,[-5.2,-4.3,0,2.5,4.9,5.8],[124.7,124.5,124.0,124.25,125.05,125.3]);m=(sm((z-ml)/.18)*sm((129.6-z)/3.2)*(1-sm((u-4.2)/4.2))*(y<-8))[...,None];lim=b*(1-.025*np.exp(-((z-125.45)/.55)**2)[...,None]*(1-sm((u-2.5)/2.5))[...,None]*np.array([1,1.2,1.3]));d=lim-c;c=c+np.minimum(d,0)*m*(1-sm((z-126.7)/.5)*(1-sm((u-2.5)/.9)))[...,None]
    if SHADE is not None:
        # the game light fills the painted shadows: what is darker than skin gets its full depth back (sides of the nose, lips, lids, brows), not at the corners of the mouth
        t=np.clip(c/np.maximum(b,1),.3,1);cn=np.zeros(x.shape)
        for cx,cz in((5.1,125.2),(-4.5,124.7)):cn=np.maximum(cn,np.exp(-(((x-cx)/1.15)**2+((z-cz)/.9)**2)**1.5))
        up_=sm((z-np.interp(x,[-4.3,0,2.5,4.9],[124.45,123.95,124.2,125.0]))/.15)*sm((125.9-z)/.4)*(u<4.6);ns_=np.exp(-((u-2.0)/1.0)**2-((z-128.1)/1.3)**2);e=(.34+.62*up_+.45*ns_)*(y<-7)*(1-cn);c=c*t**e[...,None]*light(P,N)
    # lash line of the sheet, thin at the nose, thicker to the outside
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LUP,axis=0),axis=1))];s/=s[-1];q=np.linspace(0,1,160);Q=np.c_[np.interp(q,s,LUP[:,0]),np.interp(q,s,LUP[:,1])+.05];u_=np.where(x>0,x-np.interp(x,[2.0,2.8,5.,6.8,8.,8.6],[.10,.34,.26,.10,.20,.10]),u);d,i=cKDTree(Q).query(np.stack([u_,z],-1));wd=np.interp(q[i],[0,.08,.35,.75,.93,1],[.02,.07,.16,.27,.22,.03]);k=sm((wd-d)/.16+.5)*(y<-6)*.88
    return c*(1-k[...,None])+np.array([60,31,24.])*k[...,None]
E_=dict(R=1.36,z=.06,x=-.14)      # iris of the sheet: size, height and place against the middle of the ball
def eye(P,C,R,s):
    d=nz(P-C);X=d[...,0]*R;dx=X*s-E_['x'];dz=d[...,2]*R-E_['z'];r=np.hypot(dx,dz);r=np.where(d[...,1]>0,9,r);aa=lambda e,w=.045:sm((e-r)/w+.5);R1=E_['R']
    c=np.ones(P.shape)*np.array([168,130,106.]);c*=(1-.38*sm((np.abs(dx)-1.45)/1.3))[...,None];c*=(1-.66*sm((dz+.15)/1.1))[...,None]
    t=np.clip(r/R1,0,1);iris=np.array([74,38,18.])+(np.array([150,86,26.])-np.array([66,34,16.]))*sm((-dz+.15)/1.0)[...,None]*sm((1.03-t)/.3)[...,None];iris*=np.array([1,.90,.86])*(1-.62*sm((dz+.10)/.75))[...,None]+(1-np.array([1,.90,.86]))*(1-sm((dz+.10)/.75))[...,None]
    a=np.arctan2(dz,dx);iris*=(1+.05*np.sin(a*17+3*np.sin(a*5))*sm((t-.45)/.2)*sm((1-t)/.2))[...,None];iris*=(1-.40*sm((t-.86)/.12))[...,None]
    k=aa(R1,.16)[...,None];c=c*(1-k)+iris*k;p=aa(.62,.36)[...,None];c=c*(1-p)+np.array([40,20,14.])*p
    h=np.hypot(X-(-.13-.12*s*0-(.0)),dz-.36);g=sm((.16-h)/.06+.5)[...,None];c=c*(1-g)+252*g;h=np.hypot(dx,dz+.75);g=.28*sm((.5-h)/.45)[...,None];return c*(1-g)+np.array([190,118,48.])*g
def eye2(P,C,R,s):      # the eye drawn clean like on the first four: white, iris with a dark ring, pupil, one light. Place, size and amber brown are her own
    d=nz(P-C);X=d[...,0]*R;dx=X*s-(E_['x']-.12);dz=d[...,2]*R-E_['z'];r=np.hypot(dx,dz);r=np.where(d[...,1]>0,9,r);aa=lambda e,w=.05:sm((e-r)/w+.5);R1=E_['R']
    c=np.ones(P.shape)*np.array([214,192,176.]);c*=(1-.16*sm((np.abs(dx)-1.5)/1.3))[...,None];c*=(1-.50*sm((dz-.15)/1.2))[...,None]
    t=np.clip(r/R1,0,1);iris=np.array([78,40,16.])+(np.array([156,90,30.])-np.array([78,40,16.]))*sm((-dz+.35)/1.5)[...,None]*sm((1.02-t)/.3)[...,None];iris*=(1-.32*sm((dz+.1)/1.2))[...,None]
    a=np.arctan2(dz,dx);iris*=(1+.05*np.sin(a*17+3*np.sin(a*5))*sm((t-.45)/.2)*sm((1-t)/.2))[...,None];iris*=(1-.45*sm((t-.86)/.12))[...,None]
    k=aa(R1,.08)[...,None];c=c*(1-k)+iris*k;p=aa(.50*R1,.10)[...,None];c=c*(1-p)+np.array([38,18,11.])*p
    h=np.hypot(X-(-.28-.34*s),dz-.25);g=sm((.175-h)/.06+.5)[...,None];c=c*(1-g)+255*g;h=np.hypot(dx-.45,dz+.72);g=.30*sm((.34-h)/.3)[...,None];return c*(1-g)+np.array([205,140,75.])*g
if __name__=='__main__':
    from fit import BS,pn;from mj import out
    H=np.load('headj.npz',allow_pickle=True);V,F=H['V'],H['F'];fi=np.where(BS['FP']==pn.index('head'))[0];LB=np.load('../n43/lod0.npz');U=LB['UV'][fi].astype(float);m=F>=0
    u0=U[m].min(0);sc=.98/np.ptp(U[m],axis=0).max();U=(U-u0)*sc+.01;U[~m]=0;R=2048
    T,TU=tris(F,U);n=np.zeros_like(V);k=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);[np.add.at(n,T[:,i],k) for i in range(3)];n=nz(n)
    B,I=raster(TU,R);ok=I>=0;t=T[I[ok]];b=B[ok];P=(V[t]*b[...,None]).sum(1);N=nz((n[t]*b[...,None]).sum(1));tg=H['tag'];im=np.zeros((R,R,3));c=face(P[None],N[None])[0]
    # the edge of the lids inside: dark over the eye, the soft rose rim under it, then the white of the eye in shade where it meets the ball
    lid=np.isin(tg,['eyel','eyer']);r_=np.where(lid,H['row'],0).astype(float);rr=(r_[t]*b).sum(1);k=sm((rr-2.75)/.35);s_=np.sign(P[:,0]);C=H['CJ'];up=sm((P[:,2]-np.interp(np.abs(P[:,0]),[2.7,4,7,8.6],[131.7,132.25,132.3,132.6]))/.5)[:,None]
    rim=np.array([150,92,70.])*(1-up)+np.array([62,36,27.])*up;c=c*(1-k[:,None])+rim*k[:,None]
    k=sm((rr-3.45)/.3)[:,None];c=c*(1-k)+(np.array([150,94,74.])*(1-up)+np.array([92,68,57.])*up)*k
    for q,s in(('l',1),('r',-1)):
        e=(tg[t]=='ball'+q).all(1);c[e]=eye(P[e][None],H['CJ']*[s,1,1],float(H['RJ']),s)[0]
    im[ok]=np.clip(c,0,255);im=grow(im,I);Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save('head_c.png');out('hp.json',V,F,None,U);out('hpb.json',V+H['bl'].sum(0),F,None,U)
