"""Head of Oriang as one dense closed gray sculpt. Outline of the front from the sheet, depth from the drawn side view.
cm, eye centre 0, front = -y, hero's left = +x. Sheet: 20.9 dots a cm, z=(414-y)/20.9, x=(px-428)/20.9 on the cut-out of the face"""
import sys,numpy as np
from scipy.interpolate import PchipInterpolator as PI
from skimage.measure import marching_cubes
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));g=lambda d,s:np.exp(-(d/s)**2);O=np.array([0,-12.45,133.1])
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
# slices of the head: height, half width (sheet), front line without nose and lips, back, form of the slice
SL=np.array([(-14.05,.3,2.0,4.4,2.0),(-13.75,2.6,.45,5.8,2.05),(-13.2,4.3,-.42,7.0,2.1),(-12.5,5.5,-.90,8.2,2.1),(-11.3,6.95,-1.06,9.9,2.15),(-10.1,7.95,-1.05,11.5,2.2),(-8.9,8.7,-1.15,13.1,2.25),(-7,9.4,-1.4,15.3,2.35),(-5,9.8,-1.6,17.3,2.45),(-3,10.1,-1.62,18.9,2.55),(-.8,10.3,-1.55,20.0,2.6),(1.5,10.55,-1.75,20.5,2.55),(3.6,10.7,-2.05,20.6,2.4)])
from scipy.ndimage import gaussian_filter1d
zz=np.arange(-14.05,16.35,.05);T0,T1=3.6,16.3
def tab(i):
    f=PI(SL[:,0],SL[:,i]);o=f(np.minimum(zz,T0));t=np.clip((zz-T0)/(T1-T0),0,1);r=np.maximum((1-t**2.15),1e-5)**(1/2.05)          # above the brow the skull closes like an egg
    if i==1:o=np.where(zz>T0,10.7*r,o)
    if i==2:o=np.where(zz>T0,8.6-(8.6+2.05)*r,o)
    if i==3:o=np.where(zz>T0,8.6+(20.6-8.6)*r,o)
    if i==4:o=np.where(zz>T0,2.4-.3*sm(t*1.5),o)
    k=gaussian_filter1d(o,18,mode='nearest');e=sm((zz+13.6)/1.2)*(1-sm((zz-12.5)/2.5));o=o*(1-e)+k*e;return lambda z:np.interp(z,zz,o)
wX,yF,yB,nN=[tab(i) for i in(1,2,3,4)]
def head(p):
    pz=p[...,2]-1.4*sm((p[...,1]-2.6)/8)*(1-sm((p[...,2]+11.5)/5));z=np.clip(pz,zz[0],zz[-1]);a,b,w,n=yF(z),yB(z),np.maximum(wX(z),.03),nN(z);b=np.maximum(b,a+.1);c=a+(b-a)*np.interp(z,[-14,-9,-3,4,16],[.55,.56,.52,.52,.5]);y=p[...,1]-c;d=np.where(y<0,c-a,b-c);r=(np.abs(p[...,0]/w)**n+np.abs(y/d)**n)**(1/n)
    return np.maximum((r-1)*np.maximum(np.minimum(w,d),4.)*.9,np.maximum(pz-zz[-1]+.03,zz[0]-pz))
def neck(p):
    z=p[...,2];q=[-22,-18,-14,-9,-5];f,b,w=[PI(q,k)(np.clip(z,-22,-5)) for k in([5.7,6.8,7.2,7.4,7.4],[18.8,16.7,15.7,15.7,16.3],[5.6,4.95,4.8,5.1,5.4])];c=(f+b)/2;return ((np.abs(p[...,0]/w)**2.1+np.abs((p[...,1]-c)/((b-f)/2))**2.1)**(1/2.1)-1)*4.4
