# joins all parts: one list of points, UV islands packed in one sheet, own sheets for hair and towel, and all data for the motion code
import pickle,json,base64,collections,os,sys
from clothj import *
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components as CCs
Q=pickle.load(open('parts.pkl','rb'));P=Q['P'];FIx=Q['FI'];LMAP=Q['LMAP'];GR=pickle.load(open('gearj.pkl','rb'));HM_=np.load(os.environ.get('HAIR','h_c')+'_m.npz');HD=dict(np.load('headj.npz',allow_pickle=True));HD['V']=Q['HV'];SHN=Q['SHN'];NT=Q['NT'];H=Q['H'];RH=Q['RH'];MP=Q['MP'];LB=np.load('../n43/lod0.npz')
from unfold import unfold;_h=P['head'];HD['V']=unfold(_h[0],_h[1],HD['tag']);P['head']=(HD['V'],)+tuple(_h[1:])
b2=np.array([IX.get(b,-1) for b in bn])
for k in('leg','head'):
    a=list(P[k]);w=a[3];wi=b2[a[2]];assert (wi[w>1e-4]>=0).all(),k;wi[wi<0]=0;P[k]=(a[0],a[1],wi,w)
# the face moves with the head only. With the neck in it the mouth and the chin slide against the eyes
v_,f_,i_,w_=P['head'];k_=sm((-v_[:,1]-4.5)/3)*sm((v_[:,2]-139.6)/2.);h_=i_==IX['head'];s_=(w_*h_).sum(1);t_=s_+(1-s_)*k_;w_=np.where(h_,w_*(t_/np.maximum(s_,1e-6))[:,None],w_*((1-t_)/np.maximum(1-s_,1e-6))[:,None]);w_/=w_.sum(1)[:,None];P['head']=(v_,f_,i_,w_)
FIx.update({k:np.where(BS['FP']==pn.index(k))[0] for k in('head',)});
for q in 'lr':k='arm_'+q;i=np.where(BS['FP']==pn.index(k))[0];FIx[k]=np.r_[i,np.full(len(P[k][1])-len(i),-1)]
one=lambda n:(np.tile([IX['head'],0,0,0],(n,1)),np.tile([1.,0,0,0],(n,1)))
# the ribs under the arm belong to the chest: only the last centimetres under the armpit go with the arm, in skin and cloth alike
for k_ in('upper','tank'):
    v_,f_,i_,w_=P[k_];w_=w_.copy();ar_=np.isin(i_,[names.index('upperarm_l'),names.index('upperarm_r')]);fa=(.14+.86*sm((v_[:,2]-101)/11))[:,None];w_=np.where(ar_,w_*fa,w_);sb=np.isin(i_,[j for j,n_ in enumerate(names) if n_.startswith('spine')]);has=(w_*sb).sum(1)[:,None];rest_=1-w_.sum(1)[:,None];w_=np.where(sb&(has>0),w_*(1+rest_/np.maximum(has,1e-9)),w_);w_/=w_.sum(1)[:,None];P[k_]=(v_,f_,i_,w_)
import hipsj as hips;P['hips']=hips.hips(P,SHN,NT);P['leg_cap']=hips.caps(P);P['chest']=P.pop('upper')      # the body is closed inside the clothes
PFA=np.zeros_like(HD['V'])
sv_,sf_,su_,SG_=GR['strap_b'];P['strap_b']=(sv_,sf_,*torsoW(sv_,.0,0.))
for k_ in('band_w','band_r'):P[k_]=GR['bands'][k_][:4]
import pocket;pocket.CU,pocket.CZ=9.6,75.;pv_,pf_,pu_=pocket.pockets(P,SHN);P['pocket']=(pv_,pf_,np.tile([names.index('pelvis'),0,0,0],(len(pv_),1)),np.tile([1.,0,0,0],(len(pv_),1)))
import slip;SL_=slip.build(P)
FI_={66:'foot_r',67:'ball_r',74:'foot_l',75:'ball_l'}      # the slippers still count bones as in the original file
def f4_(i,w):
    j=np.zeros_like(np.asarray(i));w=np.array(w,float)
    for a_,b_ in FI_.items():j[i==a_]=names.index(b_)
    w[~np.isin(i,list(FI_))]=0;return j,w/w.sum(1,keepdims=True)
