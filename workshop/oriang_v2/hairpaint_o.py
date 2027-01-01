"""the paint of Oriang's hair: the same strokes twice, once in soft black and once in copper, and a ragged border between them. The bangs turn copper along each lock, the rest by height: early at the sides, late in the middle of the back"""
from hairsculpt import *
import trimesh
BLACKO=((16,18,21),(28,31,35),(62,68,73),(44,49,54),(11,13,15),(12,13,15));COPPER=((48,29,18),(92,53,26),(158,93,44),(160,87,38),(32,20,14),(29,19,13))
def go(O):
    S=pickle.load(open(O+'_S.pkl','rb'));v,f=pickle.load(open(O+'_lo.pkl','rb'));SZ=int(os.environ.get('SIZE',2048));
    # the long locks are masses too: own strokes, own shine, own copper
    LK,lv,lt=pickle.load(open('t/locks.pkl','rb'));nS=len(S.M);v,n,u,i=unwrap(trimesh.Trimesh(v,f,process=False),SZ);b=bake(S,v,n,u,i,SZ);b0=dict(b);SM0,SS0=S.M,S.St;import copy
    S2=copy.copy(S);S2.hi=trimesh.Trimesh(lv,lt,process=False).subdivide().subdivide();S2.M=[Mass(q[1],q[6],seed=300+k) for k,q in enumerate(LK)];S2.St=[[(q[1],q[2],q[3],q[4],q[5],np.full(len(q[1]),.1))] for q in LK];b2=bake(S2,v,n,u,i,SZ);F_=raster(u.astype(np.float64),i,SZ)[0];of_=F_[b['m']]>=len(f)-len(lt)      # what belongs to a lock learns only from that lock
    for q in b:
        if q in('m','size','X'):continue
        x=b2[q]+nS if q=='own' else b2[q];w=of_ if x.ndim==1 else of_[:,None];b[q]=np.where(w,x,b[q])
    S.M=list(S.M)+S2.M;S.St=list(S.St)+S2.St
    lk=b['own']>=nS;b['occ']=np.where(lk,b['occ']*.30,b['occ']);wv=np.array([m.w for m in S.M])[b['own']];acn=np.abs(b['ac']/wv);b['r2']=np.where(lk,.16*(1-1.9*acn**2),b['r2']);b['r1']=np.where(lk,.035*np.sin(b['ac']/wv*9+b['own']),b['r1'])
    paint(S,b,O+'k',BLACKO,.25,(92,101,107),.30,.075,hairs=.10);paint(S,b,O+'o',COPPER,.5,(202,130,82),.62,.07,hairs=.105)
    SMa,SSa=S.M,S.St;S.M,S.St=SM0,SS0;paint(S,b0,O+'k0',BLACKO,.25,(92,101,107),.30,.075,hairs=.10);paint(S,b0,O+'o0',COPPER,.5,(202,130,82),.62,.07,hairs=.105);S.M,S.St=SMa,SSa      # near its root a lock looks like the hair it grows out of
    X=b['X'];own,al,ac,uu=b['own'],b['al'],b['ac'],b['u'];nm=len(S.M);seeds=np.array([m.seed for m in S.M]);R=np.random.default_rng(8);z=nd.gaussian_filter(R.standard_normal((900,900)),(70,5),mode='wrap');z/=z.std();o=R.uniform(0,900,(nm,2));ns=nd.map_coordinates(z,[(al*20+o[own,0])%900,(ac*20+o[own,1])%900],order=1,mode='grid-wrap')
    side=np.abs(np.degrees(np.arctan2(X[:,0],-(X[:,1]+2))));mid=np.interp(side,[0,70,95,125,150,180],[136.5,136.5,135.5,134.2,131.,128.5]);off=R.uniform(-1.,1.,nm)
    lin=(mid+off[own]*.5-X[:,2])/14.+.5;rs=np.random.default_rng(5).choice(len(X),min(90000,len(X)),False);lin=lin[rs][cKDTree(X[rs]).query(X,45,workers=-1)[1]].mean(1);zz_=nd.gaussian_filter(np.random.default_rng(21).standard_normal((900,900)),(60,9),mode='wrap');zz_/=zz_.std();az_=np.degrees(np.arctan2(X[:,0],X[:,1]+2))+5*np.sin(X[:,2]*.55);nv_=nd.map_coordinates(zz_,[(X[:,2]*18)%900,(az_*2.5)%900],order=1,mode='grid-wrap');nv_=nv_[rs][cKDTree(X[rs]).query(X,20,workers=-1)[1]].mean(1);kz=sm(lin+.24*(.1+.9*sm((side-88)/28))*np.clip(nv_,-1.8,1.1))      # one soft slope over the whole head, the black runs down in strands
    bang=np.isin(seeds[own],[1,2,3,4,6,7,8,9,10,12,13]);st=np.select([seeds[own]==q for q in(1,2,3,4,6,7,8,9,10,12,13)],[.46,.50,.48,.62,1.2,.85,.46,.40,.52,1.2,.48],.5);kb=sm((uu-st+.05*ns)/.30);kb=kb*sm((143-X[:,2])/6.);kb=np.maximum(kb,kz*(X[:,2]<137));cur=np.isin(seeds[own],[11,51]);wb=sm((side-80)/30);kb=kb*(1-wb)+kz*wb;k=np.where(bang,kb,kz);k=np.where(cur,np.maximum(k,.95*sm((136.5-X[:,2])/4.)),k)
    # seen from the front the sheet itself says where the copper is: read there, soft, only from dots that are hair
    G=np.asarray(Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')).astype(float);K_=19.8;gx=np.arange(-19,19,.05);gz=np.arange(153,112,-.05);GX,GZ=np.meshgrid(gx,gz);c=np.stack([nd.map_coordinates(nd.gaussian_filter(G[...,q],1.5),[537+(132.75-GZ)*K_,542.5+GX*K_],order=1,mode='nearest') for q in range(3)],-1)
    lu=c.mean(-1);wr=(c[...,0]-c[...,2])/(c.sum(-1)/3+12);hr=(lu<112)&~((c[...,0]>118)&(c[...,1]/np.maximum(c[...,0],1)>.58));face=(np.abs(GX)<9.3)&(GZ<136.9);hr&=~face;cu=sm((wr-.28)/.62)*hr;w_=nd.gaussian_filter(hr*1.,11)+1e-3;cu=nd.gaussian_filter(cu*1.,11)/w_;ok=w_>.12;ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);cu=cu[tuple(ix)]
    ks=nd.map_coordinates(cu,[(153-X[:,2])/.05,(X[:,0]+19)/.05],order=1,mode='nearest');fr=sm((-X[:,1]-3.5)/5.)*sm((X[:,2]-128)/5.);k=k*(1-fr)+np.clip(ks*1.12,0,1)*fr
    wl=np.where(own>=nS,sm((uu-.34)/.26),0.);k0=k.copy()
    for q,(kd,C_,*_r) in enumerate(LK):
        if kd!='x':continue      # along a lock the copper only grows, from root to end
        e=own==nS+q;t_=np.linspace(0,1,len(C_));s_=nd.map_coordinates(cu,[(153-C_[:,2])/.05,(C_[:,0]+19)/.05],order=1,mode='nearest') if kd=='x' else sm((140.5-C_[:,2])/8.)
        if kd=='x':s_=np.maximum.accumulate(s_*sm((t_-.25)/.4));s_=s_*(.25 if 7<=q<=9 else 1.1)
        k[e]=np.interp(uu[e]+.03*ns[e],t_,nd.gaussian_filter1d(s_,1.2,mode='nearest')).clip(0,1)
    k=k0*(1-wl)+k*wl
    rs=np.random.default_rng(5).choice(len(X),min(90000,len(X)),False);k=k[rs][cKDTree(X[rs]).query(X,7,workers=-1)[1]].mean(1);k=k*(.94+.06*np.clip(nv_,-1,1));m=b['m'];K=np.zeros((SZ,SZ),np.float32);K[m]=k;ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);K=K[tuple(ix)];K=nd.gaussian_filter(K,.5)[...,None]
    rd=lambda q:np.asarray(Image.open(q)).astype(np.float32)
    WL=np.zeros((SZ,SZ),np.float32);WL[m]=wl;WL=nd.gaussian_filter(WL[tuple(ix)],1.)[...,None]
    for c in 'cnr':
        for t_ in 'ko':Image.fromarray((rd(f'{O}{t_}0_{c}.png')*(1-WL)+rd(f'{O}{t_}_{c}.png')*WL).clip(0,255).astype(np.uint8)).save(f'{O}{t_}_{c}.png')
        a=rd(f'{O}k_{c}.png')*(1-K)+rd(f'{O}o_{c}.png')*K;Image.fromarray(a.clip(0,255).astype(np.uint8)).save(f'{O}_{c}.png')
    np.savez(O+'_m.npz',v=v,n=n,u=u,i=i);print('hair paint',v.shape,i.shape)
