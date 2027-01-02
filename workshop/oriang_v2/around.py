"""closes the loop for what the front view does not see: cheek edge, jaw, ears, neck down to the collar. Reads t/r360_*.png, compares with the skin of the sheet and writes around.npz, a soft gain in space. python3 around.py [strength] (0 = only measure)"""
import sys,os,numpy as np,cv2
import headpaint as HPT
from scipy import ndimage as nd
from r360 import *
k_=float(sys.argv[1]) if len(sys.argv)>1 else .9;sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
VW=[(0,0),(25,0),(-25,0),(50,0),(-50,0),(75,0),(-75,0),(100,0),(-100,0),(0,-30),(45,-25),(-45,-25),(135,0),(-135,0)]
P=Z['pos'].astype(np.float32);N=Z['nr'].astype(np.float32);pt=Z['part'];HS=np.load('hsh.npy');rgb=lambda L:cv2.cvtColor(L.astype(np.float32)[None],cv2.COLOR_LAB2RGB)[0]*255;lab=lambda c:cv2.cvtColor((c.astype(np.float32)/255)[None],cv2.COLOR_RGB2LAB)[0]
SH=nd.gaussian_filter(np.asarray(cv2.imread('t/fs.png')[...,::-1]).astype(np.float32),(8,8,0))      # 40 dots a cm, x 0 at 600, z 145 at 0
OZ=[119.0,119.5,120,121,122,123,124,125,126,127,128,129,131,133,135,140];OX=[0,3.35,4.5,6.05,7.25,8.15,8.85,9.35,9.7,9.95,10.1,10.18,10.2,10.1,9.9,9.6]
def target(p,n):      # what the skin should look like there, as L a b, and how much the sheet itself speaks (1 = front of the face, left alone)
    x,y,z=p.T;u=np.abs(x);ho=np.interp(z,OZ,OX)
    ear=(u>10.3)&(z>125)&(z<135.5)&(y>-7)&(y<2.5)
    L=np.full(len(p),44.5);L-=3.5*sm((y+2)/7)                                       # side of the face, calmer to the nape
    L=np.where(ear,41.5,L)
    dn=sm((-n[:,2]-.25)/.6)*(z>117.5)*~ear;L=L*(1-dn)+28*dn                         # under the jaw
    zN=[108,113,114,115,116,116.5,117,118,119,120];mid=np.interp(z,zN,[43,42,40,35,31,30,28,26,26,27]);sd=np.interp(z,zN,[45,45,44,43,41,39,36,32,31,34]);r=sm((u-.5)/3.3);r=np.where(y>-1,1,r);Ln=mid*(1-r)+sd*r-4*sm((y-1)/5)
    k=(1-sm((z-118.6)/1.6))*(1-sm((z-119.5)/1.)*(y<-7));k=np.where(y>-2,1-sm((z-117.5)/4.),k);L=L*(1-k)+Ln*k;a=np.full(len(p),18.6);b=21+(L-25)*.45
    T=np.stack([L,a,b],1)
    f=lab(np.stack([nd.map_coordinates(SH[...,i],[(145-z)*40-.5,(x+15)*40-.5],order=1,mode='nearest') for i in range(3)],1));f[:,0]+=3.*sm((45-f[:,0])/6)      # the edge of the face a little lighter than in the flat picture: from the side it is the cheek
    w=sm((-n[:,1]-.30)/.40)*(z>119.6)*sm((ho-.35-u)/.5)*~ear;T=T*(1-w[:,None])+f*w[:,None]
    fr=sm((ho-1.3-u)/1.6)*sm((-n[:,1]-.45)/.25)*sm((z-119.8)/1.2)*~ear;fr=np.maximum(fr,sm((ho-2.8-u)/1.)*(y<-6)*sm((z-120.3)/1.));return T,fr