for k_ in SL_:P[k_]=(*SL_[k_][:2],*f4_(*SL_[k_][2:4]))
from scalpj import scalp;P['scalp']=scalp(HD['V'],P['head'][1],P['head'][2],P['head'][3],(HM_['v'],HM_['i']))
import huv
A3=lambda V,F:(lambda T:np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1).sum()/2)(np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]])
def guv(par,F,per=None):
    U=par[np.maximum(F,0)].copy()
    if per:
        n=F>=0;mx=np.where(n,U[...,0],-1e9).max(1);U[...,0]+=np.where((mx[:,None]-U[...,0])>per/2,per,0)
    U[F<0]=0;return U
UV={};IS={}
def isl(F,U):      # islands: faces that share a point with the same UV
    n=len(F);k=np.round(U*4096).astype(np.int64);d={};r=[];c=[]
    for i in range(n):
        for j in range(4):
            if F[i,j]<0:continue
            q=(F[i,j],k[i,j,0],k[i,j,1])
            if q in d:r.append(i);c.append(d[q])
            else:d[q]=i
    return CCs(sp.coo_matrix((np.ones(len(r)),(r,c)),(n,n)),directed=False)[1]
for k in('leg','arm_l','arm_r','head'):
    V,F=P[k][:2];fi=FIx[k];U=np.zeros((len(F),4,2));o=fi>=0;U[o]=LB['UV'][fi[o]];q=(F>=0)&o[:,None]
    c2=lambda a,b_:np.abs(a[:,0]*b_[:,1]-a[:,1]*b_[:,0]);u=U[o];a_=(c2(u[:,1]-u[:,0],u[:,2]-u[:,0])+np.where(F[o][:,3]>=0,c2(u[:,2]-u[:,0],u[:,3]-u[:,0]),0)).sum()/2;e=np.sqrt(A3(V,F[o])/max(a_,1e-9));U*=e
    if (~o).any():      # new rows of the shoulder: ring times row
        n0=np.where(BS['VP']==pn.index(k))[0].size;Fn=F[~o];ring=(len(V)-n0)//4;par=np.zeros((len(V),2));j=np.arange(len(V)-n0);sp_=1.6;par[n0:]=np.c_[(j%ring)*sp_,(j//ring+1)*2.6]
        for f in Fn:
            a=[x for x in f if x<n0];b=[x for x in f if x>=n0]
            if len(a)==2:
                for x in a:
                    y=[b[t] for t in range(2) if ((list(f).index(x)-list(f).index(b[t]))%4) in(1,3)][0];par[x]=[par[y,0],0]
        U[~o]=guv(par,Fn,ring*sp_)+[500,0]
    UV[k]=U
az=lambda V,cy=0.:np.arctan2(V[:,0],-(V[:,1]-cy))
V,F=P['tank'][:2];U=np.zeros((len(F),4,2));o_=np.where((F<NT).all(1))[0];ho=[set(zip(l.tolist(),np.roll(l,-1).tolist())) for l in(Q['RG']['hole_l'],Q['RG']['hole_r'])];ho=ho[0]|ho[1];ho|={(b,a) for a,b in ho};ed={};r=[];c=[]
for i in o_:
    for a,b in zip(F[i],np.roll(F[i],-1)):
        a,b=int(a),int(b)
        if (a,b) in ho:continue
        if (b,a) in ed:r.append(i);c.append(ed[(b,a)])
        ed[(a,b)]=i
