"""bends the new net on her own skeleton. Numbers on the skin, pictures dressed in the plain shirt and shorts"""
import numpy as np,sys
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from mj import out
N=np.load('net.npz');D=np.load('w1.npz' if '-w1' in sys.argv else 'w0.npz');V=N['V'];F1=N['F1'];W=D['W'];nm=[str(x) for x in D['names']];H=D['H'].astype(float);pa=D['pa'];ix={k:i for i,k in enumerate(nm)};VP=N['VP'];pn=[str(p) for p in N['parts']]
T=np.r_[F1[:,:3],F1[F1[:,3]>=0][:,[0,2,3]]];nz=lambda v:v/np.linalg.norm(v)
def fk(R):
    G=[None]*len(nm);P=np.zeros((len(nm),3))
    for i in range(len(nm)):
        q=pa[i];r=R.get(nm[i],Ro.identity())
        if q<0:G[i]=r;P[i]=H[i]
        else:P[i]=P[q]+G[q].apply(H[i]-H[q]);G[i]=G[q]*r
    return np.array([g.as_matrix() for g in G]),P
def skin(V,W,R):
    G,P=fk(R);o=np.zeros_like(V)
    for i in np.where(W.max(0)>1e-4)[0]:o+=W[:,i:i+1]*((V-H[i])@G[i].T+P[i])
    return o
rot=lambda ax,a:Ro.from_rotvec(nz(np.asarray(ax,float))*np.radians(a));j=lambda k:H[ix[k]];f=np.array([0,-1.,0])
def bend(a,b,ang,to):d=j(b)-j(a);return rot(np.cross(d,to),ang)
def pose(k):
    R={}
    for q,s in(('l',1),('r',-1)):
        U,L,HA=['%s_%s'%(b,q) for b in('upperarm','lowerarm','hand')];d=nz(j(L)-j(U));e=nz(j(HA)-j(L))
        if k=='arms up':R['clavicle_'+q]=rot([0,-s,0],28);R[U]=rot([0,-s,0],82)
        if k=='arms front':R['clavicle_'+q]=rot(np.cross(d,f),10);R[U]=rot(np.cross(d,f),75)
        if k=='elbows 100':R[L]=rot(np.cross(d,f),100)
        if k=='elbows 130':R[L]=rot(np.cross(d,f),130)
        if k=='twist 80':
            R[HA]=rot(e,80*s)
            for t in('01','02'):
                n='lowerarm_twist_%s_%s'%(t,q);R[n]=rot(e,80*s*np.clip((j(n)-j(L))@e/np.linalg.norm(j(HA)-j(L)),0,1))
        if k=='fist':
            for g in('index','middle','ring','pinky'):
                a,b,c=[j('%s_0%d_%s'%(g,n,q)) for n in(1,2,3)];palm=np.cross(j('index_01_'+q)-j(HA),j('pinky_01_'+q)-j(HA))*s
                ax=np.cross(b-a,palm);sg=-1
                for n,an in((1,80),(2,95),(3,55)):R['%s_0%d_%s'%(g,n,q)]=rot(ax*sg,an)
        if k=='squat':
            t=nz(j('calf_'+q)-j('thigh_'+q));c=nz(j('foot_'+q)-j('calf_'+q));R['thigh_'+q]=rot(np.cross(t,f),95);R['calf_'+q]=rot(np.cross(c,-f),110);R['foot_'+q]=rot([1,0,0],15)
    if k=='head turn':R['neck_01']=rot([0,0,1],20);R['neck_02']=rot([0,0,1],20);R['head']=rot([0,0,1],25)
    return R
def vol(V,T):return (V[T[:,0]]*np.cross(V[T[:,1]],V[T[:,2]])).sum()/6
def width(o,a,b,c,s0):       # thickness of the ring next to the joint against rest
    r=[]
    for X in(V,o):pass
    return r
G=np.load('gray_locked.npz');K=G['K'];cl=np.abs(K[:,0]-.62)>.02;t=G['T'];t=t[cl[t].all(1)];u,iv=np.unique(t,return_inverse=True);iv=iv.reshape(-1,3);C=G['V'][u]
bodyv=np.where(np.isin(VP,[pn.index(k) for k in('arm_l','arm_r','chest','hips','leg')])&(np.bincount(F1[F1>=0],minlength=len(V))>0))[0]
dd,ii=cKDTree(V[bodyv]).query(C,k=8);w=1/(dd+.3)**2;w/=w.sum(1)[:,None];CW=np.einsum('nk,nkb->nb',w,W[bodyv][ii])
te=trimesh_smooth=None
import scipy.sparse as sp
_e=np.r_[iv[:,[0,1]],iv[:,[1,2]],iv[:,[2,0]]];_A=sp.coo_matrix((np.ones(len(_e)),(_e[:,0],_e[:,1])),(len(C),len(C))).tocsr();_A=((_A+_A.T)>0).astype(float);_A=sp.diags(1/np.asarray(_A.sum(1)).ravel())@_A;_u=np.where(CW.max(0)>1e-3)[0];_w=CW[:,_u]
for _ in range(45):_w=_A@_w
CW=np.zeros_like(CW);CW[:,_u]=_w/_w.sum(1)[:,None]
if __name__=='__main__':
    fn0=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);A0=np.linalg.norm(fn0,axis=1);e=np.concatenate([F1[:,[k,(k+1)%4]] for k in range(4)]);e=e[(e>=0).all(1)];L0=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1);ok=L0>.12
    hid=np.isin(N['FP'],[pn.index('hips'),pn.index('teeth')]);x=np.abs(V)*[1,0,0]+V*[0,1,1];SH,EL=j('upperarm_l'),j('lowerarm_l');U=nz(EL-SH);hv=(np.isin(VP,[pn.index('arm_l'),pn.index('arm_r')])&((x-SH)@U<8))|((VP==pn.index('leg'))&(V[:,2]>52));fv=F1[~hid];fv=fv[~np.array([hv[g[g>=0]].all() for g in fv])]
    for k in('arms up','arms front','elbows 100','elbows 130','twist 80','fist','squat','head turn'):
        R=pose(k);o=skin(V,W,R);L=np.linalg.norm(o[e[:,0]]-o[e[:,1]],axis=1)/np.maximum(L0,1e-6);m=ok;w_=np.argsort(-L*m)[:1];q=np.where(m,L,1)
        print('%-11s volume %.3f  longest edge x%.2f at %s  over x1.8: %d  under x0.3: %d'%(k,vol(o,T)/vol(V,T),q.max(),V[e[w_[0],0]].round(0).tolist(),(q>1.8).sum(),(q<.3).sum()))
        c=skin(C,CW,R);out('p_%s.json'%k.replace(' ','_'),np.r_[o,c],np.r_[fv,np.c_[iv+len(V),-np.ones(len(iv),int)]],np.r_[np.tile([.62,.58,.54],(len(o),1)),np.tile([.42,.43,.46],(len(c),1))])
