"""head of Paeng, last step before the assembly: eyeballs, closed lids, brows of aiming, his own UV charts, the cap of stubble as its own part"""
import numpy as np,json,pickle,collections,sys
from geo_ import *
import scipy.sparse as sp
from scipy.interpolate import RBFInterpolator
D=pickle.load(open('b2.pkl','rb'));HX=D['HX'];Z=np.load('h2.npz',allow_pickle=True);CJ,RJ=Z['CJ'],float(Z['RJ']);IXX=6.42
V,F,W,lab=HX['V'].copy(),HX['F'].copy(),HX['W'].copy(),HX['lab'].astype(object);m=HX['m'];m=np.asarray(m)
hi=int(np.argmax([W[V[:,2]>160].mean(0)]))
# the face goes with the head only, else mouth and chin slide against the eyes
k=np.maximum(sm((-V[:,1]-5.0)/3.)*sm((V[:,2]-131.2)/2.),(np.array([l in('tooth','gum','tongue','cave','lipin') for l in lab])*1.));o=np.zeros(W.shape[1]);o[hi]=1;W=W*(1-k[:,None])+o*k[:,None]
# ---- eyeballs: rings round the direction of the iris
NR,NS_=15,32;ang=np.r_[np.linspace(0,42,9)[1:],np.linspace(42,118,8)[1:]];lab=list(lab);balls={}
for q,s in(('l',1),('r',-1)):
    c=CJ*[s,1,1];g=np.array([(IXX-CJ[0])*s,0,0]);g[1]=-np.sqrt(RJ**2-g[0]**2);g=nz(g);a=nz(np.cross([0,0,1],g));b=np.cross(g,a);n0=len(V);P=[c+g*RJ];f=[]
    for t in np.radians(ang):P+=[c+RJ*(g*np.cos(t)+np.sin(t)*(a*np.cos(p)+b*np.sin(p))) for p in np.arange(NS_)*2*np.pi/NS_]
    for j in range(NS_):f.append([0,1+j,1+(j+1)%NS_,-1])
    for r in range(len(ang)-1):f+=[[1+r*NS_+j,1+(r+1)*NS_+j,1+(r+1)*NS_+(j+1)%NS_,1+r*NS_+(j+1)%NS_] for j in range(NS_)]
    P,f=np.array(P),np.array(f);n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])
    if (n*(P[f[:,:3]].mean(1)-c)).sum()<0:f=np.array([[x for x in g_[::-1] if x>=0]+[-1]*int((g_<0).sum()) for g_ in f])
    V=np.r_[V,P];F=np.r_[F,np.where(f>=0,f+n0,-1)];W=np.r_[W,np.tile(o,(len(P),1))];lab+=['ball'+q]*len(P);balls[q]=np.arange(n0,len(V))
lab=np.array([str(l) for l in lab]);G=nbr(F,len(V));n=len(V)
# ---- closed lids: every column of the upper lid goes down on the line of the lower one
BL=np.zeros((n,3));lidrows={}
for q,s in(('l',1),('r',-1)):
    R=m[Z['er_'+q]];o_=int(Z['eo_'+q]);nc=R.shape[1];c=CJ*[s,1,1];rim=R[6];P=V[rim]*[s,1,1];isup=np.arange(nc)<o_;lidrows[q]=R
    lo=P[np.r_[np.arange(o_,nc),0]][:,[0,2]];lo=lo[np.argsort(lo[:,0])];up=P[np.arange(0,o_+1)][:,[0,2]];up=up[np.argsort(up[:,0])];zl=lambda x:np.interp(x,lo[:,0],lo[:,1]);zu=lambda x:np.interp(x,up[:,0],up[:,1])
    tz=np.array([zl(x)+.12*(zu(x)-zl(x)) for x in P[:,0]]);tz=np.where(isup,tz-.05,tz);tz[[0,o_]]=P[[0,o_],2]      # the upper lid travels most of the way
    ts=np.array([0,.07,.22,.45,.70,.88,1,1,1])
    for r in range(1,9):
        i=R[r];p=V[i]*[s,1,1];dz=(tz-P[:,2])*ts[r];p2=p+np.c_[0*dz,0*dz,dz];RR={6:RJ+.34,7:RJ+.05,8:RJ-.12}.get(r);u=np.hypot(p2[:,0]-CJ[0],p2[:,2]-CJ[2])
        if RR:
            y0=CJ[1]-np.sqrt(np.maximum(RR**2-np.hypot(p[:,0]-CJ[0],p[:,2]-CJ[2])**2,1));y1=CJ[1]-np.sqrt(np.maximum(RR**2-u**2,1));p2[:,1]=p[:,1]+(y1-y0)
        else:
            y0=CJ[1]-np.sqrt(np.maximum((RJ+.4)**2-np.hypot(p[:,0]-CJ[0],p[:,2]-CJ[2])**2,1));y1=CJ[1]-np.sqrt(np.maximum((RJ+.4)**2-u**2,1));p2[:,1]=np.minimum(p[:,1]+(y1-y0)*ts[r],np.where(u<RJ-.2,CJ[1]-np.sqrt(np.maximum((RJ+.36)**2-u**2,0)),99))
        BL[i]=(p2-p)*[s,1,1]
    ring=np.unique(R[1:6]);mk=np.zeros(n,bool);mk[ring]=True
    for _ in range(4):BL=np.where(mk[:,None],.5*BL+.5*(G@BL),BL)
    # never inside the ball, not on the way either
    for t in(.5,1.):
        X=V+BL*t;d=X-c;l=np.linalg.norm(d,axis=1);bad=mk&(l<RJ+.30);BL[bad]+=(d*((RJ+.30)/l-1)[:,None])[bad]/t
