"""joins all parts of Oriang: skin on one sheet, clothes on their own, hair and bag with theirs; and all data for the motion code. Writes site/oriang.json, body.npz, wear.npz"""
import pickle,json,base64,collections,os,sys
from cloth import *
import scipy.sparse as sp,huv,hairmove
from scipy.sparse.csgraph import connected_components as CCs
from lp import loops
Q=pickle.load(open('parts.pkl','rb'));P=Q['P'];FIx=Q['FI'];LMAP=Q['LMAP'];H=Q['H'];RH=Q['RH'];KH=Q['KH'];MP=Q['MP'];AC=Q['AC'];LB=np.load('../n43/lod0.npz');HD=np.load('head.npz',allow_pickle=True);N=json.load(open('../nrd/narda.json'))
IXN={b:i for i,b in enumerate(names)};sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def remap(k):
    """parts of the clean net carry its own bone numbers"""
    a=list(P[k]);w=np.asarray(a[3],float);wi=np.asarray(a[2]).copy();wi[w<1e-5]=0;s=w.sum(1);w=w/np.maximum(s,1e-9)[:,None];P[k]=(np.asarray(a[0],float),np.asarray(a[1]),wi,w)
b2=np.array([IXN.get(b,-1) for b in bn])
for k in('head',):a=list(P[k]);P[k]=(a[0],a[1],b2[a[2]] if (HD['wi']==a[2]).all() else a[2],a[3])
for k in P:remap(k)
def half(k,n,rows=False):
    """every second column (or every second row) of a net goes into its neighbour: quads stay quads"""
    V,F,wi,ww=P[k];i=np.arange(len(V));c,r=i%n,i//n;t=np.where((r if rows else c)%2,i-(n if rows else 1),i);F=np.where(F>=0,t[F],-1);F=F[[len(set(f[f>=0]))==(f>=0).sum() for f in F]];u=np.unique(F[F>=0]);m=np.full(len(V)+1,-1);m[u]=np.arange(len(u));P[k]=(V[u],np.where(F>=0,m[F],-1),wi[u],ww[u])
# the rings where arm, chest, hips and leg meet are paired now, before any slimming, and welded after it: the body stays one closed skin
def ringv(F):
    E={}
    for f in np.asarray(F):
        i=[j for j in f if j>=0]
        for x in zip(i,i[1:]+i[:1]):E[tuple(sorted(x))]=E.get(tuple(sorted(x)),0)+1
    return np.unique([v for e,c in E.items() if c==1 for v in e])
SEAM=[]
for a_,b_ in(('hips','chest'),('arm_l','chest'),('arm_r','chest'),('leg','hips')):
    ra,rb=ringv(P[a_][1]),ringv(P[b_][1]);d,i=cKDTree(P[b_][0][rb]).query(P[a_][0][ra]);m=d<2.;assert len(set(i[m]))==m.sum();SEAM.append((a_,b_,ra[m],rb[i[m]]));print('seam',a_,b_,int(m.sum()),'points, widest',d[m].max().round(2))
for k,n,r_ in(('skirt',128,0),('skirt2',128,0),('sash',37,1)):a=len(P[k][1]);half(k,n,r_);print(k,a,'->',len(P[k][1]),'faces, open edges',[len(l) for l in loops(P[k][1])])
NC=64;NR=17      # the simulated part of the skirt: columns and rows of its outer side
# the inside of a skirt has the same rows as the outside, one after the other: a coarser inside cuts through the folds of the outside
for k in('skirt','skirt2'):
    V,F,wi,ww=P[k];m=NR*NC;G=V[:m].reshape(NR,NC,3);du=np.roll(G,-1,1)-np.roll(G,1,1);dv=np.gradient(G,axis=0);nn=nz(np.cross(du,dv));o=G-G.mean(1)[:,None];nn*=np.sign((nn[...,:2]*o[...,:2]).sum())
    h0=V[m:m+2*NC];X=[V[:m],h0];A=[wi[:m],wi[m:m+2*NC]];B_=[ww[:m],ww[m:m+2*NC]]
    for r in range(NR-2,0,-1):q=G[r]-nn[r]*.34;X.append(q);A.append(wi[r*NC:r*NC+NC]);B_.append(ww[r*NC:r*NC+NC])
    X.append(V[-NC:]);A.append(wi[-NC:]);B_.append(ww[-NC:])
    f0=F[0];st_=[int(i) for i in f0];R_=sum(len(x) for x in X)//NC;j=np.arange(NC);c1=(j+1)%NC;up=sorted(set(i//NC for i in f0));fl=f0[1]//NC!=f0[0]//NC
    Fn=np.concatenate([np.c_[r*NC+j,r*NC+c1,(r+1)*NC+c1,(r+1)*NC+j] for r in range(R_-1)]);t=lambda F_,V_:(np.cross(V_[F_[:64,2]]-V_[F_[:64,0]],V_[F_[:64,3]]-V_[F_[:64,1]])[:,:2]*V_[F_[:64,0],:2]).sum();X=np.concatenate(X)
    if t(Fn,X)*t(F,V)<0:Fn=Fn[:,::-1]
    P[k]=(X,Fn,np.concatenate(A),np.concatenate(B_));print(k,'rows',R_)