H=.14
def base():
    X=np.arange(0,11.4,H);Y=np.arange(-3.2,21.6,H);Z=np.arange(-20.4,16.8,H);G=np.stack(np.meshgrid(X,Y,Z,indexing='ij'),-1).astype(np.float32);f=smin(head(G),np.maximum(neck(G),G[...,2]+4.),4.2);f=np.concatenate([f[:0:-1],f]);v,t,_,_=marching_cubes(f.astype(np.float32),0,spacing=(H,H,H));v+=[-X[-1],Y[0],Z[0]];return v,t
def smooth(v,t,n,l=.5,plain=False):
    import scipy.sparse as sp;e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]];m=len(v);A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)).tocsr();A=((A+A.T)>0).astype(float);d=np.asarray(A.sum(1)).ravel();W=sp.diags(1/d)@A
    for i in range(n):v=v+l*(W@v-v);v=v if plain else v-(l+.02)*(W@v-v)
    return v
# ---- eyes: lines of the lids from the sheet
EC,ER=np.array([4.95,3.62,-.4]),4.55
SU=np.array([(2.75,-1.32),(3.17,-.77),(3.42,-.40),(3.83,.02),(4.25,.36),(4.67,.57),(5.08,.69),(5.7,.75),(6.33,.65),(6.85,.48),(7.38,.23),(7.9,-.08),(8.4,-.28)]);SD=np.array([(2.75,-1.32),(3.42,-1.36),(4.25,-1.42),(5.08,-1.44),(5.92,-1.38),(6.54,-1.24),(7.17,-.98),(7.58,-.72),(7.9,-.50),(8.4,-.28)])
SU[:,1]-=.36;SD[:,1]-=.36;up,dn=PI(*SU.T),PI(*SD.T)
def eye(ax,z):
    """inside of the opening (plus) or how far outside (minus), about in cm"""
    x=np.clip(ax,2.75,8.4);u,d=up(x),dn(x);v=np.minimum(u-z,z-d);o=np.maximum(2.75-ax,ax-8.4);w_=np.maximum(-v,0);return np.where(o>0,-np.hypot(o,np.maximum(w_-.25*0,0)),v)
