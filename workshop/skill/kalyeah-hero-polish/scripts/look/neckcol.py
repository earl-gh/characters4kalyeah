"""The neck is a straight column that meets a gently falling shoulder at one small corner. Runs after kidtraps.py. The skin points slide onto that form, no point is added. python3 neckcol.py jum|ing IN.json OUT.json ORIGINAL.json : open edges that touch in the original become one point"""
import sys,json,numpy as np
from midl import load
from bk import samp
from kidtraps import sm,nz,enc
# A half width, yc/B middle and half depth, z0/z1 lower end of the work, zt/zu fade to the jaw, r size of the corner, s rise of the shoulder toward the neck for each cm
C=dict(jum=dict(A=5.35,yc=-.25,B=5.25,z0=121.8,z1=122.8,zt=128.6,zu=130.6,r=1.9,s=.13),ing=dict(A=5.6,yc=-.55,B=5.1,z0=119.6,z1=120.8,zt=127.,zu=129.2,r=1.6,s=.13))
def shut(orig,inv,skin,T):
    from collections import Counter
    from scipy.spatial import cKDTree
    J,v,*_=load(orig);t=T[skin[T].all(1)];ti=inv[t];C=Counter(tuple(sorted((a[i],a[(i+1)%3]))) for a in ti.tolist() for i in range(3) if a[i]!=a[(i+1)%3]);e=np.array([q for q,c in C.items() if c==1]);ids=np.unique(e)
    first=np.zeros(inv.max()+1,int);first[inv]=np.arange(len(inv));P=v[first[ids]];k=(P[:,2]>112)&(P[:,2]<130)&(P[:,1]>-6);ids,P=ids[k],P[k];par=np.arange(inv.max()+1);g=0
    for i,j in cKDTree(P).query_pairs(.3):
        a,b=ids[i],ids[j]
        while par[a]!=a:a=par[a]
        while par[b]!=b:b=par[b]
        if a!=b:par[b]=a;g+=1
    for i in range(len(par)):
        r=i
        while par[r]!=r:r=par[r]
        par[i]=r
    print('joined',g,'pairs of',len(ids),'open edge points');return np.unique(par[inv],return_inverse=True)[1].ravel()
def run(h,a,b,orig):
    c=C[h];J,v,nn,T,sr,p=load(a);skin=np.isin(p,['head','chest','side','gone']);P=np.concatenate([samp(v,T,p,q,9) for q in('chest',)]);P=P[P[:,2]<126]
    ys=np.arange(-5,7.1,.5);k=(abs(abs(P[:,0])-9)<.5);bz=np.array([P[k&(abs(P[:,1]-y)<.4),2].max() if (k&(abs(P[:,1]-y)<.4)).any() else np.nan for y in ys]);g=np.isfinite(bz);bz=np.interp(ys,ys[g],bz[g]);bz=np.convolve(np.pad(bz,1,mode='edge'),[.25,.5,.25],'valid')
    print(h,'shoulder at 9 cm',dict(zip(ys[::2],bz[::2].round(1))))
    def sd(X):
        x=np.sqrt(X[:,0]**2+.01);q=2.5;co=(((x/c['A'])**q+(np.abs(X[:,1]-c['yc'])/c['B'])**q)**(1/q)-1)*c['A'];he=(X[:,2]-np.interp(X[:,1],ys,bz)-c['s']*(9-x))*.95;m=np.maximum(c['r']-np.abs(co-he),0)/c['r'];return np.minimum(co,he)-m*m*c['r']/4
    def grad(X):
        e=1e-3;return np.stack([(sd(X+e*np.eye(3)[i])-sd(X-e*np.eye(3)[i]))/(2*e) for i in range(3)],1)
    x,y,z=np.abs(v[:,0]),v[:,1],v[:,2];d0=sd(v)
    W=skin*sm((z-c['z0'])/(c['z1']-c['z0']))*(1-sm((z-c['zt'])/(c['zu']-c['zt'])))*sm((y+3.6)/2.2)*(1-sm((y-3.2)/3.2))*(1-sm((x-7.6)/1.8))*(np.abs(d0)<2.8)
    U,inv=np.unique(np.round(v,3),axis=0,return_inverse=True);inv=inv.ravel();inv=shut(orig,inv,skin,T);n=inv.max()+1;w=np.zeros(n);W=np.maximum(W,0);np.maximum.at(w,inv,W);cn=np.bincount(inv,minlength=n);X=np.stack([np.bincount(inv,v[:,i],n)/np.maximum(cn,1) for i in range(3)],1);O=X.copy();on=np.where(w>0)[0]
    t=T[skin[T].all(1)];ti=inv[t];E=np.unique(np.sort(np.concatenate([ti[:,[0,1]],ti[:,[1,2]],ti[:,[2,0]]]),1),axis=0);E=E[E[:,0]!=E[:,1]]
    Y=X.copy()
    def pro():
        for _ in range(4):d=sd(Y[on]);G=grad(Y[on]);Y[on]-=(d/np.maximum((G**2).sum(1),.2))[:,None]*G*.8
    pro()
    for _ in range(6):      # spread the points evenly, then back on the form
        Q=O+(Y-O)*w[:,None];s=np.zeros((n,3));m=np.zeros(n)
        for i,j in((0,1),(1,0)):np.add.at(s,E[:,i],Q[E[:,j]]);np.add.at(m,E[:,i],1)
        Y[on]+=(.35*(m[on]>0))[:,None]*(s[on]/np.maximum(m[on],1)[:,None]-Y[on]);pro()
    N=O+(Y-O)*w[:,None];V=v.copy();V[skin]=N[inv][skin]
    def nor(X):
        o=np.zeros((n,3));f=nz(np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]))
        for i in range(3):e1,e2=nz(X[t[:,(i+1)%3]]-X[t[:,i]]),nz(X[t[:,(i+2)%3]]-X[t[:,i]]);np.add.at(o,inv[t[:,i]],f*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
        return nz(o)[inv]
    A_,B_=nor(v),nor(V);k=skin&(np.abs(B_-A_).max(1)>1e-4);nn[k]=nz(nn[k]+(B_-A_)[k]);m_=np.stack([np.bincount(inv[skin],nn[skin,i],n) for i in range(3)],1);z_=skin&(W>0)|skin&(np.bincount(inv,W,n)[inv]>0);nn[z_]=nz(m_)[inv][z_];J['v']=enc(V);J['nn']=enc(nn);json.dump(J,open(b,'w'),separators=(',',':'))
    f=lambda X:np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);a1,a0=f(V),f(v);print(h,'points',len(on),'moved up to',np.linalg.norm(V-v,axis=1).max().round(2),'turned',int(((a1*a0).sum(1)<0).sum()),'smallest face ratio',(np.linalg.norm(a1,axis=1)/np.maximum(np.linalg.norm(a0,axis=1),1e-6)).min().round(2))
if __name__=='__main__':run(*sys.argv[1:5])
