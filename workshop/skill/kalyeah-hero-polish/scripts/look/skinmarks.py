"""Takes stray paint marks off the skin: patch edges, flecks, dark spots. Works in space, not on the sheet, so a cut in the sheet leaves no line.
Faces that share one color dot of the sheet can not be painted: their points get an own color (tint, factors on linear light), written into every json named at the end.
python3 skinmarks.py ing|jum SHEET_IN SHEET_OUT [JSON ...]"""
import sys
from wearlib import *
from PIL import Image
h,fin,fout=sys.argv[1:4];also=sys.argv[4:];f=dict(jum='jumong',ing='inggo')[h]
J,v,nn,T,sr,p=load(f'../new_{h}/site/{f}.json');uv=np.frombuffer(base64.b64decode(J['uv']),np.float32).reshape(-1,2);json_T=T.copy();T=T.reshape(-1,3)[:J['grp'][0][1]//3]
im=np.asarray(Image.open(fin).convert('RGB')).astype(float);R=im.shape[0];t=T[np.isin(p[T],['head','chest','arm_l','arm_r']).all(1)]
e1,e2=uv[t[:,1]]-uv[t[:,0]],uv[t[:,2]]-uv[t[:,0]];a3=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1);one=(np.sqrt(abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/np.maximum(a3,1e-9))*R<3)&(a3>.01);flat,t=t[one],t[~one]
I,B,_=raster(uv,t,R,R,pad=5);M=I>=0;tt=t[I[M]];w=B[M];P=np.einsum('ij,ijk->ik',w,v[tt]);N=nz(np.einsum('ij,ijk->ik',w,nn[tt]));C=im[M];nt=len(P)
look=lambda i,m:m[(np.clip(1-uv[i][:,1],0,.9999)*R).astype(int),(np.clip(uv[i][:,0],0,.9999)*R).astype(int)]
if len(flat):                                # these faces join the cloud as loose dots, and their points at the very end
    b_=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6;fv=np.setdiff1d(flat,t);P=np.r_[P,np.einsum('bi,tij->tbj',b_,v[flat]).reshape(-1,3),v[fv]];N=np.r_[N,nz(np.einsum('bi,tij->tbj',b_,nn[flat])).reshape(-1,3),nn[fv]];C=np.r_[C,np.einsum('bi,tij->tbj',b_,look(flat.ravel(),im).reshape(-1,3,3)).reshape(-1,3),look(fv,im)]
x,y,z=P.T
lum=C@[.3,.6,.1];skin=(lum>62)&(C[:,0]-C[:,2]>25)
def field(use,s,at,cell,side=.02):
    """mean color of the skin around each dot, in cm; only skin that faces the same way"""
    u=np.where(use)[0];q=np.floor(P[u]/cell).astype(int)*64+np.round(N[u]*1.2).astype(int);_,i,c=np.unique(q,axis=0,return_inverse=True,return_counts=True);i=i.ravel();m=lambda a:np.stack([np.bincount(i,a[:,k])/c for k in range(3)],1)
    X,Y,NN=m(P[u]),m(C[u]),nz(m(N[u]));o=np.zeros((len(at),3));tr=cKDTree(X)
    for a in range(0,len(at),20000):
        b=at[a:a+20000];d,j=tr.query(P[b],min(160,len(X)));g=np.exp(-(d/s)**2/2)*np.clip((NN[j]*N[b][:,None]).sum(2)+.3,side,1)*np.sqrt(c[j]);o[a:a+20000]=(Y[j]*g[...,None]).sum(1)/g.sum(1)[:,None]
    return o
def put(k,F,at):C[at]=C[at]*(1-k[at])[:,None]+F*k[at][:,None]
ax=abs(x)
if h=='jum':
    # neck and shoulders: one soft change of tone in place of hard patches; the collarbones keep their paint
    top=1-sm((z-124.5)/2.);k=top*skin*sm((z-88)/6);at=np.where(k>.01)[0];F=field(skin&(z>84)&(z<128),2.6,at,.7)
    bone=np.zeros(len(P));bone[at]=(1-sm((ax[at]-5.2)/1.8))*sm((2-y[at])/2)*sm((z[at]-112.5)/2)*(1-sm((z[at]-118.6)/1.4));put(k,F+(C[at]-field(skin&(z>84)&(z<128),1.3,at,.4))*bone[at][:,None],at)
    c=np.array([9.,-1.6,134.]);r=2.9
