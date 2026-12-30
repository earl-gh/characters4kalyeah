"""joins all parts of Paeng: UV charts packed in one sheet, the cap of stubble with its own sheet, and all data for the motion code. Numbers of hero 3 are carried to his joints"""
import pickle,json,base64,collections,os,sys
from bodyp import *
from clo import near
from lp import loops
import huv
from scipy.sparse.csgraph import connected_components as CCs
from scipy.spatial import cKDTree
D0=pickle.load(open('b2.pkl','rb'));PT,H,MP,RH,KH,NT,SHN=[D0[k] for k in('PT','H','MP','RH','KH','NT','SHN')];HD=np.load('head.npz',allow_pickle=True);HU=np.load('huvp.npz')['U'];nI=len(names);HI=IX['head']
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
P={};UV={}
# lower lid as on the sheet. The blink takes the shift back, so the closed eye stays closed
HD={k:HD[k] for k in HD.files};from facep import lidlow
_V=HD['V'].copy();_b=np.zeros(len(_V),bool);_b[HD['balll']]=_b[HD['ballr']]=True;_t=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));_z=-lidlow(np.abs(_V[:,0]))*_t((148.9-_V[:,2])/.9)*_t((_V[:,2]-145.3)/1.9)*(_V[:,1]<-5)*~_b
HD['V']=_V+np.c_[0*_z,0*_z,_z];_B=HD['BL'].copy();_B[:,2]-=_z*(np.abs(_B).max(1)>1e-3);HD['BL']=_B
P['head']=(HD['V'],HD['F'],HD['W'])
for k in PT:P[k]=(PT[k][0],PT[k][1],PT[k][2])
for k in('arm_l','arm_r','leg','hips','leg_cap','tank','sole_l','sole_r','strap'):UV[k]=PT[k][3].astype(float).copy()
def isl(F,U):
    n=len(F);k=np.round(U*4096*(1 if U.max()<3 else .1)).astype(np.int64);d={};r=[];c=[]
    for i in range(n):
        for j in range(4):
            if F[i,j]<0:continue
            q=(F[i,j],k[i,j,0],k[i,j,1])
            if q in d:r.append(i);c.append(d[q])
            else:d[q]=i
    return CCs(sp.coo_matrix((np.ones(len(r)),(r,c)),(n,n)),directed=False)[1]
def areas(V,F,U):
    q=F[:,3]>=0;x=lambda a,b,c:np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]))/2;a2=x(U[:,0],U[:,1],U[:,2])+np.where(q,x(U[:,0],U[:,2],U[:,3]),0);v=V[np.maximum(F,0)];y=lambda a,b,c:np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;return a2,y(v[:,0],v[:,1],v[:,2])+np.where(q,y(v[:,0],v[:,2],v[:,3]),0)
def cm(V,F,U,k):      # every chart in true centimetres
    li=isl(F,U);a2,a3=areas(V,F,U)
    for i in range(li.max()+1):
        m=li==i;U[m]*=np.sqrt(a3[m].sum()/max(a2[m].sum(),1e-12))
    return U
def fix(V,F,U):       # charts that are stretched a lot in one direction are pulled back to true lengths
    li=isl(F,U);U=U.copy()
    for i in range(li.max()+1):
        m=np.where(li==i)[0]
        for _ in range(3):
            f=F[m];u=U[m];A=np.zeros((2,2));b=0
            e3=V[f[:,1]]-V[f[:,0]];e2=u[:,1]-u[:,0];g3=V[f[:,2]]-V[f[:,1]];g2=u[:,2]-u[:,1];w=np.r_[np.linalg.norm(e3,axis=1),np.linalg.norm(g3,axis=1)];d=np.r_[e2,g2];M=np.c_[d[:,0]**2,2*d[:,0]*d[:,1],d[:,1]**2];s,_,_,_=np.linalg.lstsq(M,w**2,rcond=None);S=np.array([[s[0],s[1]],[s[1],s[2]]]);ev,ew=np.linalg.eigh(S)
            if ev.min()<=0:break
            U[m]=U[m]@(ew@np.diag(np.sqrt(ev))@ew.T)
    return U