print('lids move most',np.linalg.norm(BL,axis=1).max().round(2))
# ---- brows of aiming: the shape of hero 1, sized by the distance of the eyes
f1=json.load(open('../n43/frown.json'));B1=np.load('../n43/base.npz');p1=B1['V'][f1['i']];d1=np.array(f1['d']).reshape(-1,3);k=IXX/4.05;q1=np.c_[p1[:,0]*k,(p1[:,2]-133.12)*k*.92+CJ[2]];_,u=np.unique(np.round(q1,3),axis=0,return_index=True)
fI=RBFInterpolator(q1[u],d1[u]*[1.15,1.0,1.05],kernel='linear',neighbors=12,smoothing=.05);from scipy.spatial import cKDTree
xz=V[:,[0,2]];dd,_=cKDTree(q1[u]).query(xz);FR=fI(xz)*sm((1.3-dd)/1.0)[:,None]*(V[:,1]<-6)[:,None];nob=np.char.startswith(lab,'ball')|np.isin(lab,['tooth','gum','tongue','cave','lipin','lip','lip0']);FR[nob]=0
for q in 'lr':
    for r,g in((8,0),(7,0),(6,0),(5,.1),(4,.35),(3,.7)):FR[lidrows[q][r]]*=g
for _ in range(3):FR=np.where((~nob)[:,None],.5*FR+.5*(G@FR),0)
for q in 'lr':FR[lidrows[q][6:]]=0
print('frown most',np.abs(FR).max(0).round(2),(np.abs(FR).max(1)>.01).sum())
# ---- parts of the picture: face, cap with ears, loose pieces
c=np.array([V[f[f>=0]].mean(0) for f in F]);fl=np.array([[l for l in lab[f[f>=0]]] for f in F],object)
loose=np.array([any(x in('tooth','gum','tongue','cave','ballL') or x.startswith('ball') for x in l) or all(x=='lipin' for x in l) for l in fl])
hl=lambda x:159.4-.0*x      # stubble begins on the forehead, the cut lies in the plain skin in front of it
cap=~loose&((c[:,1]>-3.2+.0*c[:,2])|(c[:,2]>158.2+np.minimum(0,0*c[:,0])))
A=sp.lil_matrix
def largest(mask):      # only one piece each
    i=np.where(mask)[0];e=collections.defaultdict(list)
    for a in i:
        f=[v for v in F[a] if v>=0]
        for x,y in zip(f,f[1:]+f[:1]):e[(min(x,y),max(x,y))].append(a)
    r=[p for p in e.values() if len(p)==2];r=np.array(r);g=sp.coo_matrix((np.ones(len(r)),(r[:,0],r[:,1])),(len(F),)*2);from scipy.sparse.csgraph import connected_components as cc
    l=cc(g,directed=False)[1];b=np.bincount(l[i]).argmax();return mask&(l==b),mask&(l!=b)
cap,x=largest(cap);face=~loose&~cap;face,y=largest(face);cap|=y;print('faces: face',face.sum(),'cap',cap.sum(),'loose',loose.sum(),'moved',x.sum(),y.sum())
ears=cap&(np.abs(c[:,0])>12.1)&(c[:,1]>-1.6)&(c[:,1]<9.2)&(c[:,2]>139.7)&(c[:,2]<153.4)
np.savez('hk0.npz',V=V,F=F,face=face,cap=cap,loose=loose,ears=ears)
np.savez('head.npz',V=V,F=F,W=W,lab=lab,BL=BL,FR=FR,face=face,cap=cap,loose=loose,CJ=CJ,RJ=RJ,balll=balls['l'],ballr=balls['r'],rl=lidrows['l'],rr=lidrows['r'],ol=int(Z['eo_l']),or_=int(Z['eo_r']))
if __name__=='__main__':
    from vj import vj
    col=np.tile([.80,.58,.43],(n,1))
    for a,b in(('lip',(.66,.36,.32)),('cave',(.3,.08,.07)),('tooth',(.93,.89,.78)),('gum',(.62,.27,.26)),('tongue',(.62,.24,.23)),('ball',(.93,.92,.9))):col[np.char.startswith(lab,a)]=b
    for q,s in(('l',1),('r',-1)):b=balls[q];g=V[b[0]];col[b[np.linalg.norm(V[b]-g,axis=1)<1.65]]=(.25,.15,.08)
    vj('k0.json',V,F,col);vj('k1.json',V+BL,F,col);vj('k2.json',V+FR+BL*.0,F,col)
    B5=BL*.5;vj('k3.json',V+B5,F,col)
