"""the hair as a net of quads that follows the locks. The sculpt (ha_hi) gives the form, the net is laid on it: rows run with the grooves, then every point goes back onto the sculpt.
python3 hairnet.py ha [quads]  writes ha_lo.pkl (cut to triangles once, for the bake) and ha_q.npz (the quads)"""
import sys,pickle,time,numpy as np,trimesh,scipy.sparse as sp,scipy.sparse.csgraph,pynanoinstantmeshes as im
from scipy.spatial import cKDTree
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def adj(F,n):
    e=np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]);A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def net(O,quads=12000,crease=0.,smooth=2):
    V,T=pickle.load(open(O+'_hi.pkl','rb'));t0=time.time()
    # thin locks are narrower than a row of faces: they are thick while the net is laid, then go back to their own size
    hi=trimesh.Trimesh(V,T,process=False);n=np.array(hi.vertex_normals);e=hi.edges_unique;A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(V),)*2).tocsr();A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    d,i=cKDTree(np.c_[V,n*.8]).query(np.c_[V,-n*.8]);th=np.linalg.norm(V-V[i],axis=1);opp=(n*n[i]).sum(1)<-.2;inner=((V[i]-V)*n).sum(1)<0;fat=np.where(opp&inner,np.clip((1.7-th)*.55,0,.75),0)
    for _ in range(25):fat=.5*fat+.5*(A@fat);n=nz(n+.6*(A@n))
    Vf=V+n*fat[:,None];nf=np.array(trimesh.Trimesh(Vf,T,process=False).vertex_normals);print('thickened',(fat>.05).mean().round(2))
    q,f=im.remesh(Vf.astype(np.float32),T.astype(np.uint32),vertex_count=quads,rosy=4,posy=4,creaseAngle=crease,extrinsic=True,smooth_iter=smooth,deterministic=True)
    q=np.array(q,float);f=np.array(f,int);T3=np.r_[f[:,:3],f[:,[0,2,3]]];d,i=cKDTree(np.c_[Vf,nf*.7]).query(np.c_[q,nz(vn(q,T3))*.7],k=4);w=1/(d+.02);w/=w.sum(1)[:,None];q=q-((n*fat[:,None])[i]*w[...,None]).sum(1)
    q=np.array(q,float);f=np.array(f,int);print('net',q.shape,f.shape,'%.0f s'%(time.time()-t0));return V,T,q,f
def vn(q,T):
    c=np.cross(q[T[:,1]]-q[T[:,0]],q[T[:,2]]-q[T[:,0]]);n=np.zeros_like(q);[np.add.at(n,T[:,k],c) for k in range(3)];return n
