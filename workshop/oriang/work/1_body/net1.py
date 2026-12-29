"""The game net of Oriang: her own quad rows (closed rings at eyes, mouth, neck, joints) laid on the locked gray shape.
Vertex and face order stay, so UV and weights stay. Writes net.npz"""
import numpy as np,trimesh
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from collections import Counter
from sculpt_locked import SU,SD,up,dn,ML,MU,MD,EC,ER,PI,sm,O,neck
from bodyg_locked import body,onto,limb,leg,sy,SH,EL,HA,S1
from head1 import V as HV,W as HW            # old head and its first warp to the drawn side view, eye centre = 0
H=np.load('head.npz',allow_pickle=True);HF=H['F'];tag=H['tag'].astype(str);B=np.load('body.npz',allow_pickle=True);nm=[str(p) for p in B['parts']]
S=np.load('head_locked.npz');SVt,STt,ns=S['V'],S['T'],int(S['n'])
def rowsof(k):
    E={}
    for f in HF:
        g=[a for a in f if a>=0]
        for a,b in zip(g,g[1:]+g[:1]):E.setdefault(a,set()).add(b);E.setdefault(b,set()).add(a)
    i=np.where(tag==k)[0];d={a:0 for a in i if any(tag[b]!=k and not tag[b].startswith('ball') for b in E[a])};fr=list(d);pa={}
    while fr:
        nx=[]
        for a in fr:
            for b in E[a]:
                if tag[b]==k and b not in d:d[b]=d[a]+1;nx.append(b)
        fr=nx
    return d,E
# front of the sculpt as a depth map
fv=SVt[:ns];ft=STt[(STt<ns).all(1)];fn=np.zeros_like(fv);c=np.cross(fv[ft[:,1]]-fv[ft[:,0]],fv[ft[:,2]]-fv[ft[:,0]]);[np.add.at(fn,ft[:,a],c) for a in range(3)];fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-9
sg=-np.sign(fn[np.argmin(fv[:,1]),1]);fn*=sg;fm=(fn[:,1]<-.05)&(fv[:,1]<6);DT=cKDTree(fv[fm][:,[0,2]]);DY=fv[fm][:,1]
def depth(x,z):d,i=DT.query(np.c_[x,z],k=5);w=1/(d+.02);return (DY[i]*w).sum(1)/w.sum(1)
T=HW.copy();fix=np.zeros(len(T),bool);LP=[];LQ=[]
for q,s in(('l',1),('r',-1)):
    d,E=rowsof('eye'+q);i=np.array(list(d));r=np.array([d[a] for a in i]);p=HV[i]*[s,1,1];c0,c1=p[r==3][:,0].min(),p[r==3][:,0].max();R3=i[r==3];p3=HV[R3]*[s,1,1]
    ca,cb=p3[p3[:,0].argmin()],p3[p3[:,0].argmax()];mid=ca[2]+(cb[2]-ca[2])*(p3[:,0]-ca[0])/(cb[0]-ca[0]);X=2.75+(p3[:,0]-c0)/(c1-c0)*5.65;Z=np.where(p3[:,2]>mid,up(X),dn(X));e3=np.c_[X,Z];t3=cKDTree(p3[:,[0,2]])
    # the old line of the lid, sampled along itself, carries each row to the new line
    cn=np.array([5.6,-.62]);co=p3[:,[0,2]].mean(0)
    for a,ro,pp in zip(i,r,p):
        dd,j=t3.query(pp[[0,2]],k=3);w=1/(dd+.05)**2;w/=w.sum();sh=((e3-p3[:,[0,2]])[j]*w[:,None]).sum(0);xz=pp[[0,2]]+sh
        if ro==4:xz=e3[j[0]]+(cn-e3[j[0]])*.035
        y=depth([xz[0]*s],[xz[1]])[0]
        if ro==3:     # the edge of the lid: on the skin just outside the opening
            o=e3[j[0]]+(e3[j[0]]-cn)/np.linalg.norm(e3[j[0]]-cn)*.10;y=depth([o[0]*s],[o[1]])[0];xz=o
        if ro==4:y=EC[1]-np.sqrt(ER**2-(xz[0]-EC[0])**2-(xz[1]-EC[2])**2)+.02
        T[a]=[xz[0]*s,y,xz[1]];fix[a]=1
        if ro<=1:LP.append(HV[a]);LQ.append(T[a])
    b=np.where(tag=='ball'+q)[0];CJ=(H['CJ']-O)*[1,1,1];u=HV[b]*[s,1,1]-[CJ[0],CJ[1],CJ[2]];u/=np.linalg.norm(u,axis=1)[:,None];T[b]=(EC+u*(ER-.03))*[s,1,1];fix[b]=1