# the arm in the sleeve is slimmer as well, soft at both ends
for q,g in(('l',1),('r',-1)):
    V,F,wi,ww=P['arm_'+q];V=V.copy();a,b=H['upperarm_'+q],H['lowerarm_'+q];d=b-a;L_=np.linalg.norm(d);d=d/L_;t=(V-a)@d;k=.24*sm((t-1.0)/3.5)*sm((L_-1.5-t)/3.5);V-=((V-a)-t[:,None]*d)*k[:,None];P['arm_'+q]=(V,F,wi,ww)
# chest and shoulder draw back from the shirt round the armpit, one rule for all parts, so the seams between them stay shut
def pit_(V):
    V=V.copy();x=np.abs(V[:,0]);k=.26*sm((V[:,2]-97)/3.5)*sm((112-V[:,2])/4)*sm((x-8)/4)*(1-sm((x-20)/5));V[:,0]-=np.sign(V[:,0])*(x-7)*k*np.where(x>7,1,0);V[:,1]-=(V[:,1]+.8)*k*.8;return V
for k in('chest','arm_l','arm_r','hips'):P[k]=(pit_(P[k][0]),*P[k][1:])
# the plum sleeve is slimmer where the cream sleeve lies over it
for k in('sleeve_l','sleeve_r'):
    V=P[k][0].copy();G=V.reshape(-1,32,3);c=G.mean(1)[:,None];q=sm((27.2-np.abs(c[...,0]))/1.8);G=c+(G-c)*(1-.19*q[...,None]);P[k]=(G.reshape(-1,3),*P[k][1:])
# leg and arm under the cloth are slimmer: nobody sees them, so they never come through
V,F,wi,ww=P['leg'];V=V.copy()
for q,s in(('l',1),('r',-1)):
    c0,c1=H['calf_'+q],H['foot_'+q];t0=H['thigh_'+q];m=V[:,0]*s>0;z=V[:,2];ax=np.where((z>c0[2])[:,None],c0+(t0-c0)*np.clip((z-c0[2])/(t0[2]-c0[2]),0,1)[:,None],c1+(c0-c1)*np.clip((z-c1[2])/(c0[2]-c1[2]),0,1)[:,None]);k=.13*sm((z-19)/6)*m;V[:,:2]+=(ax-V)[:,:2]*k[:,None]
P['leg']=(V,F,wi,ww)
for a_,b_,ia,ib in SEAM:
    A_,B_=[list(P[k]) for k in(a_,b_)];A_=[np.array(x) for x in A_];B_=[np.array(x) for x in B_];c=(A_[0][ia]+B_[0][ib])/2;A_[0][ia]=c;B_[0][ib]=c;A_[2][ia]=B_[2][ib];A_[3][ia]=B_[3][ib];P[a_]=tuple(A_);P[b_]=tuple(B_)
# ---- rope of the kit round the waist: on the shirt and over the strap, the sash hangs over it
import ropekit as CC
SHF=np.r_[tri(P['shirt'][1]),tri(P['strap'][1])+len(P['shirt'][0])];SHV=np.r_[P['shirt'][0],P['strap'][0]];ZR=81.6
def on_(a,z,off):
    a,z=np.broadcast_arrays(np.asarray(a,float),np.asarray(z,float));d=np.stack([np.sin(a),-np.cos(a),0*a],-1);o=np.stack([0*a,0*a-.5,z],-1);t=ray(SHV,SHF,o.reshape(-1,3),d.reshape(-1,3),'far').reshape(a.shape);t=np.where(np.isfinite(t),t,np.nanmean(t));return o+d*(t+off)[...,None]
def ropemake():
    CC.ZR=ZR;f=CC.on;a0=np.arange(96)*2*np.pi/96
    r=np.linalg.norm((on_(a0,ZR+0*a0,0)-[0,-.5,0])[:,:2],axis=1)
    for _ in range(3):r=np.maximum(r,.25*np.roll(r,1)+.5*r+.25*np.roll(r,-1))
    def on(a,z,off,*x,**y):
        a=np.asarray(a,float);z=np.broadcast_to(np.asarray(z,float),a.shape)
        if a.size==96:R_=np.interp(a%(2*np.pi),np.r_[a0,2*np.pi],np.r_[r,r[0]])+off+.62;return np.stack([np.sin(a)*R_,-.5-np.cos(a)*R_,z],-1)
        return on_(a,z,off)
    CC.on=on;o=CC.rope();CC.on=f;return o
RP=list(ropemake());RU=CC.ROPEUV
def follow(V,base,k=6):
    """weights of the cloth under it"""
    d,i=cKDTree(P[base][0]).query(V,k=k);w=1/(d+.15)**2;D=np.zeros((len(V),len(names)));B=np.zeros((len(P[base][0]),len(names)));np.add.at(B,(np.repeat(np.arange(len(B)),4),P[base][2].ravel()),P[base][3].ravel());D=(B[i]*(w/w.sum(1)[:,None])[...,None]).sum(1);o=np.argsort(-D,1)[:,:4];g=np.take_along_axis(D,o,1);return o,g/g.sum(1)[:,None]