cc=CCs(sp.coo_matrix((np.ones(len(r)),(r,c)),(len(F),len(F))),directed=False)[1];big=collections.Counter(cc[o_]).most_common(3);print('tee pieces',big);m_=V[F].mean(1);lay=np.full(len(F),-1);lay[cc==big[0][0]]=0
for k_,_ in big[1:]:lay[cc==k_]=2 if m_[cc==k_][:,0].mean()>0 else 3
ys_=np.interp(m_[:,2],[108,114,134],[CYV,2.2,3.2]);lay[(lay==0)&(m_[:,1]>ys_)]=1
def arap(V,F,U,it=60):
    """flat cloth with least stretch: every triangle keeps its true size and shape as well as it can. Starts from U (per face corner), keeps place and turn"""
    k=np.unique(np.c_[F.ravel(),np.round(U.reshape(-1,2)*1e4)].astype(np.int64),axis=0,return_index=True,return_inverse=True);ix=k[2].reshape(F.shape);W=U.reshape(-1,2)[k[1]].copy();f=np.r_[ix[:,:3],ix[:,[0,2,3]]];g=np.r_[F[:,:3],F[:,[0,2,3]]];P=V[g]
    e1=P[:,1]-P[:,0];l=np.linalg.norm(e1,axis=1)+1e-9;x=e1/l[:,None];nn=np.cross(e1,P[:,2]-P[:,0]);A=np.linalg.norm(nn,axis=1);y=np.cross(nz(nn),x);R=np.stack([np.zeros((len(g),2)),np.c_[l,0*l],np.c_[((P[:,2]-P[:,0])*x).sum(1),((P[:,2]-P[:,0])*y).sum(1)]],1)
    q=W[f];s0=np.sign(((q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,2,0]-q[:,0,0])*(q[:,1,1]-q[:,0,1])).sum());R[...,1]*=s0;n=len(W);w=[];E=[(0,1,2),(1,2,0),(2,0,1)]
    for i,j,o in E:a,b=R[:,i]-R[:,o],R[:,j]-R[:,o];w.append(np.clip((a*b).sum(1)/np.maximum(np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]),1e-6),.05,8))
    L=sp.csc_matrix((np.concatenate([np.r_[c,c,-c,-c] for c in w]),(np.concatenate([np.r_[f[:,i],f[:,j],f[:,i],f[:,j]] for i,j,o in E]),np.concatenate([np.r_[f[:,i],f[:,j],f[:,j],f[:,i]] for i,j,o in E]))),(n,n))+1e-6*sp.eye(n,format='csc')
    from scipy.sparse.linalg import splu
    S=splu(L.tocsc());W0=W.copy()
    for _ in range(it):
        C=sum(c[:,None,None]*np.einsum('ni,nj->nij',W[f[:,i]]-W[f[:,j]],R[:,i]-R[:,j]) for c,(i,j,o) in zip(w,E));u,_s,v=np.linalg.svd(C);d=np.sign(np.linalg.det(u@v));u[:,:,1]*=d[:,None];M=u@v;B=1e-6*W0
        for c,(i,j,o) in zip(w,E):h=np.einsum('nij,nj->ni',M,R[:,i]-R[:,j])*c[:,None];np.add.at(B,f[:,i],h);np.add.at(B,f[:,j],-h)
        W=S.solve(B)
    return W[ix]
for k_ in range(4):
    j_=np.where(lay==k_)[0]
    if k_>1:      # a sleeve opens at its under side
        q=['l','r'][k_-2];ax_=AXJ[q];c_=H['upperarm_'+q];d_=V-c_;t_=d_@ax_;up_=nz(np.cross(ax_,[0,1,0]));up_*=np.sign(up_[2]);f_=np.cross(up_,ax_);a_=np.arctan2((d_-np.outer(t_,ax_))@f_,(d_-np.outer(t_,ax_))@up_);u=np.stack([a_*8.4,-t_],1)[F[j_]];mx=u[...,0].max(1);w_=(mx[:,None]-u[...,0])>8.4*np.pi;u[...,0]+=np.where(w_,2*np.pi*8.4,0);U[j_]=u+[k_*100,0]
    else:
        u_,t_,W_,au,a3=huv.lscm(V,np.r_[F[j_][:,:3],F[j_][:,[0,2,3]]]);t_=t_[:len(j_)];ix=np.searchsorted(u_,F[j_]);W_=W_.copy()
        # upright: up in space is up in the picture
        g=np.linalg.lstsq(np.c_[V[u_][:,[0,2]],np.ones(len(u_))],W_,rcond=None)[0][1];g/=np.linalg.norm(g);W_=np.c_[W_@[g[1],-g[0]],W_@g];U[j_]=W_[ix]+[k_*100,0];print('tee chart',k_,len(j_),'turned over',int((au<=0).sum()))