for k in list(UV):UV[k]=cm(P[k][0],P[k][1],fix(P[k][0],P[k][1],UV[k]),k)
V,F=P['shorts'][:2];nf=len(F);az=lambda V,cy:np.arctan2(V[:,0],-(V[:,1]-cy));U=np.zeros((nf,4,2));wq=SHN['waist'];par=np.c_[(az(V,2.4)%(2*np.pi))*18.5,V[:,2]];u=par[F[:wq]].copy();mx=u[...,0].max(1);per=2*np.pi*18.5;u[...,0]+=np.where((mx[:,None]-u[...,0])>per/2,per,0);U[:wq]=u
m_=SHN['cols'];fo=SHN['first'];nr=(nf-wq)//(2*m_);assert (nf-wq)==2*m_*nr
for s in range(2):
    base=fo+s*nr*m_;R3=V[base:base+nr*m_].reshape(nr,m_,3);st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R3,axis=0),axis=2).mean(1))]+3.;wd=np.linalg.norm(R3[3]-np.roll(R3[3],-1,0),axis=1).mean()
    for r in range(nr):
        for j in range(m_):
            i=wq+(s*nr+r)*m_+j;f=F[i];own=lambda x:x>=base+r*m_ and x<base+(r+1)*m_
            for c in range(4):
                x=f[c]
                if own(x):jj=(x-base)%m_;v=st[r]
                else:
                    v=0. if r==0 else st[r-1];jj=(x-base)%m_ if r else None
                    if r==0:      # the ring of the crotch: same column as the point below it
                        y=[f[(c+1)%4],f[(c-1)%4]];y=[a for a in y if own(a)][0];jj=(y-base)%m_
                if jj==0 and j==m_-1:jj=m_
                U[i,c]=[jj*wd+(200+s*150),-v]
UV['shorts']=U
def un(k,V,F):
    U,nc,d_,_=huv.unwrap(V,F);print(k,'charts',nc);return cm(V,F,U*100,k)
hv,hf=P['head'][:2];face,cap,loose=HD['face'],HD['cap'],HD['loose'].copy();isb=np.array([str(HD['lab'][f[0]]).startswith('ball') for f in hf]);loose&=~isb;U=np.zeros((len(hf),4,2));U[face]=cm(hv,hf[face],HU[face]*30,'f')
key=pickle.dumps((hv[np.unique(hf[loose])].round(3),P['chest'][0].round(3)))
if os.path.exists('uvc.pkl') and pickle.load(open('uvc.pkl','rb'))[0]==key:UL,UC=pickle.load(open('uvc.pkl','rb'))[1:]
else:
    lf=hf[loose];u_=np.unique(lf[lf>=0]);mp=np.full(len(hv),-1);mp[u_]=np.arange(len(u_));UL=un('mouth and eyes',hv[u_],np.where(lf>=0,mp[lf],-1));UC=un('chest',*P['chest'][:2]);pickle.dump((key,UL,UC),open('uvc.pkl','wb'))
U[loose]=UL+[2000,0]
for q in 'lr':      # an eyeball lies flat round the middle of the iris
    b=HD['ball'+q];c=HD['CJ']*[1 if q=='l' else -1,1,1];rj=float(HD['RJ']);g=nz(hv[b[0]]-c);a=nz(np.cross([0,0,1.],g));e=np.cross(g,a);d=nz(hv[b]-c);t=np.arccos(np.clip(d@g,-1,1))*rj;w=np.arctan2(d@e,d@a);par=np.zeros((len(hv),2));par[b]=np.c_[t*np.cos(w),t*np.sin(w)];m=isb&np.isin(hf[:,0],b);U[m]=par[np.maximum(hf[m],0)]+[3000 if q=='l' else 3200,0]