RP[2],RP[3]=follow(RP[0],'shirt');P['rope']=tuple(RP)
V,F=P['sash'][:2];m=(np.abs(V[:,2]-ZR)<5)&(V[:,0]>0);V=tuck(V,F,(RP[0],tri(RP[1])),.22,m,10,1,3.);P['sash']=(V,F,*follow(V,'shirt'))
P['strap']=(*P['strap'][:2],*follow(P['strap'][0],'shirt'))
# ---- a closed head: rows from the open edge of the skin up to the crown, under the hair
ZS=[114,118,121.3,124.4,129.4,132.9,138.4,143.8,147.5,149.8,151.6];AA=[15.0,15.4,15.9,16.6,17.5,17.3,15.4,13.2,11.0,9.2,4.6];BB=[10,11.4,12.9,14.1,15.3,15.7,15.4,13.7,11.4,9.4,4.6]
hv,hf,hwi,hww=P['head'];L=np.array(max((l for l in loops(hf) if hv[l,2].min()>125),key=len));n=len(L);R0=hv[L];CH=np.array([0,-1.,138.]);u0=R0-CH;ph=np.arctan2(u0[:,0],-u0[:,1]);e0=np.arctan2(u0[:,2],np.hypot(u0[:,0],u0[:,1]));r0=np.linalg.norm(u0,axis=1);X=[R0];K_=8
for k in range(1,K_+1):
    q=k/K_;e=e0+(np.radians(82)-e0)*q;r=r0*(1-q)+np.minimum(r0,10.3)*q;r=np.minimum(r,1/np.sqrt((np.cos(e)/11.3)**2+(np.sin(e)/10.9)**2));X.append(CH+np.c_[np.cos(e)*np.sin(ph),-np.cos(e)*np.cos(ph),np.sin(e)]*r[:,None])
X=np.concatenate(X);j=np.arange(n);SF=np.concatenate([np.c_[k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j] for k in range(K_)]);top=len(X);X=np.r_[X,[X[-n:].mean(0)]];SF=np.r_[SF,np.c_[K_*n+j,K_*n+(j+1)%n,np.full(n,top),np.full(n,-1)]];q=X[SF[:n]];s=(np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1])*(q.mean(1)-CH)).sum()
if s<0:SF=np.array([[a for a in f[::-1] if a>=0]+[-1]*int((f<0).sum()) for f in SF])
P['scalp']=(X,SF,np.tile([IXN['head'],0,0,0],(len(X),1)),np.tile([1.,0,0,0],(len(X),1)))
hw=np.zeros(len(X));wj=[(hwi[L],hww[L])];P['scalp'][2][:n]=hwi[L];P['scalp'][3][:n]=hww[L]
import facet;tv_,tf_,tu_=facet.teeth(HD);P['teeth']=(tv_,tf_,np.tile([IXN['head'],0,0,0],(len(tv_),1)),np.tile([1.,0,0,0],(len(tv_),1)))
print('open edges',{k:[len(l) for l in loops(P[k][1])] for k in('leg','arm_l','chest','hips','head','pants','shirt','skirt','skirt2','collar','strap')})
# ---- UV
A3=lambda V,F:(lambda T:np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1).sum()/2)(np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]])
def a2(F,U):q=F[:,3]>=0;ar=lambda a,b,c:np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])).sum()/2;return ar(U[:,0],U[:,1],U[:,2])+ar(U[q,0],U[q,2],U[q,3])
def isl(F,U):
    n=len(F);k=np.round(U*4096).astype(np.int64);d={};r=[];c=[]
    for i in range(n):
        for j in range(4):
            if F[i,j]<0:continue
            q=(F[i,j],k[i,j,0],k[i,j,1])
            if q in d:r.append(i);c.append(d[q])
            else:d[q]=i
    return CCs(sp.coo_matrix((np.ones(len(r)),(r,c)),(n,n)),directed=False)[1]
BODY=['head','scalp','arm_l','arm_r','leg','chest','hips','teeth'];WEAR=['shirt','sleeve_l','sleeve_r','pants','skirt2','skirt','sash','collar','strap']
UV={};kc=pickle.dumps([(k,P[k][0].round(3),P[k][1]) for k in BODY+WEAR]);C_=pickle.load(open('uvc.pkl','rb')) if os.path.exists('uvc.pkl') else {}
def grid(k,n,cols,wrap):
    """a net of rows and columns opens as a strip: true lengths, one seam"""
    V,F=P[k][:2];m=len(V)//n;R3=V.reshape(m,n,3);per=np.linalg.norm(R3-np.roll(R3,1,1),axis=2).sum(1);st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R3,axis=0),axis=2).mean(1))];c=(F%n).astype(float);r=F//n;w=c.max(1)-c.min(1)>n/2;c=np.where(w[:,None]&(c<n/2),c+n,c);return c,r,st,per
