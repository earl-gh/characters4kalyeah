# gate of the creature bag, part by part: open edges, long thin faces, faces that turn against their point normals, triangles
import pickle,numpy as np,collections
d=pickle.load(open('bag.pkl','rb'));V,F,N=d['V'],d['F'],d['N'];part=np.array(d['part']);tid=np.array(d['tid']);tot=0
for p in dict.fromkeys(part):
    for t in np.unique(tid[part==p]):
        f=F[(part[F[:,0]]==p)&(tid[F[:,0]]==t)];k=np.unique(np.round(V,3),axis=0,return_inverse=True)[1].ravel();E=collections.Counter()
        for q in f:
            q=[k[i] for i in q if i>=0]
            for a,b in zip(q,q[1:]+q[:1]):
                if a!=b:E[(min(a,b),max(a,b))]+=1
        op=sum(c==1 for c in E.values());mo=sum(c>2 for c in E.values());P=V[f];e=np.linalg.norm(P-np.roll(P,-1,1),axis=2);r=e.max(1)/np.maximum(np.sort(e,1)[:,1],1e-6);n=np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]);bad=((n*N[f].mean(1)).sum(1)<0).sum();tr=len(f)*2-(f<0).sum();tot+=tr
        print(p,t,'triangles',tr,'open',op,'shared by 3+',mo,'thin over 6:1',int((r>6).sum()),'turned',int(bad))
print(tot)