UV['head']=U;UV['chest']=UC
BODY=['head','arm_l','arm_r','leg','chest','hips','leg_cap','tank','shorts','sole_l','sole_r','strap'];DENS=dict(head=2.0,arm_l=1.15,arm_r=1.15,leg=1.,tank=1.05,shorts=.95,chest=.9,strap=1.3,hips=.45,leg_cap=.4)
R=2048
def pack(boxes,pad=5/R):
    def go(s):
        N_=512;sky=np.zeros(N_);o=[]
        for b in sorted(range(len(boxes)),key=lambda i:-boxes[i][3]*boxes[i][2]):
            best=None
            for rot in(0,1):
                w,g=(boxes[b][2]*s+pad,boxes[b][3]*s+pad)[::1-2*rot];c=int(np.ceil(w*N_))
                if c>N_:continue
                m=np.lib.stride_tricks.sliding_window_view(sky,c).max(1);x=int(np.argmin(m+np.arange(len(m))*1e-7));y=m[x]
                if y+g<=1-pad and (best is None or y+g<best[0]):best=(y+g,x,y,c,rot)
            if best is None:return None
            t,x,y,c,rot=best;sky[x:x+c]=t;o.append((b,x/N_+pad/2,y+pad/2,rot))
        return o
    lo,hi=1e-4,.05
    for _ in range(20):
        md=(lo+hi)/2
        if go(md):lo=md
        else:hi=md
    for b,x,y,rot in go(lo):
        A,m,_,h_=boxes[b];u=A[m]*lo
        if rot:u=np.stack([h_*lo-u[...,1],u[...,0]],-1)
        A[m]=u+[x,y]
    return lo
def boxes_(A,F,sel,dens):
    li=isl(F[sel],A[sel]);o=[]
    for i in range(li.max()+1):
        m=sel[li==i];q=F[m]>=0;u=A[m][q];d=dens(m);
        best=None      # turned so that the box is smallest
        for a in np.radians(np.arange(0,90,5)):
            r=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);w=np.ptp(u@r,axis=0);t=w[0]*w[1]
            if best is None or t<best[0]*.97:best=(t,r)
        A[m]=A[m]@best[1];u=A[m][q];A[m]=(A[m]-u.min(0))*d;o.append([A,m,np.ptp(u[:,0])*d,np.ptp(u[:,1])*d])
    return o
lab=HD['lab'];bx=[]
for k in BODY:
    F=P[k][1];sel=np.where(~cap)[0] if k=='head' else np.arange(len(F));bx+=boxes_(UV[k],F,sel,lambda m:DENS.get(k,1.))
lo=pack(bx);print('charts',len(bx),'dots a cm: shirt',round(lo*R*1.05,1),'face',round(lo*R*2,1),'arm',round(lo*R*1.15,1))
HC=HU.copy()*30;ci=np.where(cap)[0];HC[HD['cap']]=cm(hv,hf[ci],HC[ci],'c');bx=boxes_(HC,hf,ci,lambda m:1.);l2=pack(bx);print('cap charts',len(bx),'dots a cm',round(l2*R,1))
UV['head'][ci]=HC[ci]
# ---- one body
of={};o=0;VA=[];FA=[];UA=[];FPa=[];WA=[]
for i,k in enumerate(BODY):v,f,w=P[k];of[k]=o;VA.append(v);FA.append(np.where(f>=0,f+o,-1));UA.append(UV[k]);FPa.append(np.full(len(f),i));WA.append(w/w.sum(1)[:,None]);o+=len(v)
NB=o;VB,FB,UB,PB,WB=map(np.concatenate,(VA,FA,UA,FPa,WA));VPb=np.concatenate([np.full(len(P[k][0]),i) for i,k in enumerate(BODY)]);isc=np.zeros(len(FB),bool);isc[of['head']*0:len(cap)]=cap
def top4(W):o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);return o,w/w.sum(1)[:,None]
WIb,WWb=top4(WB);print('weights lost by four bones',(1-np.sort(WB,1)[:,-4:].sum(1)).max().round(3))
# both sides of the shorts are cut into triangles as in a mirror
fs_=np.where(PB==BODY.index('shorts'))[0];ce=VB[FB[fs_]].mean(1);tk=cKDTree(ce)
for a,f in enumerate(fs_):
    if ce[a,0]>=-.02:continue
    d,j=tk.query(ce[a]*mir)
    if d>.3:continue
    g=VB[FB[fs_[j]]]*mir;h=VB[FB[f]];L=lambda x,y:np.abs(x-y).sum()
    if min(L(h[1],g[0])+L(h[3],g[2]),L(h[1],g[2])+L(h[3],g[0]))<min(L(h[0],g[0])+L(h[2],g[2]),L(h[0],g[2])+L(h[2],g[0])):FB[f]=np.roll(FB[f],1);UB[f]=np.roll(UB[f],1,0)