for k in BODY+WEAR:
    V,F=P[k][:2];kk=(k,V.round(3).tobytes(),F.tobytes())
    import hashlib;hh_=hashlib.md5(b''.join(x if isinstance(x,bytes) else x.encode() for x in kk)).hexdigest()
    if C_.get(k,(0,))[0]==hh_:UV[k]=C_[k][1];continue
    if k=='head':
        fi=np.where(BS['FP']==pn.index('head'))[0];assert len(fi)==len(F);U=LB['UV'][fi].astype(float)
    elif k in('skirt','skirt2'):
        c,r,st,per=grid(k,NC,0,1);rad=np.sqrt((P[k][0].reshape(-1,NC,3)[...,0]**2).max(1));U=np.zeros((len(F),4,2))
        for lo,hi in((0,NR),(NR,len(st))):      # outside and inside of the cloth: a fan, so the print keeps its size
            m=(r.min(1)>=lo)&(r.max(1)<=hi) if lo==0 else r.min(1)>=lo
            if not m.any():continue
            r0,r1=per[lo]/2/np.pi,per[min(hi,len(st)-1)]/2/np.pi;l=st[min(hi,len(st)-1)]-st[lo];al=2*np.pi*(r1-r0)/l if abs(r1-r0)>.5 else .02;ra=r0*2*np.pi/al;pq=np.floor(c[m].mean(1)/(NC/4));th=(c[m]/NC-(pq[:,None]+.5)/4)*al;rr=ra+st[r[m]]-st[lo];U[m]=(np.stack([np.sin(th)*rr,-np.cos(th)*rr],-1)+np.stack([pq*90,0*pq],-1)[:,None])*(1 if lo==0 else .45)+[0,lo*40]
    elif k in('sleeve_l','sleeve_r'):
        c,r,st,per=grid(k,32,0,1);U=np.stack([c/32*np.percentile(per,75),-st[r]],-1)
    elif k in('sash','strap'):
        n=37 if k=='sash' else 10;m=len(V)//n;R3=V[:m*n].reshape(m,n,3);seg=np.linalg.norm(np.roll(R3,-1,1)-R3,axis=2);X=np.c_[np.zeros(m),np.cumsum(seg,1)];X-=X[:,-1:]/2;st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R3,axis=0),axis=2).mean(1))];cap=(F>=m*n).any(1);U=np.zeros((len(F),4,2));f=np.where(F<0,0,np.minimum(F,m*n-1));c=f%n;w=c.max(1)-c.min(1)>n/2;c=np.where(w[:,None]&(c<n/2),c+n,c);c[cap]=0;r_=f//n;wr=r_.max(1)-r_.min(1)>m/2;r_=np.where(wr[:,None]&(r_<m/2),r_+m,r_);cl_=st[-1]+np.linalg.norm(R3[0]-R3[-1],axis=1).mean();U=np.stack([X[r_%m,c],np.r_[st,cl_][np.minimum(r_,m)]],-1);q=np.floor(r_.min(1)/(m/(4 if k=='sash' else 5)));U[...,0]+=q[:,None]*60;U[cap]=0
        for z_ in np.where(cap)[0]:U[z_]=np.array([[0,0],[1,0],[1,1],[0,1.]])*.3+[400+z_%50,0]
    else:
        U,nc,d_,_=huv.unwrap(V,F);print(k,'charts',nc)
    U=np.where((F<0)[...,None],0,U);U*=1 if k in('skirt','skirt2') else np.sqrt(A3(V,F)/a2(F,U));UV[k]=U;C_[k]=(hh_,U)
pickle.dump(C_,open('uvc.pkl','wb'))
R=2048
def packsheet(BODY,DENS,AS=1):
    boxes=[]
    for k in BODY:
        U=UV[k]=UV[k].copy();F=P[k][1];li=isl(F,U)
        for i in range(li.max()+1):
            m=np.where(li==i)[0];q=F[m]>=0;u=U[m][q]
            if np.ptp(u[:,0])<np.ptp(u[:,1]):U[m]=np.stack([U[m][...,1],-U[m][...,0]],-1);u=U[m][q]
            dn=DENS.get(k,1.);U[m]=(U[m]-u.min(0))*dn;boxes.append([k,m,np.ptp(u[:,0])*dn,np.ptp(u[:,1])*dn])
    def pack_(s,pad=5/R):
        N_=512*AS;sky=np.zeros(N_);o=[]
        for b in sorted(range(len(boxes)),key=lambda i:-max(boxes[i][3],boxes[i][2]*.4)*boxes[i][2]):
            best=None
            for rot in(0,1):
                w,g=(boxes[b][2]*s+pad,boxes[b][3]*s+pad)[::1-2*rot];c=int(np.ceil(w*512))
                if c>N_:continue
                m=np.lib.stride_tricks.sliding_window_view(sky,c).max(1);x=int(np.argmin(m+np.arange(len(m))*1e-7));y=m[x]
                if y+g<=1-pad and (best is None or y+g<best[0]):best=(y+g,x,y,c,rot)
            if best is None:return None
            t,x,y,c,rot=best;sky[x:x+c]=t;o.append((b,x/512+pad/2,y+pad/2,rot))
        return o
    lo,hi=1e-4,.05
    for _ in range(16):
        md=(lo+hi)/2
        if pack_(md):lo=md
        else:hi=md
    for b,x,y,rot in pack_(lo):
        k,m,_,h_=boxes[b];u=UV[k][m]*lo
        if rot:u=np.stack([h_*lo-u[...,1],u[...,0]],-1)
        UV[k][m]=(u+[x,y])/[AS,1]
    print(BODY[0],'islands',len(boxes),{k:round(lo*R*DENS.get(k,1.),1) for k in BODY},'dots a cm');return lo*R
