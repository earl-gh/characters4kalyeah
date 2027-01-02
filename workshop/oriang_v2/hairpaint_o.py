"""the paint of Oriang's hair: the same strokes twice, once in soft black and once in copper, and a ragged border between them. The bangs turn copper along each lock, the rest by height: early at the sides, late in the middle of the back"""
from hairsculpt import *
import trimesh
BLACKO=((13,14,16),(24,25,28),(53,56,61),(37,39,43),(9,10,11),(10,10,12));COPPER=((74,37,20),(126,62,28),(176,92,43),(170,84,36),(50,27,15),(46,25,14))
def go(O):
    S=pickle.load(open(O+'_S.pkl','rb'));v,f=pickle.load(open(O+'_lo.pkl','rb'));SZ=int(os.environ.get('SIZE',2048));
    # the long locks are masses too: own strokes, own shine, own copper
    LK,lv,lt,la=pickle.load(open('t/locks.pkl','rb'));nS=len(S.M);v,n,u,i=unwrap(trimesh.Trimesh(v,f,process=False),SZ);b=bake(S,v,n,u,i,SZ);b0=dict(b);SM0,SS0=S.M,S.St;import copy
    S2=copy.copy(S);S2.hi=trimesh.Trimesh(lv,lt,process=False).subdivide().subdivide();S2.M=[Mass(q[1],q[6],seed=300+k) for k,q in enumerate(LK)];S2.St=[[(q[1],q[2],q[3],q[4],q[5],np.full(len(q[1]),.1))] for q in LK];b2=bake(S2,v,n,u,i,SZ);F_,Wr=raster(u.astype(np.float64),i,SZ);of_=F_[b['m']]>=len(f)-len(lt)      # what belongs to a lock learns only from that lock
    for q in b:
        if q in('m','size','X'):continue
        x=b2[q]+nS if q=='own' else b2[q];w=of_ if x.ndim==1 else of_[:,None];b[q]=np.where(w,x,b[q])
    # place along and across a lock straight from its own net, so the edge lines run smooth
    vi=cKDTree(lv).query(v)[1];tr=i[F_[b['m']]];wt=np.clip(Wr[b['m']].astype(float),0,1);wt/=wt.sum(1,keepdims=True);e=of_;L_=la[vi[tr[e]]];ln=np.array([np.linalg.norm(np.diff(q[1],axis=0),axis=1).sum() for q in LK]);ow=L_[:,0,2].astype(int);b['own'][e]=ow+nS;b['u'][e]=(L_[...,0]*wt[e]).sum(1);b['al'][e]=b['u'][e]*ln[ow];b['ac'][e]=(L_[...,1]*wt[e]).sum(1);b['nt'][e]=[0,0,1]
    S.M=list(S.M)+S2.M;S.St=list(S.St)+S2.St
    lk=b['own']>=nS;b['occ']=np.where(lk,b['occ']*.30,b['occ']);wv=np.array([m.w for m in S.M])[b['own']];acn=np.abs(b['ac']/wv);b['r2']=np.where(lk,.16*(1-(1.9-.8*np.clip((b['u']-.45)/.3,0,1))*acn**2),b['r2']);b['r1']=np.where(lk,.035*np.sin(b['ac']/wv*9+b['own']),b['r1'])
    paint(S,b,O+'k',BLACKO,.25,(82,87,94),.30,.075,hairs=.10);paint(S,b,O+'o',COPPER,.5,(202,130,82),.62,.07,hairs=.105)
    SMa,SSa=S.M,S.St;S.M,S.St=SM0,SS0;paint(S,b0,O+'k0',BLACKO,.25,(82,87,94),.30,.075,hairs=.10);paint(S,b0,O+'o0',COPPER,.5,(202,130,82),.62,.07,hairs=.105);S.M,S.St=SMa,SSa      # near its root a lock looks like the hair it grows out of
    X=b['X'];own,al,ac,uu=b['own'],b['al'],b['ac'],b['u'];nm=len(S.M);seeds=np.array([m.seed for m in S.M]);R=np.random.default_rng(8);z=nd.gaussian_filter(R.standard_normal((900,900)),(70,5),mode='wrap');z/=z.std();o=R.uniform(0,900,(nm,2));ns=nd.map_coordinates(z,[(al*20+o[own,0])%900,(ac*20+o[own,1])%900],order=1,mode='grid-wrap')
    side=np.abs(np.degrees(np.arctan2(X[:,0],-(X[:,1]+2))));mid=np.interp(side,[0,70,95,125,150,180],[136.5,136.5,135.5,134.2,131.,128.5]);off=R.uniform(-1.,1.,nm)
    lin=(mid+off[own]*.5-X[:,2])/14.+.5;rs=np.random.default_rng(5).choice(len(X),min(90000,len(X)),False);lin=lin[rs][cKDTree(X[rs]).query(X,45,workers=-1)[1]].mean(1);zz_=nd.gaussian_filter(np.random.default_rng(21).standard_normal((900,900)),(60,9),mode='wrap');zz_/=zz_.std();az_=np.degrees(np.arctan2(X[:,0],X[:,1]+2))+5*np.sin(X[:,2]*.55);nv_=nd.map_coordinates(zz_,[(X[:,2]*18)%900,(az_*2.5)%900],order=1,mode='grid-wrap');nv_=nv_[rs][cKDTree(X[rs]).query(X,20,workers=-1)[1]].mean(1);kz=sm(lin+.24*(.1+.9*sm((side-88)/28))*np.clip(nv_,-1.8,1.1))      # one soft slope over the whole head, the black runs down in strands
    bang=np.isin(seeds[own],[1,2,3,4,6,7,8,9,10,12,13]);st=np.select([seeds[own]==q for q in(1,2,3,4,6,7,8,9,10,12,13)],[.46,.50,.48,.62,1.2,.85,.46,.40,.52,1.2,.48],.5);kb=sm((uu-st+.05*ns)/.30);kb=kb*sm((143-X[:,2])/6.);kb=np.maximum(kb,kz*(X[:,2]<137));cur=np.isin(seeds[own],[11,51]);wb=sm((side-80)/30);kb=kb*(1-wb)+kz*wb;k=np.where(bang,kb,kz);k=np.where(cur,np.maximum(k,.95*sm((136.5-X[:,2])/4.)),k)
    # seen from the front the sheet itself says where the copper is: read there, soft, only from dots that are hair
    G=np.asarray(Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')).astype(float);K_=19.8;gx=np.arange(-19,19,.05);gz=np.arange(153,112,-.05);GX,GZ=np.meshgrid(gx,gz);c=np.stack([nd.map_coordinates(nd.gaussian_filter(G[...,q],1.5),[537+(132.75-GZ)*K_,542.5+GX*K_],order=1,mode='nearest') for q in range(3)],-1)
    lu=c.mean(-1);wr=(c[...,0]-c[...,2])/(c.sum(-1)/3+12);hr=(lu<112)&~((c[...,0]>118)&(c[...,1]/np.maximum(c[...,0],1)>.58));face=(np.abs(GX)<9.3)&(GZ<136.9);hr&=~face;cu=sm((wr-.28)/.62)*hr;w_=nd.gaussian_filter(hr*1.,11)+1e-3;cu=nd.gaussian_filter(cu*1.,11)/w_;ok=w_>.12;ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);cu=cu[tuple(ix)]
    ks=nd.map_coordinates(cu,[(153-X[:,2])/.05,(X[:,0]+19)/.05],order=1,mode='nearest');fr=sm((-X[:,1]-3.5)/5.)*sm((X[:,2]-128)/5.);k=k*(1-fr)+np.clip(ks*1.12,0,1)*fr
    # the back: read from the back view
    gb=np.asarray(Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')).astype(float);kb_=331/37.5;c=np.stack([nd.map_coordinates(nd.gaussian_filter(gb[...,q],.7),[98+(152-GZ)*kb_,2304.5-GX*kb_],order=1,mode='nearest') for q in range(3)],-1);lu=c.mean(-1);wr=(c[...,0]-c[...,2])/(c.sum(-1)/3+12);hr=(lu<118)&(GZ>116);CB=sm((wr-.30)/.62)*hr;w_=nd.gaussian_filter(hr*1.,3)+1e-3;CB=nd.gaussian_filter(CB*1.,3)/w_;ok=w_>.3;ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);CB=CB[tuple(ix)];rb=lambda x,z:nd.map_coordinates(CB,[(153-z)/.05,(np.clip(x,-17,17)+19)/.05],order=1,mode='nearest')
    low=sm((side-62)/25)*sm((141-X[:,2])/6.);k=k*(1-low*(.35+.32*sm((X[:,2]-122)/7)))      # what shows between the locks is nearly black
    isb=np.isin(own-nS,[q for q,l in enumerate(LK) if l[0]=='b']);wl=np.where(own>=nS,np.where(isb,sm((uu-.20)/.22),sm((uu-.34)/.26)),0.);k0=k.copy()
    for q,(kd,C_,*_r) in enumerate(LK):
        e=own==nS+q
        if kd!='x':
            s_=rb(C_[:,0],C_[:,2]) if kd=='b' else sm((138.5-C_[:,2])/7.);s_=nd.gaussian_filter1d(.55*np.maximum.accumulate(s_)+.45*s_,1.,mode='nearest');k[e]=(np.interp(uu[e]+.02*ns[e],np.linspace(0,1,len(C_)),sm(s_*1.5))*(1-(.66 if kd=='b' else .42)*sm((acn[e]-.40-.02*ns[e])/.6))).clip(0,1);continue
        # along a lock of the fringe the copper only grows, from root to end
        t_=np.linspace(0,1,len(C_));s_=nd.map_coordinates(cu,[(153-C_[:,2])/.05,(C_[:,0]+19)/.05],order=1,mode='nearest') if kd=='x' else sm((140.5-C_[:,2])/8.)
        if kd=='x':s_=np.maximum.accumulate(s_*sm((t_-.25)/.4));s_=s_*(.25 if 7<=q<=9 else 1.1)
        k[e]=np.interp(uu[e]+.03*ns[e],t_,nd.gaussian_filter1d(s_,1.2,mode='nearest')).clip(0,1)
    so=seeds[own];bt=(own<nS)&(so>=30)&(so<46);ht=np.array([.0,.85,.3,.6,.35,.75,.0,.9,.45,.25,.55,.95,.7,.3,.8,.5])[np.clip(so-30,0,15)];side_=sm((170-side)/45)
    k0=np.where(bt,np.maximum(k0,ht*side_*sm((uu-.66+.03*ns)/.28)*(1-.5*sm((acn-.4)/.6))),k0)      # some ends of the black top layer run out in copper, so the two colors mesh in streaks
    k=k0*(1-wl)+k*wl
    rs=np.random.default_rng(5).choice(len(X),min(90000,len(X)),False);k=k[rs][cKDTree(X[rs]).query(X,13,workers=-1)[1]].mean(1);k=k*(.94+.06*np.clip(nv_,-1,1));m=b['m'];K=np.zeros((SZ,SZ),np.float32);K[m]=k;ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);K=K[tuple(ix)];K=nd.gaussian_filter(K,.5)[...,None]
    rd=lambda q:np.asarray(Image.open(q)).astype(np.float32)
    WL=np.zeros((SZ,SZ),np.float32);WL[m]=wl;WL=nd.gaussian_filter(WL[tuple(ix)],1.)[...,None]
    BKF=np.zeros((SZ,SZ),np.float32);BKF[m]=sm((side-85)/40);BKF=BKF[tuple(ix)][...,None]      # the back lies in shade, its copper is a little warmer
    RM=np.zeros((SZ,SZ),np.float32);RM[m]=(own<nS)*sm((side-38)/18)*sm((128-side)/22)*sm((139.5-X[:,2])/4.)*sm((X[:,2]-132.3)/2.2);RM=nd.gaussian_filter(RM[tuple(ix)],2.)[...,None]      # over the ear: the edge of the layer under the locks lies in deep shade, it is no rim of a cap
    PT=np.zeros((SZ,SZ),np.float32);PT[m]=(own<nS)*sm((-X[:,1]-5.)/2.)*sm((4.2-np.abs(X[:,0]-.3))/1.6)*sm((X[:,2]-139.)/1.5)*sm((146.-X[:,2])/3.5);PT=nd.gaussian_filter(PT[tuple(ix)],2.)[...,None]      # under the fringe, at the parting, the lower hair lies in the shade of the locks
    for c in 'cnr':
        for t_ in 'ko':Image.fromarray((rd(f'{O}{t_}0_{c}.png')*(1-WL)+rd(f'{O}{t_}_{c}.png')*WL).clip(0,255).astype(np.uint8)).save(f'{O}{t_}_{c}.png')
        a=rd(f'{O}k_{c}.png')*(1-K)+rd(f'{O}o_{c}.png')*K*(1 if c!='c' else 1+BKF*np.array([.08,.20,.16]));a=a*(1-.55*PT)*(1-RM*np.array([.62,.60,.56])) if c=='c' else a;Image.fromarray(a.clip(0,255).astype(np.uint8)).save(f'{O}_{c}.png')
    np.savez(O+'_m.npz',v=v,n=n,u=u,i=i);print('hair paint',v.shape,i.shape)