np.savez('body.npz',V=VB,F=FB,UV=UB,FP=PB,VP=VPb,cap=isc,parts=np.array(BODY),of=np.array([of[k] for k in BODY]))
D={k:J[k] for k in('names','pa','al','S')}
key=np.unique(np.round(VB,3),axis=0,return_inverse=True)[1].ravel();TB=tri(FB);fn=np.cross(VB[TB[:,1]]-VB[TB[:,0]],VB[TB[:,2]]-VB[TB[:,0]]);NN=np.zeros((key.max()+1,3))
for i in range(3):e1,e2=nz(VB[TB[:,(i+1)%3]]-VB[TB[:,i]]),nz(VB[TB[:,(i+2)%3]]-VB[TB[:,i]]);np.add.at(NN,key[TB[:,i]],nz(fn)*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
NN=nz(NN)[key]
def pk(V,F,U,wi,ww,src,nn):
    q=F[:,3]>=0;T=np.r_[F[:,:3],F[q][:,[0,2,3]]];u=np.r_[U[:,:3],U[q][:,[0,2,3]]];c=T.ravel();kk=np.c_[c,np.round(u.reshape(-1,2)*16384)].astype(int);_,f,inv=np.unique(kk,axis=0,return_index=True,return_inverse=True);v=c[f];return dict(v=V[v],uv=u.reshape(-1,2)[f],n=nn[v],src=src[v],T=inv.reshape(-1,3),wi=wi[v],ww=ww[v],id=v)
G=[('body',pk(VB,FB[~isc],UB[~isc],WIb,WWb,np.arange(NB),NN))]
# ---- rope, pouch and slingshot of every hero
iv,inn,iu,iT,iwi,iww=arr('v','f4',3).astype(float),arr('nn','f4',3).astype(float),arr('uv','f4',2).astype(float),arr('T','u2',3).astype(int),arr('wi','u1',4),arr('ww','f4',4);gr={g:(a,b) for a,b,g in I['grp']}
def sub(g):a,b=gr[g];t=iT[a//3:(a+b)//3];u,i=np.unique(t,return_inverse=True);assert (np.diff(u)==1).all();return iv[u],inn[u],iu[u],i.reshape(-1,3),u
def rad(V,T,X,cy):      # how far the cloth lies out at the angle and height of every point
    d=np.c_[X[:,0],X[:,1]-cy];d/=np.linalg.norm(d,axis=1)[:,None];Dn=np.c_[d,0*d[:,0]];O=np.c_[0*d[:,0],np.full(len(d),cy),X[:,2]]
    import geo_;sys.path.insert(0,'../n43');from geo import ray
    h=ray(V,T,O+Dn*40,-Dn,'near');return 40-h
rp,rn,ru,rT,rg=sub('rope');it=B['VP']==parts.index('tank');IVt=IV[it];ft=B['FP']==parts.index('tank');mp=np.full(len(IV)+1,-1);mp[np.where(it)[0]]=np.arange(it.sum());Tt=tri(np.where(B['F'][ft]>=0,mp[B['F'][ft]],-1))
z1=ZM(rp[:,2])*1.;zc=82.5;zq=rp.copy();zq[:,2]=np.clip(rp[:,2],81.4,83.3);r0=rad(IVt,Tt,zq,-1.5);r0=np.where(np.isfinite(r0),r0,np.nanmedian(r0));rr=np.hypot(rp[:,0],rp[:,1]+1.5)-r0;aa=np.arctan2(rp[:,0],-(rp[:,1]+1.5))
TV,TF=PT['tank'][0],tri(PT['tank'][1]);TF=TF[(TF<NT).all(1)];zn=84.9+(rp[:,2]-82.45)*1.04;q=np.c_[np.sin(aa)*20,2-np.cos(aa)*20,np.where(np.abs(zn-84.9)<1.5,84.9,zn)];r1=rad(TV,TF,q,2.);
lp_=np.linspace(-np.pi,np.pi,181);q2=np.c_[np.sin(lp_)*20,2-np.cos(lp_)*20,np.full(181,84.9)];r2=rad(TV,TF,q2,2.);r2=np.convolve(np.pad(r2,4,mode='wrap'),np.ones(9)/9,'valid');cord=np.abs(zn-84.9)<1.6;r1=np.where(cord,np.maximum(np.interp(aa,lp_,r2),0),np.where(np.isfinite(r1),r1,15));rh=np.c_[np.sin(aa)*(r1+rr+.12),2-np.cos(aa)*(r1+rr+.12),zn]
nn=np.zeros_like(rh);k_=np.cross(rh[rT[:,1]]-rh[rT[:,0]],rh[rT[:,2]]-rh[rT[:,0]]);wk=np.unique(np.round(rp,3),axis=0,return_inverse=True)[1].ravel();nn=np.zeros((wk.max()+1,3));[np.add.at(nn,wk[rT[:,i]],k_) for i in range(3)];nn=nz(nn)[wk];nn*=np.sign((nn*rn).sum(1))[:,None]
G.append(('rope',dict(v=rh,uv=ru,n=nn,src=np.full(len(rh),-1),T=rT,wi=iwi[rg],ww=iww[rg])));print('rope size',rh.min(0).round(1),rh.max(0).round(1))
sys.path.append('../n43');import bag as BG_
BG=BG_.hang(rh,2.,-74.);n_=len(BG['v']);G.append(('pouch',dict(v=BG['v'],uv=BG['uv'],n=BG['n'],src=np.full(n_,-1),T=BG['T'],wi=np.tile([IX['pouch_swing'],0,0,0],(n_,1)),ww=np.tile([1.,0,0,0],(n_,1)))));H['pouch_swing']=BG['H']
sv,sn,su,sT,_=sub('sling');hl=Hi['hand_l'];R_=RH['l'];sv=(sv-hl)@R_.T*KH+H['hand_l'];G.append(('sling',dict(v=sv,uv=su,n=sn@R_.T,src=np.full(len(sv),-1),T=sT,wi=np.tile([IX['hand_l'],0,0,0],(len(sv),1)),ww=np.tile([1.,0,0,0],(len(sv),1)))))
G.append(('hair',pk(VB,FB[isc],UB[isc],WIb,WWb,np.arange(NB),NN)))
off=np.cumsum([0]+[len(p['v']) for _,p in G]);gi={g:i for i,(g,_) in enumerate(G)};cat=lambda k:np.concatenate([p[k] for _,p in G]);T=np.concatenate([p['T']+o for (_,p),o in zip(G,off)]);grp=[];s=0
for g,p in G:grp.append([s,len(p['T'])*3,g]);s+=len(p['T'])*3
D['H']=[list(map(float,H[n])) for n in names]
def Rz(a):a=np.radians(a);return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
VJ={n:np.array(H[n],float) for n in names};FC={}
for q in 'lr':d=VJ['ball_'+q]-VJ['foot_'+q];FC[q]=float(np.degrees(np.arctan2(d[0],-d[1])));VJ['ball_'+q]=VJ['foot_'+q]+Rz(-FC[q])@d
kk=J['K'];al={b:a for a,b in J['al'].items()};KH_=np.array([VJ[al[n]] for n in kk['names']]);KH_[kk['names'].index('Root')]=0;hh=lambda n:KH_[kk['names'].index(n)];A={}
for q in 'lr':
    s=1 if q=='l' else -1;d1,d2=hh('lowerarm_'+q)-hh('upperarm_'+q),hh('hand_'+q)-hh('lowerarm_'+q);u,f=nz(d1),nz(d2);ax=nz(np.cross(u,(0,-1,0)));fwd=nz(np.cross(ax,u));f0=np.degrees(np.arctan2(f@fwd,f@u));k=nz(hh('index_01_'+q)-hh('pinky_01_'+q));g=nz(hh('middle_01_'+q)-hh('hand_'+q));ins=nz(fwd-f*(fwd@f));kq=nz(k-f*(k@f));o_=np.degrees(np.arctan2(np.cross(kq,ins)@f,kq@ins));k=nz(k-g*(k@g));A[q]=dict(s=s,u=u.tolist(),f=f.tolist(),ax=ax.tolist(),f0=float(f0),b=(-fwd).tolist(),k=k.tolist(),g=g.tolist(),pn=(nz(np.cross(k,g))*s).tolist(),off=float(o_),L1=float(np.linalg.norm(d1)),L2=float(np.linalg.norm(d2)))
print('arms',{q:(round(A[q]['L1'],1),round(A[q]['L2'],1),'rest bend',round(A[q]['f0'],1),'turn',round(A[q]['off'],1)) for q in A},'feet out',{q:round(FC[q],1) for q in FC})
hd=json.loads(json.dumps(I['K']['hand']));sc=lambda x:(np.array(x)*KH).tolist()
for q in 'lr':hd['M'][q]=(RH[q]@np.array(hd['M'][q])).tolist()
for a in('K','MC','J'):hd[a]={f:sc(x) for f,x in hd[a].items()}
if 'size' in hd:hd['size']=float(hd['size'])*KH
hd['balls']=[[a,b_,sc(c),r*KH,w*KH] for a,b_,c,r,w in hd['balls']]
for x in hd['flesh']['l']:q=x[0][-1];x[3]=((np.array(x[3])-Hi['hand_'+q])@RH[q].T*KH+H['hand_'+q]).round(4).tolist();x[4]=(np.array(x[4])@RH[q].T*KH).round(4).tolist()
sl=I['K']['sl'];ns=dict(A=(R_@np.array(sl['A']).reshape(3,3)).ravel().tolist(),t=((np.array(sl['t'])-hl)@R_.T*KH+H['hand_l']).tolist(),roll=sl['roll'],tip=sc(sl['tip']),rest=sc(sl['rest']),pul=sc(sl['pul']),pin=sc(sl['pin']),eye=[-6.42,float(HD['CJ'][1]-4.2),148.72],pou=BG['mouth'].tolist())
if os.path.exists('nump.json'):ns['num']=json.load(open('nump.json'))
D['K']=dict(names=kk['names'],pa=kk['pa'],H=KH_.tolist(),spine=kk['spine'],neck=kk['neck'],A=A,flow=1,knee=70,heel=30,low=4,shr=6.5,hand=hd,sl=ns,speed=1.075,tempo=1.07,size=round(D['S']/149.6817,4))
D['FC']=FC;D['pou']=BG['pou'].tolist();D['bag']=dict(o=BG['o'].tolist());sl0=I['sl'];D['sl']=dict(o=int(off[gi['sling']]),co=sc(sl0['co']),pu=sc(sl0['pu']),w=sl0['w'],n0=sl0['n0'],n1=sl0['n1']);D['pg']=[int(off[gi['pouch']]),int(off[gi['pouch']+1])];D['rad']=I['rad'];D['skrest']=I['skrest']
def shp(d,o):i=np.where(np.abs(d).max(1)>.01)[0];return dict(i=(i+o).tolist(),d=np.round(d[i],3).ravel().tolist())
D['blink']=shp(HD['BL'],of['head']);D['frown']=shp(HD['FR'],of['head']);D['eyes']={q:dict(i=(HD['ball'+q]+of['head']).tolist(),c=(HD['CJ']*[1 if q=='l' else -1,1,1]).tolist()) for q in 'lr'};D['shape']={}
for nm in('knee','elbow'):
    for q in 'lr':
        p='leg' if nm=='knee' else 'arm_'+q;s=I['shape'][f'{nm}_{q}'];d=np.zeros((len(IV),3));d[s['i']]=np.array(s['d']).reshape(-1,3);M=MP[('calf_' if nm=='knee' else 'lowerarm_')+q][2];D['shape'][f'{nm}_{q}']=shp(d[PT[p][4]]@M.T,of[p])
part=np.empty(off[-1],object);part[:]='prop';part[:off[1]]=np.array(BODY)[VPb[G[0][1]['id']]];a=gi['hair'];part[off[a]:off[a+1]]='scalp';part[off[gi['rope']]:off[gi['rope']+1]]='rope';D['part']=part.tolist();D['nt']=int(NT)
D['K']['toe']=[[11.0,-.9],[10.1,-2.9],[9.7,-3.2],[2.2,-3.2],[10.6,.2],[3.0,2.9]];D['K']['ank']=[28,50,26,10,10,62,16];D['cuff']=dict(o=int(of['shorts']),fo=int(fo),m=int(m_),nr=int(nr))
col=[]
for q,s in(('l',1),('r',-1)):
    t0,c0=H['thigh_'+q],H['calf_'+q];lv=P['leg'][0]
    for t in np.linspace(.12,1.,8):c=t0+(c0-t0)*t;w=lv[(np.abs(lv[:,2]-c[2])<1.8)&(lv[:,0]*s>0)];r=np.linalg.norm((w-c)[:,:2],axis=1).mean() if len(w)>5 else 8.2;col.append(['thigh_'+q,*c.round(2).tolist(),round(float(min(r,8.6)),2)])
    u,e=H['upperarm_'+q],H['lowerarm_'+q]
    for t in(0,.2,.4,.6,.85):c=u+(e-u)*t;w=P['arm_'+q][0];w=w[np.abs((w-c)@nz(e-u))<1.2];col.append(['upperarm_'+q,*c.round(2).tolist(),round(float(np.linalg.norm(w-c,axis=1).mean()) if len(w)>4 else 5.5,2)])
D['col']=col;hp=np.array(I['hull']['p'],float);D['hull']=dict(p=torso(hp).round(3).tolist(),wi=I['hull']['wi'],ww=I['hull']['ww'])
D.update(n=int(off[-1]),nb=int(off[1]),v=b64(cat('v').astype('f4')),nn=b64(cat('n').astype('f4')),uv=b64(cat('uv').astype('f4')),src=b64(cat('src').astype('i4')),T=b64(T.astype('u2')),wi=b64(cat('wi').astype('u1')),ww=b64(cat('ww').astype('f4')),grp=grp);assert off[-1]<65536
json.dump(D,open('site/paeng.json','w'),default=float);print('points',D['n'],'triangles',len(T),[(g,n//3) for _,n,g in grp],os.path.getsize('site/paeng.json')//1024,'KB','height',cat('v')[:,2].max().round(1))