ball=lambda ax,z,r:EC[1]-np.sqrt(np.maximum(r*r-(ax-EC[0])**2-(z-EC[2])**2,(.35*r)**2))
# ---- mouth: line, outlines
ML=PI([0,.55,1.2,2.2,3.35,4.0],[-8.80,-8.70,-8.76,-8.84,-8.50,-7.96]);MU=PI([0,.62,1.3,2.4,3.4,4.0],[-7.95,-7.74,-7.86,-8.12,-8.06,-7.94]);MD=PI([0,.9,1.8,2.8,3.45,4.0],[-9.98,-9.95,-9.78,-9.36,-8.72,-8.0])
def face(v):
    """what is added in front, in cm towards the viewer"""
    x,y,z=v.T;ax=np.abs(x);fr=1-sm((y-2.2)/3.2);q=np.zeros(len(v))
    # nose: bridge, ball, wings, base
    zt=-(z-.12*sm((-z-2)/2.5));h=PI([-1.2,.0,1.2,2.4,3.6,4.45,5.1,5.7,6.25,6.8],[0,.02,.22,.66,1.28,1.90,1.92,1.52,.50,0])(np.clip(zt,-1.2,6.8));w=PI([-1.2,0,1.5,3,4.3,5.4,6.5],[1.5,1.25,1.15,1.25,1.42,1.40,1.3])(np.clip(zt,-1.2,6.5))
    nose=.92*h*np.exp(-(ax/w)**2.2);bl_=1.28*np.exp(-((ax/1.28)**2+((z+4.55)/np.where(z<-4.55,1.12,1.5))**2)**1.25);wing=.80*np.exp(-(((ax-1.50)/.66)**2+((z+5.05)/.68)**2)**1.2)
    nose=(np.maximum(nose,0)**2.2+bl_**2.2+wing**2.2)**(1/2.2);nose-=.26*np.exp(-((ax-.82)/.40)**2-((z+5.88)/.24)**2);q+=nose
    q+=.20*np.exp(-((ax-2.6)/1.3)**2-((z+3.4)/1.6)**2)                       # side of the nose runs softly into the cheek
    # mouth
    xm=np.minimum(ax,4.0);l,u,d=ML(xm),MU(xm),MD(xm);en=1-sm((ax-3.2)/1.0);a=np.clip((z-l)/np.maximum(u-l,.05),-0.0,2);b=np.clip((l-z)/np.maximum(l-d,.05),0,2)
    U=np.where(z>=l,np.sqrt(np.clip(1-(np.clip(a,0,1)-.52)**2/.36,0,1)),0)*(a<=1);mz=.86*np.exp(-(ax/3.7)**2-((z+7.7)/np.where(z>-7.7,1.9,2.5))**2);q+=mz      # rounding of the teeth under the lips
    t_=np.sqrt(np.clip(1-(ax/4.1)**2,0,1));cU=l+(u-l)*.46;cD=l-(l-d)*.46;q+=t_**.8*(.27*np.exp(-np.abs((z-cU)/(.60*(u-l)+.16))**2.0)+.30*np.exp(-np.abs((z-cD+.08)/(.60*(l-d)+.20))**2.0));q-=.17*np.exp(-((z-l)/.20)**2)*t_**.5
    q+=.10*np.exp(-(ax/.45)**2-((z+8.35)/.28)**2)          # the small bead in the middle of the upper lip
    q-=.12*np.exp(-(ax/.36)**2)*sm((z+7.9)/.4)*(1-sm((z+6.9)/.5))              # the groove under the nose
    q-=.13*np.exp(-((ax-4.15)/.6)**2-((z+7.92)/.5)**2);q+=.13*np.exp(-((ax-5.1)/1.1)**2-((z+7.4)/1.4)**2)                       # corner of the mouth
    q-=.13*np.exp(-(ax/2.4)**2-((z+10.5)/.7)**2);q+=.14*np.exp(-(ax/2.6)**2-((z+12.0)/1.8)**2)           # under the lip, chin
    q+=.62*np.exp(-((ax-5.6)/2.6)**2-((z+5.4)/2.5)**2)                        # cheek
    q+=.11*np.exp(-((ax-4.6)/3.0)**2-((z-3.3)/1.7)**2)*(1-g(ax,1.2)*.6)          # brow
    q+=.12*np.exp(-(ax/4.5)**2-((z-4.8)/2.8)**2);q-=.05*np.exp(-(ax/1.8)**2-((z-.1)/1.7)**2)      # brow a touch forward, root of the nose a touch back
    y2=y-q*fr
    # eyes: lids lie on the ball, a soft fold above, a small step at the edge
    e=eye(ax,z);near=(ax>1.4)&(ax<10.4)&(y<7);k=np.where(near,sm((e+2.3)/2.05),0)*sm((ax-1.5)/1.6)*(1-sm((ax-8.3)/2.0));lid=1.25*np.maximum(ax-8.2,0)+ball(np.clip(ax,2.9,8.2),np.clip(z,dn(np.clip(ax,2.75,8.4))-.35,up(np.clip(ax,2.75,8.4))+.45),ER+.24);y3=y2+(lid-y2)*k
    x_=np.clip(ax,2.9,8.6);fold=up(np.clip(x_,2.75,8.4))+np.interp(x_,[2.9,4,6,8.6],[.42,.72,.78,.45]);y3+=.11*g(z-fold,.24)*near*sm((ax-2.9)/.8)*(1-sm((ax-8.0)/.9))
    y3-=.10*g(z-(dn(np.clip(x_,2.75,8.4))-.42),.26)*near*sm((ax-3.2)/1)*(1-sm((ax-7.4)/1))
    inn=sm((e+.05)/.13)*near;y3=y3+(ball(ax,z,ER)-y3)*inn
    o=v.copy();o[:,1]=np.where(y<7,y3,y);return o