else:
    # jaw to neck: the paint line along the lower edge becomes a soft change
    k=(1-sm((z-125.9)/1.5))*skin*sm((z-118.9)/1.6);at=np.where(k>.01)[0];put(k,field(skin&(z>108)&(z<130),1.1,at,.35),at)
    c=np.array([10.,.6,132.]);r=1.5
    # hair paint in front of the hair behind the ear: it stays only where a lock hides it from the front side to the back side
    HT=np.asarray(json_T).reshape(-1,3);HT=HT[(p[HT]=='hair').all(1)];hv=v[HT];hv=hv[(hv[:,:,2].max(1)>127.5)&(hv[:,:,2].min(1)<136)&(abs(hv[:,:,0]).max(1)>5)]
    at=np.where((ax>4)&(y>-1.5)&(y<4.2)&(z>128)&(z<135)&(lum<80)&(C[:,0]-C[:,2]<40)&(np.arange(len(P))<nt))[0];hid=np.ones(len(at),bool)
    for a in np.radians([70,90,110,130]):
        for s in(-1,1):
            m=x[at]*s>0;o=P[at[m]];q=hv[hv[:,:,0].mean(1)*s>0];D=np.array([np.sin(a)*s,-np.cos(a),0]);e1,e2=q[:,1]-q[:,0],q[:,2]-q[:,0];h_=np.cross(D,e2);dt=(e1*h_).sum(1);dt[abs(dt)<1e-9]=1e-9;hit=np.zeros(len(o),bool)
            for b in range(0,len(o),1500):
                w_=o[b:b+1500,None]-q[None,:,0];U=(w_*h_).sum(2)/dt;Q=np.cross(w_,e1);V=Q@D/dt;L=(Q*e2).sum(2)/dt;hit[b:b+1500]=((U>=0)&(V>=0)&(U+V<=1)&(L>.02)).any(1)
            hid[m]&=hit
    print('root paint seen from the side',int((~hid).sum()),'of',len(at));hid=hid[cKDTree(P[at]).query(P[at],60)[1]].mean(1)>.8;gone=cKDTree(P[at[~hid]]);keep=cKDTree(P[at[hid]]);at=np.where((ax>4)&(y>-2)&(y<4.6)&(z>127.5)&(z<135.5)&(np.arange(len(P))<nt))[0];g_=gone.query(P[at])[0];h_=keep.query(P[at])[0]
    k=np.zeros(len(P));k[at]=(1-sm((g_-.26)/.3))*(1-sm((g_-h_+.12)/.12))*(1-sm((y[at]-3.7)/.5));far=cKDTree(P[lum<80]).query(P)[0]>.45
    F=field(skin&far&(z>126)&(z<136)&(ax>3.5)&(y>-1)&(y<6),1.2,at,.3);put(k,F,at)
    # thin leftovers under the lobe
    lum=C@[.3,.6,.1];e_=gone.query(P[at])[0];k=np.zeros(len(P));k[at]=sm((F@[.3,.6,.1]-lum[at]-1)/3)*(1-sm((e_-1.3)/.5))*(1-sm((z[at]-131.)/.4))*(1-sm((y[at]-3.9)/.5))*sm((h_-.03)/.1);put(k,F,at)
    k=np.zeros(len(P));k[at]=(1-sm((y[at]-1.75)/.3))*(1-sm((z[at]-130.)/.5))*sm((z[at]-127.5)/.4)*sm((F@[.3,.6,.1]-lum[at]-1)/3);put(k,F,at)
    lum=C@[.3,.6,.1];skin=(lum>62)&(C[:,0]-C[:,2]>25)
# the spot at the ear: skin color from around it, a quarter of the shade stays
E=P.copy();E[:,0]=ax;d=np.linalg.norm(E-c,axis=1);print('dots at the ear',int((d<r).sum()),'darkest',lum[(d<r)].min().round(),'middle',np.median(lum[(d<r+1.5)&(d>r)]).round())
for s in(-1,1):
    a=(x*s>0)&(d<r+2);n=(x*s>0)&(d<r+4)&skin&~(d<r)&(lum>np.median(lum[a&skin])-6);at=np.where(a)[0];F=field(n,1.4 if h=='ing' else 1.9,at,.3,.02 if h=='ing' else .6);k=np.zeros(len(P));dark=sm(((F@[.3,.6,.1])-C[at]@[.3,.6,.1]-1)/(6 if h=='ing' else 9));k[at]=(.8 if h=='ing' else .97)*(1-sm((d[at]-r)/(1.2 if h=='ing' else 2.)))*dark*(1-sm((z[at]-134.8)/.5)*(h=='jum'))*(sm((cKDTree(P[lum<48]).query(P[at])[0]-.25)/.15) if h=='ing' else 1);put(k,F,at)
o=im.copy();o[M]=C[:nt];o=o.clip(0,255).round();Image.fromarray(o.astype(np.uint8)).save(fout);print(h,'dots changed',int((abs(o-im).max(2)>1).sum()),'faces with one dot',len(flat))
if len(flat) and also:
    lin=lambda a:np.where(a<=10.31,a/255/12.92,((a/255+.055)/1.055)**2.4);q=lin(C[-len(fv):])/lin(look(fv,o));q=[[int(i),*map(float,a.round(4))] for i,a in zip(fv,q) if abs(a-1).max()>.004];print('points with own color',len(q),'factor',np.min(q,0)[1:].round(2),np.max(q,0)[1:].round(2))
    for f_ in also:J_=json.load(open(f_));J_['tint']=q;json.dump(J_,open(f_,'w'),separators=(',',':'))