def whole(q,f):
    """one closed net: loose crumbs away, faces that hang on a border edge with three faces away, holes closed with quads round a middle point"""
    for _ in range(6):
        e=np.sort(np.concatenate([f[:,[i,(i+1)%4]] for i in range(4)]),1);u,inv,c=np.unique(e,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();b=(c[inv]>2).reshape(4,-1).any(0)
        if not b.any():break
        f=f[~b]
    n,l=sp.csgraph.connected_components(sp.coo_matrix((np.ones(4*len(f)),(np.concatenate([f[:,i] for i in range(4)]),np.concatenate([f[:,(i+1)%4] for i in range(4)]))),(len(q),len(q))),directed=False);k=np.bincount(l[f[:,0]]).argmax();f=f[l[f[:,0]]==k]
    d=np.concatenate([f[:,[i,(i+1)%4]] for i in range(4)]);S=set(map(tuple,d.tolist()));B=[(b,a) for a,b in S if (b,a) not in S];nx={}
    for a,b in B:nx.setdefault(a,[]).append(b)
    q=list(q);f=f.tolist();H=0;LO=[]
    while nx:      # walk along every open edge; where the way meets itself, that loop is one hole
        L=[next(iter(nx))]
        while L:
            c=L[-1]
            if c not in nx:break
            z=nx[c].pop()
            if not nx[c]:del nx[c]
            if z in L:k=L.index(z);LO.append(L[k:]);L=L[:k+1] if z in nx else L[:k]
            else:L.append(z)
    for L in LO:
        if len(L)<3:continue
        H+=1
        if len(L)==3:f.append([*L,L[2]]);continue
        if len(L)==4:f.append(L);continue
        m=len(q);q.append(np.mean([q[i] for i in L],0));n_=len(L)
        for i in range(0,n_-1,2):f.append([L[i],L[i+1],L[(i+2)%n_],m])
        if n_%2:f.append([L[-1],L[0],m,m])
    print('holes closed',H);f=np.array(f);print('odd holes',(f[:,2]==f[:,3]).sum());q=np.array(q);k=np.unique(f);r=np.full(len(q),-1);r[k]=np.arange(len(k));return q[k],r[f]
if __name__=='__main__':
    O=sys.argv[1];V,T,q,f=net(O,int(sys.argv[2]) if len(sys.argv)>2 else 12000)
    tri=(f[:,2]==f[:,3])|(f[:,0]==f[:,3]);print('triangles',tri.sum());hi=trimesh.Trimesh(V,T,process=False)
    n=hi.vertex_normals;kd=cKDTree(V)
    N6=np.c_[V,n*.7];kd=cKDTree(N6)      # place and direction together: the front of a thin lock never snaps to its back
    def back(p):
        m0=nz(vn(p,np.r_[f[:,:3],f[:,[0,2,3]]]));d,i=kd.query(np.c_[p,m0*.7],k=6);w=1/(d+.02)**2;w/=w.sum(1)[:,None];c=(V[i]*w[...,None]).sum(1);m=nz((n[i]*w[...,None]).sum(1));return p-m*np.clip(((p-c)*m).sum(1),-.25,.25)[:,None]
    q,f=whole(q,f);tri=f[:,2]==f[:,3];A=adj(f,len(q))
    for _ in range(2):r=A@q-q;m=nz(vn(q,np.r_[f[:,:3],f[:,[0,2,3]]]));q=back(q+.4*(r-m*(r*m).sum(1)[:,None]))
    # the net shrinks away from thin tips: the sculpt pulls its nearest points out again, neighbours come along
    def bent():
        p=q[f];a=nz(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]));b=nz(np.cross(p[:,2]-p[:,0],p[:,3]-p[:,0]));return ((a*b).sum(1)<.35)&~tri
    T3=np.r_[f[:,:3],f[~tri][:,[0,2,3]]]
    for it in range(80):
        m=nz(vn(q,T3));d,i=cKDTree(np.c_[q,m*.7]).query(N6);g=V-q[i];d=np.linalg.norm(g,axis=1);far=(n*m[i]).sum(1)
        off=(g*m[i]).sum(1);w=np.where(d>.42,d**2,0)*(far>0)+np.where((off>.06)&(far>.3)&(d<=.42),off,0);D=np.zeros_like(q);W=np.zeros(len(q));np.add.at(D,i,g*w[:,None]);np.add.at(W,i,w);D/=np.maximum(W,1e-9)[:,None];tip=np.minimum(W,1)
        for _ in range(3):D=np.where((W>0)[:,None],.7*D+.3*(A@D),A@D)
        q=q+.4*D;r=A@q-q;m=nz(vn(q,T3));q=q+.3*(r-m*(r*m).sum(1)[:,None])
        if it>30:      # a folded face opens, its neighbours give way a little
            k=np.zeros(len(q));k[f[bent()]]=.22;q=q+k[:,None]*(A@q-q)
        if it%3==2:q=back(q)
    print('folded faces left',bent().sum())
    F=f.copy();F[tri,3]=-1;tm=trimesh.Trimesh(q,np.r_[f[:,:3],f[~tri][:,[0,2,3]]],process=False)
    e=cKDTree(tm.sample(300000)).query(V[::5])[0];print(f'sculpt to net: usual {np.median(e):.3f} worst 1% {np.percentile(e,99):.3f} most {e.max():.2f} cm; open edges',(np.bincount(np.unique(np.sort(tm.edges,1),axis=0,return_inverse=True)[1].ravel())==1).sum(),'pieces',tm.body_count)
    # one cut: over the shorter way, so no fold stands up
    p=q[f];s=(np.linalg.norm(p[:,0]-p[:,2],axis=1)<=np.linalg.norm(p[:,1]-p[:,3],axis=1))|tri;L=np.r_[f[s][:,:3],f[s&~tri][:,[0,2,3]],f[~s][:,[0,1,3]],f[~s][:,[1,2,3]]]
    c=trimesh.Trimesh(q,L,process=False);trimesh.repair.fill_holes(c);x=np.array(c.faces)[len(L):] if len(c.vertices)==len(q) else np.zeros((0,3),int)
    if len(x):F=np.r_[F,np.c_[x,-np.ones(len(x),int)]];L=np.r_[L,x]
    print('closed',trimesh.Trimesh(q,L,process=False).is_watertight)
    np.savez(O+'_q.npz',V=q,F=F);pickle.dump((q,L),open(O+'_lo.pkl','wb'));pickle.dump({'P':{'hair':(q,F)}},open('t/hq.pkl','wb'));print('triangles after the cut',len(L))