def ears():
    """the ear of the net, one side, made round and mirrored"""
    import trimesh
    H_=np.load('head1.npz');V=H_['V']-O;F=H_['F'];T=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];m=(V[:,0]>9.6)&(V[:,2]<1.9)&(V[:,2]>-7.6)&(V[:,1]>7.4)&(V[:,1]<16)&~((V[:,1]>13.2)&(V[:,0]<11.0)&(V[:,2]>-3));t=T[m[T].all(1)];M=trimesh.Trimesh(V,t,process=True);M=max(M.split(only_watertight=False),key=lambda a:len(a.faces))
    for _ in range(3):M=M.subdivide_loop(1)
    return np.array(M.vertices),np.array(M.faces)
def build():
    v,t=base();v=smooth(v,t,6);v=face(v);jz=np.interp(v[:,1],[1,7,16],[-14.,-12.6,-10.5]);w=(g(v[:,2]-jz,1.5)*sm((v[:,1]-2)/3));w=np.maximum(w,1-sm((v[:,2]+13.3)/1.5));w=np.maximum(w,sm((v[:,2]-14.6)/1))[:,None];v=v+(smooth(v,t,250)-v)*sm((v[:,2]-15.2)/.6)[:,None];v=v+(smooth(v,t,90)-v)*w;v=smooth(v,t,5);ev,et=ears();c=ev.mean(0);ev[:,0]=np.where(ev[:,0]>10.6,10.6+(ev[:,0]-10.6)*.76,ev[:,0]);ev=ev+[-.1,.25,-.75];ev[:,2]=np.where(ev[:,2]<-3,-3+(ev[:,2]+3)*1.08,ev[:,2]);ev[:,0]-=1.1*sm((10.75-ev[:,0])/.8)
    # rim of the ear melts into the head
    from scipy.spatial import cKDTree
    e=np.sort(np.r_[et[:,[0,1]],et[:,[1,2]],et[:,[2,0]]],1);uq,ct=np.unique(e,axis=0,return_counts=True);rim=np.unique(uq[ct==1]);k=cKDTree(v);d,_=cKDTree(ev[rim]).query(ev);ds,ix=k.query(ev);w=(1-sm(d/1.3))[:,None];ev=ev+(v[ix]-[.10,0,0]-ev)*w;ev=smooth(ev,et,3);e2=smooth(ev,et,40);nn=np.zeros_like(ev);fc=np.cross(ev[et[:,1]]-ev[et[:,0]],ev[et[:,2]]-ev[et[:,0]]);[np.add.at(nn,et[:,a],fc) for a in range(3)];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;sg=np.sign((nn[:,0]*(ev[:,0]-ev[:,0].mean())).sum());w=(1-sm((d-.5)/1.0))[:,None];bk=(sm((nn[:,1]*sg-.1)/.4)*sm((ev[:,1]-11)/.8));bk=smooth(np.c_[bk,bk,bk],et,6,.5,True)[:,:1]*sm((d-.25)/.9)[:,None];ev=ev+(e2-ev)*w;ev=ev+(smooth(ev,et,120,.5,True)-ev)*bk*.85;pass
    v=v+(smooth(v,t,130,.5,True)-v)*np.maximum((1-sm((v[:,2]+12.7)/1.2))*(1-sm((v[:,1]-4)/3)),sm((v[:,2]-13.5)/1.5))[:,None]
    V=np.r_[v,ev,ev*[-1,1,1]];T=np.r_[t,et+len(v),et[:,::-1]+len(v)+len(ev)];return V,T,len(v)
if __name__=='__main__':
    from mj import out
    V,T,n=build();T=T[:,::-1] if np.cross(V[T[:200,1]]-V[T[:200,0]],V[T[:200,2]]-V[T[:200,0]])[:,2].sum()<0 and 0 else T;np.savez('sculpt.npz',V=V,T=T,n=n);print(len(V),len(T),V.min(0).round(1),V.max(0).round(1));out('s1.json',V+O,np.c_[T,-np.ones(len(T),int)])