for k_ in range(4):j_=np.where(lay==k_)[0];U[j_]=arap(V,F[j_],U[j_])
Q_TEE=lay
# the turned in edge has its own place in the picture, else it paints over the trim
lp=np.where((F>=NT).any(1))[0];u_,ii_=np.unique(F[lp][F[lp]>=0],return_inverse=True);Fl=np.full((len(lp),4),-1);Fl[F[lp]>=0]=ii_;LU,nc,d_,_=huv.unwrap(V[u_],Fl);LU=LU.reshape(len(lp),4,2);e3=np.linalg.norm(V[F[lp][:,1]]-V[F[lp][:,0]],axis=1).sum();e2=np.linalg.norm(LU[:,1]-LU[:,0],axis=1).sum();U[lp]=LU*(e3/e2)+[600,0];U[lp]+=[0,0];print('lip charts',nc);UV['tank']=U
V,F=P['shorts'][:2];c=V[F].mean(1);U=np.zeros((len(F),4,2));up=np.arange(len(F))<SHN['waist'];par=np.c_[(az(V,-2.6)%(2*np.pi))*16,V[:,2]];U[up]=guv(par,F[up],32*np.pi)
m_=SHN['cols'];fo=SHN['first'];nr_=(len(F)-SHN['waist'])//(2*m_)
for s in range(2):
    base=fo+s*nr_*m_;R3=V[base:base+nr_*m_].reshape(nr_,m_,3);st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R3,axis=0),axis=2).mean(1))]+3.0
    for r_ in range(nr_):
        for j in range(m_):
            i=SHN['waist']+(s*nr_+r_)*m_+j;f=F[i];rev=(f[0]-base)//m_==r_ and f[0]>=base and (f[1]-base)//m_==r_ and f[1]>=base;v0=0 if r_==0 else st[r_-1];q=np.array([[j,v0],[j+1,v0],[j+1,st[r_]],[j,st[r_]]],float)*[[1.95,-1.]];U[i]=(q[::-1] if rev else q)+[200+s*100,0]