d,E=rowsof('mouth');i=np.array(list(d));r=np.array([d[a] for a in i]);R3=i[r==3];p3=HV[R3];xm=np.abs(p3[:,0]).max()
import networkx as nx
G=nx.Graph();[G.add_edge(a,b) for a in i for b in E[a] if tag[b]=='mouth' and d[a]==d[b]]
ring={k:[] for k in range(5)}
par={}
for a in i:           # each point knows its column: the way inwards to row 3 (or outwards from row 4)
    b=a
    while d[b]<3:b=min((x for x in E[b] if tag[x]=='mouth' and d[x]==d[b]+1),key=lambda x:np.linalg.norm(HV[x]-HV[b]))
    while d[b]>3:b=min((x for x in E[b] if tag[x]=='mouth' and d[x]==d[b]-1),key=lambda x:np.linalg.norm(HV[x]-HV[b]))
    par[a]=b
g3=nx.Graph();[g3.add_edge(a,b) for a in R3 for b in E[a] if b in set(R3)];cyc=list(nx.cycle_basis(g3)[0]);n=len(cyc);iL=max(range(n),key=lambda k:HV[cyc[k]][0]);cyc=cyc[iL:]+cyc[:iL];iR=min(range(n),key=lambda k:HV[cyc[k]][0]);A1,A2=cyc[1:iR],cyc[iR+1:];upper=set(A1 if np.mean(HV[A1][:,2])>np.mean(HV[A2][:,2]) else A2)
for a in i:
    b=par[a];x=HV[b][0]/xm;corner=abs(x)>.985;X=4.0*np.sign(x)*min(abs(x),1);ax=abs(X);l=float(ML(ax));U=b in upper;e=float(MU(min(ax,3.85)) if U else MD(min(ax,3.85)));k=d[a];sgn=1 if U else -1
    if corner:xz=np.array([X+np.sign(X)*(.05+.32*(3-k) if k<3 else 0),l+.02*(3-k)]);
    else:xz=np.array([X*(1+.035*max(2-k,0)),{4:l+(.06 if U else -.10),3:l+(-.045 if U else -.02),2:l+(e-l)*(.52 if U else .30),1:e,0:e+sgn*(.62 if U else .55)}[k]])
    y=depth([xz[0]],[xz[1]])[0]+(.55*min(1,(1.02-abs(x))*5) if k==4 else 0)-(.10 if (k==3 and not U and not corner) else 0);T[a]=[xz[0],y,xz[1]];fix[a]=1
    if k<=1:LP.append(HV[a]);LQ.append(T[a])
# the rest of the head follows eyes and mouth, keeps the drawn middle line, then lies down on the sculpt
free=~fix;a0=np.array([339,337,333,331,319,317,311,705,307,306,25,514,69,61,56,64,122,235,239,124,138,136]);ear=(np.abs(HW[:,0])>9.6)&(HW[:,2]<1.9)&(HW[:,2]>-7.6)&(HW[:,1]>7.4)&(HW[:,1]<16)
ew=HW.copy();s_=np.sign(ew[:,0]);q=np.abs(ew[:,0]);q=np.where(q>10.6,10.6+(q-10.6)*.76,q);ew[:,0]=s_*(q-.1);ew[:,1]+=.25;ew[:,2]-=.75;ew[:,2]=np.where(ew[:,2]<-3,-3+(ew[:,2]+3)*1.08,ew[:,2])
LP=np.r_[np.array(LP),HV[a0],HV[ear][::3]];LQ=np.r_[np.array(LQ),HW[a0],ew[ear][::3]];_,u=np.unique(LP.round(4),axis=0,return_index=True)
f=RBFInterpolator(LP[u],(LQ-LP)[u],kernel='linear',smoothing=.02);T[free]=(HV+f(HV))[free];T[ear]=ew[ear]
skin=(SVt[:ns],ft);et=STt[(STt>=ns).any(1)];ue,ie=np.unique(et,return_inverse=True);earm=(SVt[ue],ie.reshape(-1,3))
def nb(F,n):
    import scipy.sparse as sp
    e=np.concatenate([np.c_[F[:,k],F[:,(k+1)%4]] for k in range(4)]);e=e[(e>=0).all(1)];t=F[F[:,3]<0];e=np.r_[e,t[:,[2,0]]];A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();A=((A+A.T)>0).astype(float);return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def surf(v,t):
    n=np.zeros_like(v);c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);[np.add.at(n,t[:,a],c) for a in range(3)];n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;return cKDTree(v),v,n
