"""Round the head after measuring it against the accepted heroes (hnum.py). The front view is traced and stays.
Only broad soft warps of space: the skin was smooth and stays smooth, no point is moved on its own. cheek and jaw corner come forward, the jaw line gets lower behind the chin,
the root of the nose dips, the forehead is round"""
import numpy as np
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));g=lambda a,c,s:np.exp(-((a-c)/s)**2)
def fix(W,G,hold,isear,OZ,OX,outline,P=dict(c=1.1,j=.5)):
    W=W.copy();x,y,z=W.T;u=np.abs(x);ball=hold
    away=1-np.exp(-(np.maximum(np.sqrt(((u-5.5)/3.)**2+((z-132.7)/2.)**2)-.95,0)/.55)**2)*1.;away=np.where(z>127.5,away,1)
    zz,hw=outline(W);w=np.minimum(u/np.interp(z,zz,hw),1.)      # 0 in the middle, 1 at the outline: only the rim is filled, as measured with pw.py
    from scipy.interpolate import PchipInterpolator as PC
    f=PC([0,.62,.70,.78,.84,.90,.96,1.],[0,0,.06,.32,.70,1.22,1.80,2.0])(w)*np.interp(z,[117.5,119.5,121,124,128,129.6,133,136.5,139],[0,.5,.9,1,1,.72,.6,.35,0])*sm((-y+1.5)/8.)*~isear*np.where((z>126)&(u>8),sm((-y-4.9)/2.6),1)
    dy=-P['c']*f*away
    dy+=.16*sm((u-3.9)/1.9)*np.interp(z,[119.5,121.5,123,126,128,130.5],[0,.55,1,1,.8,0])*(1-.6*sm((w-.8)/.2))*(y<-3)*~isear      # the cheek beside the mouth turns back at once
    dz=-P['j']*sm((u-1.5)/3.5)*g(z,121.8,3.2)*sm((-y+1)/5)*sm((y+14.5)/4)
    k=(y<-9)&(z>129.5)&(z<138)
    n=k*np.interp(z,[129.8,131,132.4,133.8,135.4,137.4],[0,.18,.36,.34,.14,0])*np.exp(-(u/1.9)**2.2)
    n-=(y<-8)*np.interp(z,[134.5,137.5,140,142.5,144.5],[0,.05,.12,.12,.05])*np.exp(-(u/6.5)**2)
    n+=(y<-12)*np.interp(z,[126.4,127.6,128.4,129.3,130.6],[0,.16,.26,.16,0])*np.exp(-(u/1.5)**2)
    # the snout: lips and the strip under the nose stood in front of the brow, the nose ran down into the lip without an underside. Back with them, all of the mouth in one piece
    qz=[119.2,120.6,122,123,123.6,124.6,125.3,126.0,126.6,127.1,127.6];lip=np.interp(z,qz,[.22,.28,.26,.28,.30,.30,.30,.28,.15,.04,0])*np.exp(-(u/5.0)**4)*np.where(z>126,np.exp(-np.clip((z-126)/.6,0,1)*(u/1.5)**2),1)
    lip+=np.interp(z,[125.6,126.2,126.7,127.2,127.7],[0,.10,.16,.08,0])*np.exp(-(u/1.3)**2)
    dy+=lip*(y<-5)
    W[:,1]+=dy+n*~hold;W[:,2]+=dz
    # no keel from the nose down to the lip: the nose ends at z 126.8, under it a calm rounded strip of skin, the same on both sides
    x,y,z=W.T;m=(np.abs(x)<3.0)&(z>125.0)&(z<127.25)&(y<-12)&(G.sum(1).A1 if hasattr(G.sum(1),'A1') else np.ones(len(x))).astype(bool)
    t=np.interp(z,[125.1,125.6,126.1,126.55,126.9,127.25],[-14.28,-14.22,-14.22,-14.40,-14.85,-15.55])+.085*x*x;k=1-sm((np.abs(x)-1.9)/1.0)
    fl=sm((np.abs(x)-.75)/.5)*sm((2.6-np.abs(x))/.6)*sm((z-126.3)/.3)*(z<127.15);t=t*(1-fl)+(-14.32+.06*x*x)*fl      # floor of the nostrils: one plane with the strip below
    W[:,1]=np.where(m,y+(np.where(z<126.4,t,np.maximum(y,t))-y)*k,y);W[:,2]+=np.where(m&(z>126.4)&(z<127.0)&(np.abs(x)<1.1),.14,0);return W
