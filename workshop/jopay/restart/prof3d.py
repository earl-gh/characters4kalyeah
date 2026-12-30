"""A pretty side view on the real head of the old version, as a target. Only depth moves (and the soft underside of the jaw), so the front keeps its traced lines. python3 prof3d.py OUT.json"""
import sys,json,base64,numpy as np,scipy.sparse as sp
from scipy.interpolate import PchipInterpolator,CubicSpline
from facedepth import lin,sm
from sidenum import cut,line
R='../../../jop/site/jopay.json';J=json.load(open(R));de=lambda s,t,w:np.frombuffer(base64.b64decode(s),t).reshape(-1,w);v=de(J['v'],np.float32,3).astype(float);T=de(J['T'],np.uint16,3).astype(int);p=np.array(J['part']);src=np.frombuffer(base64.b64decode(J['src']),np.int32);c=np.array(J['eyes']['l']['c']);O=np.array([0,c[1],c[2]]);q=v-O
D=2.2;NOSE=float(sys.argv[2]) if len(sys.argv)>2 else 0
# pretty profile: depth by height, eye at 0
P=[(9.5,-4.9),(7.5,-5.9),(5.2,-6.35),(3.2,-6.35),(1.4,-5.95),(-.4,-5.2),(-1.6,-5.15),(-3.0,-5.7),(-4.2,-6.75),(-5.1,-7.45),(-5.9,-7.72),(-6.7,-7.5),(-7.3,-6.95),(-8.0,-6.25),(-9.0,-6.5),(-10.2,-6.15),(-11.0,-5.6),(-11.8,-5.15),(-12.5,-5.45),(-13.3,-5.35),(-14.1,-4.75),(-14.8,-3.7),(-15.3,-2.2)]
z_,y_=np.array(P[::-1]).T;tar=PchipInterpolator(z_,y_)
def field(q):
    y,z=q[:,1],q[:,2];e=np.exp(-((z+.3)/2.6)**2);y1=-3.6+4.3*e;return D*(1-lin((y-y1)/(6.6-y1)))*sm((z+19.5)/5.5)
ball=np.isin(src,J['eyes']['l']['i']+J['eyes']['r']['i'])&(p=='head');hd=p=='head';mv=(hd|(p=='hair'))&(q[:,2]>-26);d=np.zeros(len(v));d[mv]=field(q[mv]);d[p=='hair']=(D*(1-lin((q[:,1]+3.5)/11.5)))[p=='hair'];d[ball]=D;d[p=='teeth']=D+.7;sc=p=='scalp';d[sc]=field(q[sc])+.35*0
mo=hd&~ball&(q[:,2]<-7.8)&(q[:,2]>-11.4)&(abs(q[:,0])<5.2)&(q[:,1]<3);d[mo]=np.maximum(d[mo],D*sm((5.2-abs(q[mo,0]))/1.0)*sm((q[mo,2]+11.4)/.8)*sm((-7.8-q[mo,2])/.8))      # the inside of the mouth goes along with the lips
X=q.copy();X[:,1]+=d
t=T[(hd&~ball)[T].all(1)];zs=np.arange(9.2,-15.3,-.1);y0=line(X,t,0,zs);ok=~np.isnan(y0);dl=np.interp(-zs,-zs[ok],(tar(zs)-y0)[ok]);dl=np.convolve(np.pad(dl,4,mode='edge'),np.ones(9)/9,'valid')
lp=(zs<-8.1)&(zs>-10.9);dl[lp]=np.interp(-zs[lp],[8.1,10.9],[dl[np.argmin(abs(zs+8.1))],dl[np.argmin(abs(zs+10.9))]])-.5*np.exp(-((zs[lp]+9.35)/.62)**2)-.42*np.exp(-((zs[lp]+10.3)/.5)**2)      # both lips move as one, or the mouth opens
dl*=1-sm((zs-5.5)/3.8);dl=np.convolve(np.pad(dl,5,mode='edge'),np.ones(11)/11,'valid')
w=np.interp(zs[::-1],[-15.3,-12.5,-10.8,-9.3,-8,-6.5,-4,-1,1.5,5,9],[5.2,5.2,4.2,4.2,3.4,2.5,2.2,2.2,4.5,9,10])[::-1]
h=hd&~ball&(X[:,2]<9.5)&(X[:,2]>-15.8);zz=X[h,2];g=lambda a:np.interp(-zz,-zs,a);yy=X[h,1]-g(np.interp(-zs,-zs[ok],y0[ok]));X[h,1]+=g(dl)*np.exp(-(X[h,0]/g(w))**2*.9)*(1-sm((yy-np.where(mo[h],4,0))/9))
# rounder silhouette of the chin and the forehead
# underside of the jaw and throat: soft
u,Q=np.unique(np.round(X[hd],3),axis=0,return_inverse=True);Q=Q.ravel();ix=np.full(len(v),-1);ix[hd]=Q;F=ix[t];E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];E=np.r_[E,E[:,::-1]];n=len(u);A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr();op=np.unique(E[np.asarray(A[E[:,0],E[:,1]]).ravel()<2]);W=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
Y=u.copy();m=sm((-12.6-np.interp(Y[:,1],[-4,3,8],[1.6,-.2,-5])-Y[:,2])/2.5)*sm((9-Y[:,1])/3)*sm((Y[:,2]+23)/3);m[op]=0
mf=.5*np.maximum(np.exp(-((Y[:,2]-5)/3)**2),np.exp(-((Y[:,2]+13.2)/1.5)**2))*sm((-1-Y[:,1])/3);mf[op]=0
for i in range(6):N=W@Y;lw=(Y[:,2]<-8)[:,None];Y+=mf[:,None]*(N-Y)*np.where(lw,1,[0,1,0])
for i in range(26):N=W@Y;Y[:,1:]+=.6*m[:,None]*(N-Y)[:,1:]
X[p=='scalp',1]+=.5*sm((-X[p=='scalp',1])/3);X[hd]=Y[Q];X[ball]=q[ball]+[0,D,0]
# normals new on the head, kept elsewhere
nn=de(J['nn'],np.float32,3).astype(float).copy();fn=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);a=np.zeros((n,3));b=np.zeros((n,3));f0=np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]])
for i in range(3):np.add.at(a,F[:,i],fn);np.add.at(b,F[:,i],f0)
nz=lambda a:a/(np.linalg.norm(a,axis=1)[:,None]+1e-9);k=np.where(hd&~ball)[0];nn[k]=nz(nn[k]+(nz(a)-nz(b))[ix[k]])
en=lambda x:base64.b64encode(np.asarray(x,np.float32).tobytes()).decode();J['v']=en(X+O);J['nn']=en(nn)
for s in'lr':J['eyes'][s]['c'][1]+=D
if 'lk' in J:
    C=np.array(J['lk']['c'],float);C[:,1]+=D*(1-lin((C[:,1]-c[1]+3.5)/11.5));J['lk']['c']=C.tolist()
json.dump(J,open(sys.argv[1],'w'),separators=(',',':'))