packsheet(BODY,dict(teeth=2.,head=2.2,scalp=.5,arm_l=1.2,arm_r=1.2,leg=.7,chest=.5,hips=.35));packsheet(WEAR,dict(skirt=.88,skirt2=1.15,shirt=1.,sash=1.15,collar=1.1,strap=1.,sleeve_l=.95,sleeve_r=.95,pants=.75),2)
def joined(ks):
    of={};o=0;A=[[] for _ in range(7)]
    for i,k in enumerate(ks):
        v,f,wi,ww=P[k][:4];of[k]=o
        for a,x in zip(A,(v,np.where(f>=0,f+o,-1) if f.shape[1]==4 else np.c_[f+o,-np.ones(len(f),int)],UV[k],np.full(len(f),i),wi,ww,np.full(len(v),i))):a.append(x)
        o+=len(v)
    return of,o,*map(np.concatenate,A)
G=[];b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();ar=lambda A,k,t:np.frombuffer(base64.b64decode(A[k]),t)
def pk(V,F,U,wi,ww,src,weld=True,nn=None):
    q=F[:,3]>=0;T=np.r_[F[:,:3],F[q][:,[0,2,3]]];u=np.r_[U[:,:3],U[q][:,[0,2,3]]];key=np.unique(np.round(V,3),axis=0,return_inverse=True)[1].ravel() if weld else np.arange(len(V));fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=np.zeros((key.max()+1,3))
    for i in range(3):
        e1,e2=nz(V[T[:,(i+1)%3]]-V[T[:,i]]),nz(V[T[:,(i+2)%3]]-V[T[:,i]]);np.add.at(n,key[T[:,i]],nz(fn)*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
    n=nz(n)[key]
    if nn is not None:n=nn
    c=T.ravel();kk=np.c_[c,np.round(u.reshape(-1,2)*16384)].astype(int);_,f,inv=np.unique(kk,axis=0,return_index=True,return_inverse=True);v=c[f];return dict(v=V[v],uv=u.reshape(-1,2)[f],n=n[v],src=src[v],T=inv.reshape(-1,3),wi=wi[v],ww=ww[v],id=v)
of,NB,VB,FB,UB,PB,WIb,WWb,VPb=joined(BODY);ow,NW,VW,FW,UW,PW,WIw,WWw,VPw=joined(WEAR)
np.savez('body.npz',V=VB,F=FB,UV=UB,FP=PB,VP=VPb,parts=np.array(BODY),of=np.array([of[k] for k in BODY]));np.savez('wear.npz',V=VW,F=FW,UV=UW,FP=PW,VP=VPw,parts=np.array(WEAR),of=np.array([ow[k] for k in WEAR]))
G.append(('body',pk(VB,FB,UB,WIb,WWb,np.arange(NB))));G.append(('wear',pk(VW,FW,UW,WIw,WWw,NB+np.arange(NW))))
rv,rf,rw,rww=P['rope'];U=RU[rf].copy()
for i,f in enumerate(rf):
    d=U[i,:,1]
    if np.ptp(d)>.5:U[i,:,1]+=np.where(d<.5,1,0)
    d=U[i,:,0]
    if np.ptp(d)>1.2:U[i,:,0]+=np.where(d.max()-d>np.ptp(d)/2,60 if np.ptp(d)>8 else np.ptp(d)+4.2/20,0)
G.append(('rope',pk(rv,rf,U,rw,rww,np.full(len(rv),-1))))
nv,nn_,nu,nT=ar(N,'v','f4').reshape(-1,3).astype(float),ar(N,'nn','f4').reshape(-1,3).astype(float),ar(N,'uv','f4').reshape(-1,2).astype(float),ar(N,'T','u2').reshape(-1,3).astype(int);gr={g:(a,b_) for a,b_,g in N['grp']}
def sub(g):a,b_=gr[g];t=nT[a//3:(a+b_)//3];u,i=np.unique(t,return_inverse=True);assert (np.diff(u)==1).all();return nv[u],nn_[u],nu[u],i.reshape(-1,3),u[0]
one=lambda b,n:dict(wi=np.tile([IXN[b],0,0,0],(n,1)),ww=np.tile([1.,0,0,0],(n,1)))
sys.path.append('../n43');import bag as BG_
bnd=rv[:96*8]
BG=BG_.hang(bnd,-.5,-74.);n_=len(BG['v']);G.append(('pouch',dict(v=BG['v'],uv=BG['uv'],n=BG['n'],src=np.full(n_,-1),T=BG['T'],**one('pouch_swing',n_))));H['pouch_swing']=BG['H']
sv,sn,su,sT,s0=sub('sling');hl=Hn['hand_l'];R_=RH['l'];sv=(sv-hl)@R_.T*KH+H['hand_l'];G.append(('sling',dict(v=sv,uv=su,n=sn@R_.T,src=np.full(len(sv),-1),T=sT,**one('hand_l',len(sv)))))
Z=np.load('hair/net.npz');h_=Z['v'].astype(float);G.append(('hair',dict(v=h_,uv=Z['u'].astype(float),n=Z['n'].astype(float),src=np.full(len(h_),-1),T=Z['i'].astype(int),**one('head',len(h_)))))
# ---- the black bag: a prop of its own, behind the right hip
J=json.load(open('../../bag/prop.json'));dc=lambda s,t:np.frombuffer(base64.b64decode(s),t);bv=dc(J['p'],np.float32).reshape(-1,3).astype(float);bi=dc(J['i'],np.uint32).reshape(-1,3).astype(int);bn_=dc(J['n'],np.float32).reshape(-1,3).astype(float);bu=dc(J['u'],np.float32).reshape(-1,2).astype(float);g=AC['bag'];sd=g['side'];sd=sd if np.cross(sd,[0,0,1])@g['o']>0 else -sd
M3=np.stack([sd,-g['o'],[0,0,1.]]);BGv=g['c']+bv@M3;n3=bn_@M3;fl=(np.cross(BGv[bi[:,1]]-BGv[bi[:,0]],BGv[bi[:,2]]-BGv[bi[:,0]])*n3[bi[:,0]]).sum()
if fl<0:bi=bi[:,::-1]
G.append(('bag',dict(v=BGv,uv=bu,n=n3,src=np.full(len(BGv),-1),T=bi,**one('bag_01',len(BGv)))));top_=BGv[BGv[:,2]>BGv[:,2].max()-1.5].mean(0);H['bag_root']=H['bag_01']=np.array(g['c']+[0,0,bv[:,2].max()*.0+8.4]);H['bag_02']=np.array(g['c'])
print('bag',BGv.min(0).round(1),BGv.max(0).round(1),'uv',bu.min(0).round(2),bu.max(0).round(2))
# ---- the skirt: 8 panels hang on its own surface
SV=P['skirt'][0].reshape(-1,NC,3)[:NR+1];ang=np.arctan2(SV[...,0],-(SV[...,1]+.8));zj=[76.3,63.9,51.5,SV[NR-1,:,2].mean()+.2];SR=[]
for k in range(8):
    a=k*np.pi/4;a=(a+np.pi)%(2*np.pi)-np.pi;c=[]
    for z in zj:
        w=np.exp(-((SV[...,2]-z)/1.6)**2-(((ang-a+np.pi)%(2*np.pi)-np.pi)/.10)**2)+1e-12;p=(SV*w[...,None]).sum((0,1))/w.sum();c.append([p[0],p[1],z])
    c=np.array(c);c=np.r_[c,[c[3]+(c[3]-c[2])/np.linalg.norm(c[3]-c[2])*3.]];SR.append(c)
for k,nm in enumerate(('f','fl','l','bl','b','br','r','fr')):
    for j in range(3):H[f'skirt_{nm}_0{j+1}']=SR[k][j]
off=np.cumsum([0]+[len(p['v']) for _,p in G]);gi={g:i for i,(g,_) in enumerate(G)};cat=lambda k:np.concatenate([p[k] for _,p in G]);T=np.concatenate([p['T']+o for (_,p),o in zip(G,off)]);grp=[];s=0
for g,p in G:grp.append([s,len(p['T'])*3,g]);s+=len(p['T'])*3
K=json.load(open('old/site/hero.json'));D={k:K[k] for k in('names','pa','al','S')};names_=D['names'];D['H']=[list(map(float,H[n])) for n in names_]
def Rz(a):a=np.radians(a);return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
VJ={n:np.array(H[n],float) for n in names_};FC={}
for q in 'lr':d=VJ['ball_'+q]-VJ['foot_'+q];FC[q]=float(np.degrees(np.arctan2(d[0],-d[1])));VJ['ball_'+q]=VJ['foot_'+q]+Rz(-FC[q])@d
kk=K['K'];al={b:a for a,b in K['al'].items()};KH_=np.array([VJ[al[n]] for n in kk['names']]);KH_[kk['names'].index('Root')]=0;hh=lambda n:KH_[kk['names'].index(n)];A={}
for q in 'lr':
    s=1 if q=='l' else -1;d1,d2=hh('lowerarm_'+q)-hh('upperarm_'+q),hh('hand_'+q)-hh('lowerarm_'+q);u,f=nz(d1),nz(d2);ax=nz(np.cross(u,(0,-1,0)));fwd=nz(np.cross(ax,u));f0=np.degrees(np.arctan2(f@fwd,f@u));k=nz(hh('index_01_'+q)-hh('pinky_01_'+q));g=nz(hh('middle_01_'+q)-hh('hand_'+q));ins=nz(fwd-f*(fwd@f));kq=nz(k-f*(k@f));o_=np.degrees(np.arctan2(np.cross(kq,ins)@f,kq@ins));k=nz(k-g*(k@g));A[q]=dict(s=s,u=u.tolist(),f=f.tolist(),ax=ax.tolist(),f0=float(f0),b=(-fwd).tolist(),k=k.tolist(),g=g.tolist(),pn=(nz(np.cross(k,g))*s).tolist(),off=float(o_),L1=float(np.linalg.norm(d1)),L2=float(np.linalg.norm(d2)))
print('arms',{q:(round(A[q]['L1'],1),round(A[q]['L2'],1),'rest bend',round(A[q]['f0'],1),'turn',round(A[q]['off'],1)) for q in A},'feet out',{q:round(FC[q],1) for q in FC})
hd=json.loads(json.dumps(N['K']['hand']));sc=lambda x:(np.array(x)*KH).tolist()
for q in 'lr':hd['M'][q]=(RH[q]@np.array(hd['M'][q])).tolist()
for a in('K','MC','J'):hd[a]={f:sc(x) for f,x in hd[a].items()}
hd['balls']=[[a,b_,sc(c),r*KH,w*KH] for a,b_,c,r,w in hd['balls']]
for x in hd['flesh']['l']:q=x[0][-1];x[3]=((np.array(x[3])-Hn['hand_'+q])@RH[q].T*KH+H['hand_'+q]).round(4).tolist();x[4]=(np.array(x[4])@RH[q].T*KH).round(4).tolist()
sl=N['K']['sl'];CJ=HD['CJ'].astype(float);ns=dict(A=(R_@np.array(sl['A']).reshape(3,3)).ravel().tolist(),t=((np.array(sl['t'])-hl)@R_.T*KH+H['hand_l']).tolist(),roll=sl['roll'],tip=sc(sl['tip']),rest=sc(sl['rest']),pul=sc(sl['pul']),pin=sc(sl['pin']),eye=[-CJ[0],CJ[1]-4.2,CJ[2]],pou=BG['mouth'].tolist())
if os.path.exists('num.json'):ns['num']=json.load(open('num.json'))
D['K']=dict(names=kk['names'],pa=kk['pa'],H=KH_.tolist(),spine=kk['spine'],neck=kk['neck'],A=A,flow=1,knee=70,heel=30,low=4,shr=6.5,hand=hd,sl=ns,speed=1.075,tempo=1.07,size=round(D['S']/149.6817,4))
D['FC']=FC;D['al'].update(bag_root='spine_01',bag_01='spine_01',bag_02='spine_01');D['pou']=BG['pou'].tolist();D['bag']=dict(o=BG['o'].tolist());sl0=N['sl'];D['sl']=dict(o=int(off[gi['sling']]),co=sc(sl0['co']),pu=sc(sl0['pu']),w=sl0['w'],n0=sl0['n0'],n1=sl0['n1']);D['pg']=[int(off[gi['pouch']]),int(off[gi['pouch']+1])];D['rad']=N['rad'];D['skrest']=[c.round(4).tolist() for c in SR]
# shapes: blink, brows, knees and elbows. The cloth over a joint takes the shape of the skin under it
ids=HD['ids'];iv=-np.ones(len(BS['V']),int);iv[ids]=np.arange(len(ids))+of['head'];d=HD['bl'].sum(0);i=np.where(np.abs(d).max(1)>.01)[0];D['blink']=dict(i=(i+of['head']).tolist(),d=np.round(d[i],3).ravel().tolist())
fr_=json.load(open('../n43/frown.json'));fi=np.array(fr_['i']);fd=np.array(fr_['d']).reshape(-1,3)*[1.2,1.1,1.1];ok=iv[fi]>=0;D['frown']=dict(i=iv[fi][ok].tolist(),d=np.round(fd[ok]*.75,3).ravel().tolist())
tg=np.array([str(t) for t in HD['tag']]);D['eyes']={q:dict(i=(np.where(tg=='ball'+q)[0]+of['head']).tolist(),c=(CJ*[1 if q=='l' else -1,1,1]).tolist()) for q in 'lr'};D['shape']={}
im_={'leg':(LMAP['leg'][0],LMAP['leg'][1])}
for q in 'lr':x=np.where(BS['VP']==pn.index('arm_'+q))[0];im_['arm_'+q]=(x,np.arange(len(x)))
for nm_ in('knee','elbow'):
    for q in 'lr':
        z=np.load('../n43/bend.npz')[f'{nm_}_{q}'];p='leg' if nm_=='knee' else 'arm_'+q;bi_,nw=im_[p];M=MP[('calf_' if nm_=='knee' else 'lowerarm_')+q][2];dd=np.zeros((len(P[p][0]),3));ok=nw>=0;dd[nw[ok]]=z[bi_[ok]]@M.T;i=np.where(np.abs(dd).max(1)>.01)[0];I_=(i+of[p]).tolist();D_=np.round(dd[i],3).ravel().tolist()
        c='pants' if nm_=='knee' else 'sleeve_'+q;t_=cKDTree(P[p][0]);dq,jq=t_.query(P[c][0],k=4);w=1/(dq+.3);e=(dd[jq]*(w/w.sum(1)[:,None])[...,None]).sum(1)*(1.1 if c=='pants' else 1.);i=np.where(np.abs(e).max(1)>.02)[0];I_+=(i+NB+ow[c]).tolist();D_+=np.round(e[i],3).ravel().tolist();D['shape'][f'{nm_}_{q}']=dict(i=I_,d=D_)
part=np.empty(off[-1],object);part[:]='prop';a=gi['body'];part[off[a]:off[a+1]]=np.array(BODY)[VPb[G[a][1]['id']]];a=gi['wear'];part[off[a]:off[a+1]]=np.array([{'shirt':'tank'}.get(k,k) for k in WEAR])[VPw[G[a][1]['id']]]
for g in('hair','rope','bag'):a=gi[g];part[off[a]:off[a+1]]=g
D['part']=part.tolist()
# solid balls of the legs for the skirt: the pants, not the skin
col=[]
for q,s in(('l',1),('r',-1)):
    J_=[H['thigh_'+q],H['calf_'+q],H['foot_'+q]];pv=P['pants'][0];pv=pv[pv[:,0]*s>-.5]
    for nm_,a,b_,ts in(('thigh_',J_[0],J_[1],np.linspace(.02,.96,8)),('calf_',J_[1],J_[2],np.linspace(.04,.9,8))):
        u=nz(b_-a);Lh=np.linalg.norm(b_-a)
        for t in ts:
            c=a+(b_-a)*t;w=pv[np.abs((pv-c)@u)<1.6];r=np.linalg.norm((w-c)-np.outer((w-c)@u,u),axis=1);k=r<13
            if k.sum()<6:col.append([nm_+q,*c.round(2).tolist(),6.5]);continue
            c2=c+((w[k]-c).max(0)+(w[k]-c).min(0))/2*[1,1,0];rr=np.linalg.norm((w[k]-c2)-np.outer((w[k]-c2)@u,u),axis=1);col.append([nm_+q,*c2.round(2).tolist(),round(float(np.percentile(rr,60)),2)])
    fo=[c for c in N['col'] if c[0] in('foot_'+q,'ball_'+q)];NH=dict(zip(N['names'],np.array(N['H'],float)));dq_=Rz(FC[q]-N['FC'][q]);k_=np.linalg.norm(H['ball_'+q]-H['foot_'+q])/np.linalg.norm(NH['ball_'+q]-NH['foot_'+q])
    for c in fo:o_=dq_@(np.array(c[1:4])-NH[c[0]])*k_;col.append([c[0],*(H[c[0]]+o_).round(2).tolist(),round(c[4]*k_,2)])
D['col']=col;print('leg balls',[(c[0],c[4]) for c in col if c[0][-1]=='l'][:16])
# what the cloth code needs: which points are the simulated skirt, main part of the shirt, places of strap and bag
D['ori']=dict(sk=int(NB+ow['skirt']),nc=NC,nr=NR,sk2=int(NB+ow['skirt2']),n2=len(P['skirt2'][0]),ns=len(P['skirt'][0]));D['nt']=int(len(P['shirt'][0]))
D['cb']=dict(C=(BGv.min(0)*.5+BGv.max(0)*.5).tolist(),o=AC['bag']['o'].tolist(),s=sd.tolist(),pv=(AC['bag']['c']+np.array([0,0,8.6])).tolist(),h=float(np.ptp(BGv[:,2])),back=float(((BGv-AC['bag']['c'])@AC['bag']['o']).min()),wd=float(np.ptp(BGv@sd)/2),th=float(np.ptp(BGv@AC['bag']['o'])/2))
sp_=P['strap'][0];D['stz']=[float(sp_[:,2].min())]
D['lk']=dict(o=int(off[gi['hair']]),n=len(h_),**hairmove.places(h_))
D.update(n=int(off[-1]),nb=int(off[1]),v=b64(cat('v').astype('f4')),nn=b64(cat('n').astype('f4')),uv=b64(cat('uv').astype('f4')),src=b64(cat('src').astype('i4')),T=b64(T.astype('u2')),wi=b64(cat('wi').astype('u1')),ww=b64(cat('ww').astype('f4')),grp=grp);assert off[-1]<65536,off[-1]
os.makedirs('site',exist_ok=True);json.dump(D,open('site/oriang.json','w'),default=float);print('points',D['n'],'triangles',len(T),[(g,n//3) for _,n,g in grp],os.path.getsize('site/oriang.json')//1024,'KB','height',cat('v')[:,2].max().round(1))