if __name__=='__main__':
    R=[];W=[];Q=[];A=[]
    for v in VW:
        c,e=view(*v);ok=(e>=0)&(pt[np.maximum(e,0)]!=99);ok&=np.isin(pt[np.maximum(e,0)],[0,5]);ok=nd.binary_erosion(ok,iterations=3);ok[1::2]=False;ok[:,1::2]=False;i=e[ok];c=c[ok];p=P[i];g=(HPT.root(p)<.04)&(c.max(1)>42)&(c[:,0]>c[:,2]*1.12)&(c[:,0]>c[:,1])&(p[:,2]>109)&~((p[:,2]>134)&(np.abs(p[:,0])<9.5))      # skin only, no roots, no cloth; the forehead belongs to the front loop
        ya,pa=np.radians(v[0]),np.radians(v[1]);d=np.array([np.sin(ya)*np.cos(pa),-np.cos(ya)*np.cos(pa),np.sin(pa)]);f=N[i]@d;g&=f>.3;i,c,p,f=i[g],c[g],p[g],f[g];T,fr=target(p,N[i]);t=rgb(T)*np.exp(-1.15*.7*sm((HS[i]-.05)/.85)[:,None]*np.array([.68,.79,.80]))
        R.append((np.log(t.clip(12))-np.log(c.clip(12)))*(1-fr[:,None]));W.append(f**2*(1+2*fr));Q.append(p);A.append(np.c_[lab(t),lab(c),fr,i])
    R,W,Q,A=map(np.concatenate,(R,W,Q,A));x,y,z=Q.T;u=abs(x);S=A[:,6]<.3
    for n,m in(('cheek edge',(u>8)&(u<10)&(z>124)&(z<130)&(y<-4)),('side jaw',(z>121)&(z<125)&(y>-7)&(y<-1)&(u>5)),('behind jaw',(z>120)&(z<125)&(y>0)&(y<5)),('ear',(u>10.8)&(z>126)&(z<134)),('under jaw',(z<121)&(z>118.5)&(y>-9)&(y<-3)),('neck front up',(z>116.5)&(z<118)&(u<2)&(y<0)),('neck front low',(z>113)&(z<115)&(u<3)&(y<0)),('neck side',(z>113)&(z<117)&(u>3.5)&(y<2)),('nape',(z>114)&(z<119)&(y>5))):
        m=m&S
        if m.sum()>20:q=A[m];print(f'{n:15} should',q[:,:3].mean(0).round(),'is',q[:,3:6].mean(0).round(),'spread L',round(float(np.std(q[:,3]-q[:,0])),1))
    print('mean off outside the front, L',round(float(np.abs(A[S,0]-A[S,3]).mean()),1),'a',round(float((A[S,4]-A[S,1]).mean()),1),'b',round(float((A[S,5]-A[S,2]).mean()),1))
    if k_>0:
        h=.35;O=np.array([-15,-18,106.]);sz=np.ceil((np.array([15,14,141])-O)/h).astype(int)+1;ix=((Q-O)/h).round().astype(int).clip(0,sz-1);f=np.ravel_multi_index(ix.T,sz);n=np.prod(sz);w0=np.bincount(f,W,n).reshape(sz);r0=[np.bincount(f,W*R[:,i],n).reshape(sz) for i in range(3)];G=None
        for s in(5.,1.8,.9,.55):
            gw=nd.gaussian_filter(w0,s/h);a=np.stack([nd.gaussian_filter(q,s/h) for q in r0],-1)/np.maximum(gw,1e-9)[...,None];cf=np.clip(gw/(np.median(gw[w0>0])*.25),0,1)[...,None]
            if s<1:a=a.mean(-1,keepdims=True)*.7+a*.3
            G=a if G is None else G+(a-G)*cf
        old=np.load('around.npz')['G'] if os.path.exists('around.npz') else 0
        np.savez('around.npz',G=np.clip(old+k_*G,-.8,.75).astype(np.float32),O=O,h=h)