UV['shorts']=U
import time;kc=pickle.dumps((P['chest'][0].round(4),P['chest'][1],[(P[k][0].round(4),P[k][1]) for k in ['hips','leg_cap','scalp']]))
if os.path.exists('uvc.pkl') and pickle.load(open('uvc.pkl','rb'))[0]==kc:UV.update(pickle.load(open('uvc.pkl','rb'))[1])
else:
    ne_={}
    for k in('chest','hips','leg_cap','scalp'):
        U,nc,d_,_=huv.unwrap(P[k][0],P[k][1]);ne_[k]=U*1024/d_ if d_ else U;V_,F_=P[k][:2];q4=F_[:,3]>=0;ar_=lambda a,b_,c:np.abs((b_[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b_[:,1]-a[:,1])).sum()/2;u=U;ta=ar_(u[:,0],u[:,1],u[:,2])+ar_(u[q4,0],u[q4,2],u[q4,3]);ne_[k]=U*np.sqrt(A3(V_,F_)/ta);print(k,'charts',nc)
    UV.update(ne_);pickle.dump((kc,ne_),open('uvc.pkl','wb'))
UV['pocket']=pu_;UV['strap_b']=su_;UV.update({k_:GR['bands'][k_][4] for k_ in('band_w','band_r')});UV.update({k_:SL_[k_][4] for k_ in SL_});BODY=['head','scalp','arm_l','arm_r','leg','chest','hips','leg_cap','tank','shorts','pocket','strap_b','band_w','band_r','sole_l','sole_r','strap']
DENS=dict(strap_b=.9,band_w=1.,band_r=1.,head=1.8,scalp=.3,arm_l=1.05,arm_r=1.05,leg=.9,tank=1.3,shorts=.92,pocket=1.15,chest=.7,strap=1.3,frame=1.2,lens=1.2,gasket=.9,bridge=.9,strap_g=.9,ribbon=.9,hips=.25,leg_cap=.25)
# ---- packing: boxes on shelves, tallest first
boxes=[]
for k in BODY:
    U=UV[k];F=P[k][1];li=isl(F,U)
    for i in range(li.max()+1):
        m=np.where(li==i)[0];q=F[m]>=0;u=U[m][q];
        if np.ptp(u[:,0])<np.ptp(u[:,1]):U[m]=np.stack([U[m][...,1],-U[m][...,0]],-1);u=U[m][q]      # lying boxes
        dn=DENS.get(k,1.);U[m]=(U[m]-u.min(0))*dn;boxes.append([k,m,np.ptp(u[:,0])*dn,np.ptp(u[:,1])*dn])
R=2048
def pack_(s,pad=5/R):      # skyline: every box goes to the lowest free place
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
for _ in range(22):
    md=(lo+hi)/2
    if pack_(md):lo=md
    else:hi=md
for b,x,y,rot in pack_(lo):
    k,m,_,h_=boxes[b];u=UV[k][m]*lo
    if rot:u=np.stack([h_*lo-u[...,1],u[...,0]],-1)
    UV[k][m]=u+[x,y]
for b in sorted(boxes,key=lambda b:-b[2]*b[3])[:16]:print(b[0],len(b[1]),round(b[2],1),round(b[3],1))
print('islands',len(boxes),'dots a cm on the shirt',round(lo*R*.92,1),'face',round(lo*R*2,1))
# ---- one body
of={};o=0;VA=[];FA=[];UA=[];FPa=[];WI=[];WW=[]
for i,k in enumerate(BODY):v,f,wi,ww=P[k][:4];of[k]=o;VA.append(v);FA.append(np.where(f>=0,f+o,-1));UA.append(UV[k]);FPa.append(np.full(len(f),i));WI.append(wi);WW.append(ww);o+=len(v)
NB=o
VB,FB,UB,PB,WIb,WWb=map(np.concatenate,(VA,FA,UA,FPa,WI,WW));VPb=np.concatenate([np.full(len(P[k][0]),i) for i,k in enumerate(BODY)])
# both sides of the pants are cut into triangles the same way, as in a mirror. Else a line that is straight on the left bends on the right
from scipy.spatial import cKDTree as KT_
fs_=np.where((PB==BODY.index('shorts'))&(FB[:,3]>=0))[0];ce_=VB[FB[fs_]].mean(1);tk_=KT_(ce_);nr_=0
for k_,f_ in enumerate(fs_):
    if ce_[k_,0]>=-.02:continue
    d_,j_=tk_.query(ce_[k_]*[-1,1,1])
    if d_>.3:continue
    g_=VB[FB[fs_[j_]]]*[-1,1,1];h_=VB[FB[f_]];same=min(np.abs(h_[0]-g_[0]).sum()+np.abs(h_[2]-g_[2]).sum(),np.abs(h_[0]-g_[2]).sum()+np.abs(h_[2]-g_[0]).sum());other=min(np.abs(h_[1]-g_[0]).sum()+np.abs(h_[3]-g_[2]).sum(),np.abs(h_[1]-g_[2]).sum()+np.abs(h_[3]-g_[0]).sum())
    if other<same:FB[f_]=np.roll(FB[f_],1);UB[f_]=np.roll(UB[f_],1,0);nr_+=1
print('pants: quads turned',nr_)
np.savez('body.npz',V=VB,F=FB,UV=UB,FP=PB,VP=VPb,parts=np.array(BODY),of=np.array([of[k] for k in BODY]))
# ---- data
N=json.load(open('../nrd/narda.json'));K=json.load(open('old/site/hero.json'))
HB=[f'hair_{c}_0{k}' for c in 'lbr' for k in(1,2,3,4)];K['names']=K['names']+HB;K['pa']=K['pa']+[K['names'].index('head') if b[-1]=='1' else K['names'].index(b[:-1]+str(int(b[-1])-1)) for b in HB]
CHN=dict(l=[(13.2,3.,158.),(15.,3.4,149.),(15.6,3.6,140.),(15.4,3.6,131.),(15.2,3.8,121.)],r=[(-13.2,3.,158.),(-15.,3.4,149.),(-15.6,3.6,140.),(-15.4,3.6,131.),(-15.2,3.8,121.)],b=[(0,13.6,158.),(0,14.6,149.),(0,14.4,140.),(0,13.8,131.),(0,13.4,121.)])
for c in 'lbr':
    for k in range(4):H[f'hair_{c}_0{k+1}']=np.array(CHN[c][k],float)
names+=HB;IX.update({b:names.index(b) for b in HB});assert K['names']==names
D={k:K[k] for k in('names','pa','al','S')}
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();ar=lambda A,k,t:np.frombuffer(base64.b64decode(A[k]),t)
def pk(V,F,U,wi,ww,src,weld=True,nn=None):
    q=F[:,3]>=0;T=np.r_[F[:,:3],F[q][:,[0,2,3]]];u=np.r_[U[:,:3],U[q][:,[0,2,3]]];key=np.unique(np.round(V,3),axis=0,return_inverse=True)[1].ravel() if weld else np.arange(len(V));fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=np.zeros((key.max()+1,3))
    for i in range(3):
        e1,e2=nz(V[T[:,(i+1)%3]]-V[T[:,i]]),nz(V[T[:,(i+2)%3]]-V[T[:,i]]);np.add.at(n,key[T[:,i]],nz(fn)*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
    n=nz(n)[key]
    if nn is not None:n=nn
    c=T.ravel();kk=np.c_[c,np.round(u.reshape(-1,2)*16384)].astype(int);_,f,inv=np.unique(kk,axis=0,return_index=True,return_inverse=True);v=c[f];return dict(v=V[v],uv=u.reshape(-1,2)[f],n=n[v],src=src[v],T=inv.reshape(-1,3),wi=wi[v],ww=ww[v],id=v)
ids=HD['ids'];iv=-np.ones(len(BS['V']),int);iv[ids]=np.arange(len(ids));fr_=json.load(open('../n43/frown.json'));fi=np.array(fr_['i']);fd=np.array(fr_['d']).reshape(-1,3)*[1.35,1.2,1.25];ok=iv[fi]>=0;PF=PFA;VX=VB.copy();VX[of['head']:of['head']+len(PF)]+=PF
G=[('body',pk(VX,FB,UB,WIb,WWb,np.arange(NB)))]
rv,rf,rw,rww=P['rope'][:4];ru=Q['ROPEUV'];U=ru[rf].copy();
for i,f in enumerate(rf):
    for a,per in((0,None),(1,1.)):
        d=U[i,:,a]
        if a==1 and np.ptp(d)>.5:U[i,:,1]+=np.where(d<.5,1,0)
        if a==0 and np.ptp(d)>.5*60 or (a==0 and np.ptp(d)>1.2):U[i,:,0]+=np.where(d.max()-d>np.ptp(d)/2,60 if np.ptp(d)>8 else np.ptp(d)+4.2/20,0)
G.append(('rope',pk(rv,rf,U,rw,rww,np.full(len(rv),-1))))
# pouch and slingshot are the same models as for every hero, sized for his hand
nv,nn_,nu,nT=ar(N,'v','f4').reshape(-1,3).astype(float),ar(N,'nn','f4').reshape(-1,3).astype(float),ar(N,'uv','f4').reshape(-1,2).astype(float),ar(N,'T','u2').reshape(-1,3).astype(int);gr={g:(a,b_) for a,b_,g in N['grp']}
def sub(g):a,b_=gr[g];t=nT[a//3:(a+b_)//3];u,i=np.unique(t,return_inverse=True);assert (np.diff(u)==1).all();return nv[u],nn_[u],nu[u],i.reshape(-1,3),u[0]
sys.path.append('../n43');import bag as BG_
BG=BG_.hang(P['rope'][0],float((P['rope'][0][:,1].min()+P['rope'][0][:,1].max())/2),-74.);n_=len(BG['v']);G.append(('pouch',dict(v=BG['v'],uv=BG['uv'],n=BG['n'],src=np.full(n_,-1),T=BG['T'],wi=np.tile([IX['pouch_swing'],0,0,0],(n_,1)),ww=np.tile([1.,0,0,0],(n_,1)))));H['pouch_swing']=BG['H']
sv,sn,su,sT,s0=sub('sling');hl=Hn['hand_l'];R_=RH['l'];sv=(sv-hl)@R_.T*KH+H['hand_l'];G.append(('sling',dict(v=sv,uv=su,n=sn@R_.T,src=np.full(len(sv),-1),T=sT,wi=np.tile([IX['hand_l'],0,0,0],(len(sv),1)),ww=np.tile([1.,0,0,0],(len(sv),1)))))
# the hair is one sculpt with its own sheet. Above the ears it goes with the head, below it bends with three chains
hv,hn_,hu_,hi_=HM_['v'].astype(float),HM_['n'].astype(float),HM_['u'].astype(float),HM_['i'].astype(int)
from hairw import weights as hw_
hwi,hww=hw_(hv,hi_,CHN,IX);G.append(('hair',dict(v=hv,uv=np.c_[hu_[:,0],hu_[:,1]],n=hn_,src=np.full(len(hv),-1),T=hi_,wi=hwi,ww=hww)))
bv_,bn_,bu_,bi_=GR['bag'];WO=np.load('bagout/wool.npz');bi_=np.r_[bi_.astype(int),WO['i']+len(bv_)];BC_=np.r_[np.load('bagout/bag.npz')['col'],WO['col']];bv_,bn_,bu_=np.r_[bv_,WO['v']@GR['RB'].T+GR['BAGC']],np.r_[bn_,WO['n']@GR['RB'].T],np.r_[bu_,np.tile([.0008,.0008],(len(WO['v']),1))]      # creature with its sheet, wool in point colours on a white corner of that sheet
H['bag_root']=(GR['A1']+GR['A2'])/2;G.append(('cbag',dict(v=bv_,uv=np.c_[bu_[:,0],bu_[:,1]],n=bn_,src=np.full(len(bv_),-1),T=bi_.astype(int),wi=np.tile([IX['bag_root'],0,0,0],(len(bv_),1)),ww=np.tile([1.,0,0,0],(len(bv_),1)))))
off=np.cumsum([0]+[len(p['v']) for _,p in G]);gi={g:i for i,(g,_) in enumerate(G)};cat=lambda k:np.concatenate([p[k] for _,p in G]);T=np.concatenate([p['T']+o for (_,p),o in zip(G,off)]);grp=[];s=0
for g,p in G:grp.append([s,len(p['T'])*3,g]);s+=len(p['T'])*3
names_=D['names'];D['H']=[list(map(float,H[n])) for n in names_]
# joints in the words of the motion code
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
sl=N['K']['sl'];ns=dict(A=(R_@np.array(sl['A']).reshape(3,3)).ravel().tolist(),t=((np.array(sl['t'])-hl)@R_.T*KH+H['hand_l']).tolist(),roll=sl['roll'],tip=sc(sl['tip']),rest=sc(sl['rest']),pul=sc(sl['pul']),pin=sc(sl['pin']),eye=[-float(HD['CJ'][0]),float(HD['CJ'][1]-4.2),float(HD['CJ'][2])],pou=BG['mouth'].tolist())
if os.path.exists('numj.json'):ns['num']=json.load(open('numj.json'))
D['K']=dict(names=kk['names'],pa=kk['pa'],H=KH_.tolist(),spine=kk['spine'],neck=kk['neck'],A=A,flow=1,knee=70,heel=30,low=4,shr=6.5,hand=hd,sl=ns);D['K'].update(toe=[[11.6,-0.6],[10.6,-3.1],[2,-3.25],[11.3,0.2],[3.1,3.0]],ank=[28,50,26,10,10,62,16],speed=1.075,tempo=1.07,size=round(D['S']/149.6817,4))   # the same rhythm as Narda, and run, jump and slide cover the same ground at 1.30 m
D['FC']=FC;D['pou']=BG['pou'].tolist();D['bag']=dict(o=BG['o'].tolist())
sl0=N['sl'];D['sl']=dict(o=int(off[gi['sling']]),co=sc(sl0['co']),pu=sc(sl0['pu']),w=sl0['w'],n0=sl0['n0'],n1=sl0['n1']);D['pg']=[int(off[gi['pouch']]),int(off[gi['pouch']+1])]
D['rad']=N['rad'];D['skrest']=N['skrest']
# shapes: blink, brows, knees and elbows
ids=HD['ids'];iv=-np.ones(len(BS['V']),int);iv[ids]=np.arange(len(ids))+of['head'];d=HD['bl'].sum(0);i=np.where(np.abs(d).max(1)>.01)[0];D['blink']=dict(i=(i+of['head']).tolist(),d=np.round(d[i],3).ravel().tolist())
fr_=json.load(open('../n43/frown.json'));fi=np.array(fr_['i']);fd=np.array(fr_['d']).reshape(-1,3)*[1.35,1.2,1.25];ok=iv[fi]>=0;fh_=iv[fi][ok]-of['head'];fd[ok]*=.62;D['frown']=dict(i=iv[fi][ok].tolist(),d=np.round(fd[ok],3).ravel().tolist())
tg=np.array([str(t) for t in HD['tag']]);D['eyes']={q:dict(i=(np.where(tg=='ball'+q)[0]+of['head']).tolist(),c=(HD['CJ']*[1 if q=='l' else -1,1,1]).tolist()) for q in 'lr'};D['shape']={}
im_={'leg':(LMAP['leg'][0],LMAP['leg'][1])}
for q in 'lr':x=np.where(BS['VP']==pn.index('arm_'+q))[0];im_['arm_'+q]=(x,np.arange(len(x)))
for nm_ in('knee','elbow'):
    for q in 'lr':
        z=np.load('../n43/bend.npz')[f'{nm_}_{q}'];p='leg' if nm_=='knee' else 'arm_'+q;bi,nw=im_[p];M=MP[('calf_' if nm_=='knee' else 'lowerarm_')+q][2];dd=np.zeros((len(P[p][0]),3));ok=nw>=0;dd[nw[ok]]=z[bi[ok]]@M.T;i=np.where(np.abs(dd).max(1)>.01)[0];D['shape'][f'{nm_}_{q}']=dict(i=(i+of[p]).tolist(),d=np.round(dd[i],3).ravel().tolist())
part=np.empty(off[-1],object);part[:]='prop';part[:off[1]]=np.array(BODY)[VPb[G[0][1]['id']]];a=gi['hair'];part[off[a]:off[a+1]]='hair';part[off[gi['rope']]:off[gi['rope']+1]]='rope';D['part']=part.tolist()
D['nt']=int(NT);m_=SHN['cols'];fo=SHN['first'];nv_=(len(P['shorts'][0])-fo)//2;D['roll']=dict(p='shorts',i=[int(of['shorts']+fo+q*nv_+r_*m_+j) for q in range(2) for r_ in range(SHN['NL']+5,nv_//m_) for j in range(m_)]);D['hair']={c:[dict(p=list(map(float,p)),w=[1.,0,0,0]) for p in CHN[c]] for c in 'lbr'}
D['st']=dict(o=int(of['strap_b']),n=SG_['n'],m=SG_['m'],X=SG_['X'].round(4).tolist(),A1=GR['A1'].tolist(),A2=GR['A2'].tolist(),c=GR['BAGC'].tolist(),R=GR['RB'].ravel().tolist());D['cbc']=b64(BC_.astype('f4'));D['cb']=[int(off[gi['cbag']]),int(off[gi['cbag']+1])]
# rope ends lie on the shirt
# solid balls of the shorts for the hem, of the arms and the neck for the towel
col=[]
for q,s in(('l',1),('r',-1)):
    t0,c0=H['thigh_'+q],H['calf_'+q];lv=P['leg'][0]
    for t in np.linspace(.12,1.0,8):
        c=t0+(c0-t0)*t;sv_=P['shorts'][0];w=lv[(np.abs(lv[:,2]-c[2])<1.8)&(lv[:,0]*s>0)];r=np.linalg.norm((w-c)[:,:2],axis=1).mean() if len(w)>5 else 7.6;col.append(['thigh_'+q,*c.round(2).tolist(),round(float(min(r,8.)),2)])
    u,e=H['upperarm_'+q],H['lowerarm_'+q]
    for t in(0,.2,.4,.6,.85):c=u+(e-u)*t;w=P['arm_'+q][0][:len(np.where(BS['VP']==pn.index('arm_'+q))[0])];w=w[np.abs((w-c)@nz(e-u))<1.2];col.append(['upperarm_'+q,*c.round(2).tolist(),round(float(np.linalg.norm(w-c,axis=1).mean()) if len(w)>4 else 5.,2)])
D['col']=col
hz=[107,98,88,76,63];hull=[]
setrad(P['tank'][0][:NT],P['tank'][1][(P['tank'][1]<NT).all(1)])
for k in range(8):
    for z in hz:hull.append(on(np.array([k*np.pi/4]),np.array([float(z)]),.8)[0])
hull=np.array(hull);a_,b_=torsoW(hull,.0,1.);D['hull']=dict(p=hull.round(3).tolist(),wi=a_.tolist(),ww=b_.round(4).tolist())
D.update(n=int(off[-1]),nb=int(off[1]),v=b64(cat('v').astype('f4')),nn=b64(cat('n').astype('f4')),uv=b64(cat('uv').astype('f4')),src=b64(cat('src').astype('i4')),T=b64(T.astype('u2')),wi=b64(cat('wi').astype('u1')),ww=b64(cat('ww').astype('f4')),grp=grp);assert off[-1]<65536
json.dump(D,open('site/jopay.json','w'),default=float);print('points',D['n'],'triangles',len(T),[(g,n//3) for _,n,g in grp],os.path.getsize('site/jopay.json')//1024,'KB','height',cat('v')[:,2].max().round(1))
