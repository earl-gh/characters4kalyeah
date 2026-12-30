# blender -b -P uvh.py : clean charts for face, cap and ears of Paeng. The cap is opened at the back from the nape to the crown
import bpy,numpy as np,collections
Z=np.load('hk0.npz');V,F=Z['V'],Z['F'];out=np.zeros((len(F),4,2));CX=np.array([V[f[f>=0],0].mean() for f in F])
for name,mask,cut in(('face',Z['face'],None),('cap_l',Z['cap']&~Z['ears']&(CX>=0),'half'),('cap_r',Z['cap']&~Z['ears']&(CX<0),'half'),('ear_l',Z['ears']&(V[F[:,0],0]>0),'ear'),('ear_r',Z['ears']&(V[F[:,0],0]<0),'ear')):
    fi=np.where(mask)[0];u=np.unique(F[fi][F[fi]>=0]);mp=np.full(len(V),-1);mp[u]=np.arange(len(u));fs=[[int(mp[x]) for x in F[i] if x>=0] for i in fi]
    me=bpy.data.meshes.new(name);me.from_pydata(V[u].tolist(),[],fs);ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True);me.uv_layers.new(name='u')
    X=V[u]
    if cut=='back':      # shortest way over the edges from the lowest point behind to the crown, near the middle
        import heapq;nb=collections.defaultdict(list)
        for e in me.edges:a,b=e.vertices;d=np.linalg.norm(X[a]-X[b])*(1+3*abs((X[a]+X[b])[0]/2));nb[a].append((b,d));nb[b].append((a,d))
        bk=np.where((X[:,1]>3)&(abs(X[:,0])<2))[0];s=int(bk[X[bk,2].argmin()]);t=int(np.argmin(abs(X[:,0])+abs(X[:,1]+3.0)+np.where(X[:,2]>163,0,99)));D={s:0};pr={};h=[(0,s)]
        while h:
            d,a=heapq.heappop(h)
            if a==t:break
            if d>D[a]:continue
            for b,w in nb[a]:
                if d+w<D.get(b,1e9):D[b]=d+w;pr[b]=a;heapq.heappush(h,(d+w,b))
        path=set();a=t
        while a!=s:path.add((min(a,pr[a]),max(a,pr[a])));a=pr[a]
        for e in me.edges:
            if (min(e.vertices),max(e.vertices)) in path:e.use_seam=True
        print('seam edges',len(path),X[s].round(1),X[t].round(1))
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=False,margin=0);
    try:bpy.ops.uv.minimize_stretch(blend=.35,iterations=60)
    except Exception as e:print('stretch',e)
    bpy.ops.object.mode_set(mode='OBJECT');w=np.zeros(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',w);w=w.reshape(-1,2);k=0
    for i,f in zip(fi,fs):out[i,:len(f)]=w[k:k+len(f)];k+=len(f)
    T=out[fi];q=[len(f)==4 for f in fs];a2=lambda a,b,c:((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]))/2;P=V[np.maximum(F[fi],0)];A2=a2(T[:,0],T[:,1],T[:,2]);A3=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;r=np.sqrt(abs(A2)/np.maximum(A3,1e-9));r/=np.median(r);print(name,len(fi),'turned over',min((A2<0).sum(),(A2>0).sum()),'size of dots 2 50 98 percent',np.percentile(r,[2,50,98]).round(2))
    ob.select_set(False)
np.savez('huvp.npz',U=out)