def lay(P,m,S_):
    """to the nearest place of the dense skin: on the soft plane through the nearest points"""
    kd,v,n=S_;d,i=kd.query(P[m],k=4);w=1/(d+.03)**2;w/=w.sum(1)[:,None];c=(v[i]*w[...,None]).sum(1);nn=n[i]*np.sign((n[i]*n[i[:,:1]]).sum(2))[...,None];nn=(nn*w[...,None]).sum(1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;o=P.copy();o[m]=P[m]-((P[m]-c)*nn).sum(1)[:,None]*nn;far=d[:,0]>.6;o[np.where(m)[0][far]]=c[far];return o
if __name__=='__main__':
    V=B['V'].copy();VP=B['VP'];FB=B['F'];nH=len(T);assert (nm[0]=='head') and (VP==0).sum()==nH
    V[:nH]=T+O
    # scalp: from its rim upwards on the skull of the sculpt
    # one skin: points that lie together count as one
    from bodyg_locked import neck as _n
    _,inv=np.unique(np.round(B['V'],2),axis=0,return_inverse=True);inv=inv.ravel();n=inv.max()+1;rep=np.zeros(n,int);rep[inv[::-1]]=np.arange(len(V))[::-1];cnt=np.bincount(inv)
    # near doubles between parts are one point too
    t=cKDTree(B['V']);pr=t.query_pairs(.06);same=[(a,b) for a,b in pr if VP[a]!=VP[b]]
    par_=np.arange(len(V))
    def fd(a):
        while par_[a]!=a:a=par_[a]
        return a
    for a,b in same:
        a,b=fd(a),fd(b)
        if a!=b:par_[max(a,b)]=min(a,b)
    root=np.array([fd(a) for a in range(len(V))]);print('shared points between parts',len(same))
    F1=np.where(FB>=0,root[FB],-1);A=nb(F1,len(V));used=np.zeros(len(V),bool);used[np.unique(F1[F1>=0])]=1
    isH=VP==0;sc=VP==nm.index('scalp');te=VP==nm.index('teeth');bod=used&~isH&~te&~sc
    fixv=np.zeros(len(V),bool);fixv[:nH]=fix;earv=np.zeros(len(V),bool);earv[:nH]=ear
    # head
    hm=used&(isH|sc)&~fixv&~earv
    P=V-O;skin=surf(*skin);earm=surf(*earm)
    if True:
        p=P[sc];c=np.array([0,9.4,2.]);p[:,1]=(p[:,1]-p[:,1].min())/np.ptp(p[:,1])*21.4-1.6;P[sc&used]=p[used[sc]]
    for it in range(14):
        Q=A@P;no=(np.abs(P[:,0])<2.5)&(P[:,2]<-2.4)&(P[:,2]>-6.6)&(P[:,1]<0);P[hm]+=(.55*np.where(no,.3,1.)[:,None]*(Q-P))[hm];P=lay(P,hm,skin)
    for it in range(4):
        Q=A@P;w=np.exp(-((P[:,1]-5.6)/2.2)**2-((P[:,2]+13.6)/1.5)**2)*(np.abs(P[:,0])<5.5)*hm;P=P+.5*w[:,None]*(Q-P)
    for it in range(3):
        Q=A@P;P[earv]+=.12*(Q-P)[earv];P=lay(P,earv,earm)
    V=P+O
    # body: arms and legs keep hands and feet, trunk goes to the new form
    x=sy(V);d_=HA-EL;ka=(x-EL)@d_/(d_@d_);w=np.ones(len(V));arm=np.isin(VP,[nm.index('arm_l'),nm.index('arm_r')]);w[arm]=(1-sm((ka-.45)/.5))[arm];lg=VP==nm.index('leg');w[lg]=sm((V[:,2]-10)/11)[lg];w[~bod]=0
    for it in range(10):
        Q=A@V;V=V+(.45*w)[:,None]*(Q-V);V=onto(V,w,body,2)
    V=V[root]
    np.savez('net.npz',V=V,F=FB,F1=F1,UV=B['UV'],FP=B['FP'],VP=VP,parts=B['parts'],root=root,fix=fixv,ear=earv)
    from mj import out
    f=F1[np.isin(B['FP'],[0,1])];out('n1.json',V,f,np.tile([.6,.56,.52],(len(V),1)));print(len(f),'faces head')

    k=np.isin(B['FP'],[nm.index(q) for q in('chest','arm_l','arm_r')]);z=V[F1[k][:,0]][:,2];f=F1[k]
    # only for the eye of the maker: shoulder region over a plain vest line, never sent
