from cloth import *
from upper import upper
import upper as _u,pickle,sys
from mj import out
HD=np.load('head.npz')
def bones(w):return np.array([[IX.get(bn[i],0) for i in r] for r in w])
P={};B=body();S0=OT[COMP==0]
A=list(B['leg']);kf=(np.where(A[1]>=0,A[0][A[1]][...,2],0)<67).all(1);F=A[1][kf];FI['leg']=FI['leg'][kf];u_=np.unique(F[F>=0]);m_=np.full(len(A[0])+1,-1);m_[u_]=np.arange(len(u_));B['leg']=(A[0][u_],np.where(F>=0,m_[F],-1),A[2][u_],A[3][u_]);LMAP['leg']=(LMAP['leg'][0],m_[LMAP['leg'][1]])
A=list(B['leg']);A[0]=stick(A[0],A[1],OV,OT[np.isin(COMP,[6,7])],sm((A[0][:,2]-7)/3)*sm((20-A[0][:,2])/3),rounds=5);B['leg']=tuple(A)
for q in 'lr':
    A=list(B['arm_'+q]);E_,W_=H['lowerarm_'+q],H['hand_'+q];d=nz(W_-E_);t=(A[0]-E_)@d;L=np.linalg.norm(W_-E_);A[0]=stick(A[0],A[1],OV,OT[np.isin(COMP,[4,5])],sm((L*1.06-t)/7)*sm((t-2)/4),rounds=6);B['arm_'+q]=tuple(A)
A=list(B['leg']);G=nbr(A[1],len(A[0]));v=A[0];k=(sm((v[:,2]-5.)/2.2)*sm((13.5-v[:,2])/2.5))[:,None]
for _ in range(5):v=v+.5*k*(G@v-v)
for _ in range(2):v=stick(v,A[1],OV,OT[np.isin(COMP,[6,7])],k[:,0],rounds=4,even=2);v=v+.3*k*(G@v-v)
VA=[];FA=[]
for l in loops(A[1]):      # the sole is closed: the rim comes to the floor evenly, then two rings and a ladder of quads
    if len(l)<30 or v[l][:,2].mean()>8:continue
    l=np.array(l);k=np.exp(-(cKDTree(v[l]).query(v)[0]/.8)**2)*(v[:,2]<2);
    for _ in range(3):v[l]=.5*v[l]+.25*(np.roll(v[l],1,0)+np.roll(v[l],-1,0))
    v[:,2]=np.maximum(v[:,2],.36);v[l,2]=.28;VA.append(l)
A[0]=v;V_,F_,wi_,ww_=A
for l in VA:
    n=len(l);p=V_[l];c=p.mean(0)
    dd=np.linalg.norm(p[:,None]-p[None],axis=2);i,j=np.unravel_index(dd.argmax(),dd.shape);l=np.roll(l,-i);p=V_[l]
    mid=np.array([(p[t]+p[(n-t)%n])/2 for t in range(n)]);dr=mid-p;r1=p+nz(dr)*np.minimum(.45,.4*np.linalg.norm(dr,axis=1))[:,None];r1[:,2]=.03;i1=len(V_)+np.arange(n);V_=np.r_[V_,r1];wi_=np.r_[wi_,wi_[l]];ww_=np.r_[ww_,ww_[l]];f=[[l[t],l[(t+1)%n],i1[(t+1)%n],i1[t]] for t in range(n)]
    a_,b_=1,n-1;f.append([i1[0],i1[1],i1[n-1],-1])
    while b_-a_>1:
        if b_-a_==2:f.append([i1[a_],i1[a_+1],i1[b_],-1]);break
        f.append([i1[a_],i1[a_+1],i1[b_-1],i1[b_]]);a_+=1;b_-=1
    f=np.array(f);k=np.cross(V_[f[:,1]]-V_[f[:,0]],V_[f[:,2]]-V_[f[:,0]])[n:,2].sum()
    if k>0:f=np.array([[x for x in g[::-1] if x>=0]+[-1]*int((g<0).sum()) for g in f])
    F_=np.r_[F_,f]
B['leg']=(V_,F_,wi_,ww_);FI['leg']=np.r_[FI['leg'],np.full(len(F_)-len(FI['leg']),-1)]
V,F,lab,ne,arm=upper(HD['V'],HD['F'],{q:B['arm_'+q][:2] for q in 'lr'});wi,ww=bodyW(V,F,lab,ne,arm,B,(HD['wi'],HD['ww']))
for q in 'lr':
    A=list(B['arm_'+q]);D=dense(bones(A[2]),A[3]);U,E_=H['upperarm_'+q],H['lowerarm_'+q];X=(A[0]-U)@nz(E_-U);s=1 if q=='l' else -1;a=sm((X+3.6)/9.5)*sm((A[0][:,0]*s-10.5)/4.);DU=np.zeros_like(D);DU[:,IX['clavicle_'+q]]=.66;DU[:,IX['spine_05']]=.34
    D=np.where((X<9)[:,None],D*a[:,None]+DU*(1-a)[:,None],D);A[2],A[3]=top4(D);B['arm_'+q]=tuple(A);ib,ia=arm[q];wi[ib],ww[ib]=A[2][ia],A[3][ia]
A=B['leg'];B['leg']=(A[0],A[1],bones(A[2]),A[3])
P['chest']=(V,F,wi,ww);SV=np.r_[V,B['arm_l'][0],B['arm_r'][0]];SK=np.r_[dense(wi,ww),dense(*B['arm_l'][2:4]),dense(*B['arm_r'][2:4])]
# shirt
sv,sf,_,_,inn=shirt();cr=TT(CR);nv=sv.copy();fo=np.array([not inn[f[f>=0]].all() and not (inn[f[f>=0]].any() and sv[f[f>=0]][:,2].mean()<85) for f in sf]);of_=sf[fo];us=np.unique(of_[of_>=0]);mp=np.full(len(sv)+1,-1);mp[us]=np.arange(len(us));of_=np.where(of_>=0,mp[of_],-1);o=sv[us];G=nbr(of_,len(o));lp_=loops(of_)
bd=np.zeros(len(o),bool)
for l in lp_:bd[l]=True
if '-raw' in sys.argv:out('c1.json',np.r_[sv,OV],np.r_[sf,np.c_[cr,-np.ones(len(cr),int)]+len(sv)],np.r_[np.tile([.9,.3,.3],(len(sv),1)),np.tile([.8,.8,.7],(len(OV),1))]);sys.exit()
for rd,re in((4,5.5),(4,4.),(5,2.8),(5,2.2)):
    o=stick(o,of_,OV,cr,np.where(bd,.35,1.),rounds=rd,reach=re,even=3)
    for _ in range(3):o=np.where(bd[:,None],o,o+.35*(G@o-o))
o=stick(o,of_,OV,cr,np.where(bd,.35,1.),rounds=4,reach=2,even=1)
# the opening for the neck: a round line, low in front, high behind
nl_=next(l for l in lp_ if len(l)==22);q_=o[nl_];a_=np.arctan2(q_[:,0],-q_[:,1]);ca=np.cos(a_);NK=np.c_[7.9*np.sin(a_),1.35-np.where(ca>0,9.5,6.9)*ca,np.where(ca>0,116.5-3.4*np.maximum(ca,0)**1.5,116.5+1.7*np.abs(ca)**1.2)];o0=o.copy();o[nl_]=NK;dd,ii=cKDTree(o0[nl_]).query(o0);mv_=(NK-o0[nl_])[ii]*np.exp(-(dd/3.2)**2)[:,None];mv_[nl_]=0;o=o+mv_;w_=sm((np.linalg.norm(o-NK[ii],axis=1)*-1+7)/3)*~bd
for _ in range(20):o=o+.45*w_[:,None]*(G@o-o)
rh=lambda p:np.hypot(p[:,0],p[:,1]-1.35);dd,ii=cKDTree(NK).query(o);dz_=NK[ii][:,2]-o[:,2];w=rh(NK[ii])+.05+.18*np.clip(dz_,0,5);k=(dd<6)&(dz_>-.5)&~bd&(o[:,1]<2);f=np.where(k&(rh(o)<w),w/rh(o),1.);o=np.c_[o[:,0]*f,1.35+(o[:,1]-1.35)*f,o[:,2]]      # below the neck the shirt goes out, never in
for l in lp_:      # rims run even
    if l is nl_ or len(l)!=42:continue
    for _ in range(8):o[l]=o[l]+.5*((np.roll(o[l],1,0)+np.roll(o[l],-1,0))/2-o[l])
RIM=[]
for q in 'lr':      # openings of the sleeves: round and flat, both the same
    u,e=H['upperarm_'+q],H['lowerarm_'+q];d=nz(e-u);sg=1 if q=='l' else -1;l=min([l for l in lp_ if o[l][:,2].mean()>85 and np.abs(o[l][:,0]).mean()>17],key=lambda l:-o[l][:,0].mean()*sg);p=o[l]-u;t=p@d;r=p-t[:,None]*d;c0=r.mean(0);r=r-c0;R0=np.linalg.norm(r,axis=1);x1=nz(np.cross(d,[0,1,0]));x2=np.cross(d,x1);an_=np.arctan2(r@x2,r@x1);k=np.argsort(an_);rr=np.empty(len(l));rr[k]=lowpass(R0[k],2);NW=u+c0+d*13.2+r/R0[:,None]*(.5*rr+.5*7.0)[:,None];o0=o.copy();dd,ii=cKDTree(o0[l]).query(o0);mv_=(NW-o0[l])[ii]*np.exp(-(dd/2.5)**2)[:,None];o=o+mv_;o[l]=NW;print('sleeve opening',q,len(l),R0.mean().round(1));RIM.append((us[l],nz(-r)-.0*d,d))
rs=np.arange(48)*2*np.pi/48
def rz(o,z):
    a=np.arctan2(o[:,0],-(o[:,1]+1));r=np.hypot(o[:,0],o[:,1]+1);k=np.abs(o[:,2]-z)<2.2;k&=np.abs(o[:,0])<19;return lowpass(np.interp(rs,np.sort(a[k]%(2*np.pi)),r[k][np.argsort(a[k]%(2*np.pi))],period=2*np.pi),4)
r79=rz(o,79.);a=np.arctan2(o[:,0],-(o[:,1]+1));r=np.hypot(o[:,0],o[:,1]+1);t_=np.interp(a%(2*np.pi),rs,r79,period=2*np.pi)+.25;k=sm((79.5-o[:,2])/4.5)*.88;g=1+(t_/r-1)*k;o=np.c_[o[:,0]*g,(o[:,1]+1)*g-1,o[:,2]]
ax_=np.abs(o[:,0]);k=np.exp(-((ax_-17.6)/3.4)**2)*sm((105.5-o[:,2])/5)*sm((o[:,2]-82)/6)*~bd      # the armpit: no tangle, one soft hollow from the front to the back
for _ in range(45):o=o+.5*k[:,None]*(G@o-o)
lb=min([l for l in lp_ if len(l)>30],key=lambda l:o[l][:,2].mean());a=np.arctan2(o[lb][:,0],-(o[lb][:,1]+1));z_=o[lb,2].copy()
for _ in range(6):z_=.5*z_+.25*(np.roll(z_,1)+np.roll(z_,-1))
o[lb,2]=z_;a2=np.arctan2(o[:,0],-(o[:,1]+1));hz=np.interp(a2%(2*np.pi),np.sort(a%(2*np.pi)),z_[np.argsort(a%(2*np.pi))],period=2*np.pi);m=np.ones(len(o),bool);m[lb]=False;m&=np.abs(o[:,0])<19;o[:,2]=np.where(m,np.maximum(o[:,2],hz+1.3),o[:,2]);print('hem of the shirt',len(lb),z_.min().round(1),z_.max().round(1));RIM.append((us[lb],-nz(o[lb]*[1,1,0]+[0,1,0]),np.array([0,0,-1.])))
nv[us]=o;d_=nv[us]-sv[us];nv[inn]=sv[inn]+d_[cKDTree(sv[us]).query(sv[inn])[1]]
ih=inn&(nv[:,2]<85);sf=np.array([f for f in sf if not ih[f[f>=0]].any()])
sv=nv;NECK=sv[us[nl_]].copy()
for l,ins,d in RIM:      # hem folded in
    n0=len(sv);L_=len(l);j=np.arange(L_);on_=sf[(sf>=0).all(1)&np.isin(sf,l).any(1)];Lp=set(l.tolist());up_=np.zeros((L_,3));
    for k_,a_ in enumerate(l):b_=[x for f in on_ if a_ in f for x in(f[(list(f).index(a_)+1)%4],f[(list(f).index(a_)-1)%4]) if x not in Lp];up_[k_]=nz((sv[b_].mean(0) if b_ else sv[a_]-d)-sv[a_])      # the way up along its own cloth
    if d[2]<-.99:up_[:]=[0,0,1]
    for _ in range(3):up_=nz(.5*up_+.25*(np.roll(up_,1,0)+np.roll(up_,-1,0)))
    tg_=np.roll(sv[l],-1,0)-np.roll(sv[l],1,0);nn_=nz(np.cross(tg_,up_));nn_*=np.sign((nn_*ins).sum(1).mean());sv=np.r_[sv,sv[l]+nn_*.20-up_*.10,sv[l]+nn_*.42+up_*.22,sv[l]+nn_*.62+up_*1.7];Q=np.concatenate([np.c_[a_,np.roll(a_,-1),np.roll(b_,-1),b_] for a_,b_ in((l,n0+j),(n0+j,n0+L_+j),(n0+L_+j,n0+2*L_+j))]);sf=np.r_[sf,Q]
ks=np.zeros(len(sv),bool);ks[np.unique(sf[sf>=0])]=True;mk=np.cumsum(ks)-1;mk=np.r_[mk,-1];NECKi=mk[us[nl_]];sv=sv[ks];sf=np.where(sf>=0,mk[sf],-1);us=mk[us]
sf=orient2t(sv,sf);k=sm((sv[:,2]-88)/8);M=dense(*torsoW(sv,0.,1.))*(1-k)[:,None]+ride(sv,sf,SV,SK,k);Gs=nbr(sf,len(sv))
for _ in range(4):M=.5*M+.5*(Gs@M)
M/=M.sum(1)[:,None];P['shirt']=(sv,sf,*top4(M));CL=(sv,tri(us[of_]*(of_>=0)-(of_<0)))
fx=np.isin(lab,['neck','arml','armr']);A=list(P['chest']);A[0]=tuck(A[0],A[1],CL,.75,~fx&(np.hypot(A[0][:,0],A[0][:,1]-1)>7.2),10,-1,6.);P['chest']=tuple(A)
P.update({k:v for k,v in B.items() if k in('arm_l','arm_r','leg')})
P['head']=(HD['V'],HD['F'],bones(HD['wi']),HD['ww'])
P.update(sleeves({q:(B['arm_'+q][0],dense(*B['arm_'+q][2:4])) for q in 'lr'},CL))
for q in 'lr':      # arm stays inside its sleeve, sleeve stays inside the shirt sleeve
    V,F,a,b=P['sleeve_'+q];d=nz(H['lowerarm_'+q]-H['upperarm_'+q]);t=(V-H['upperarm_'+q])@d/np.linalg.norm(H['lowerarm_'+q]-H['upperarm_'+q]);V=tuck(V,F,CL,.45,t<.72,8,-1,5.);P['sleeve_'+q]=(V,F,a,b);A=list(P['arm_'+q]);t=(A[0]-H['upperarm_'+q])@d/np.linalg.norm(H['lowerarm_'+q]-H['upperarm_'+q]);A[0]=tuck(A[0],A[1],(V,tri(F[:32*62])),.35,(t>.2)&(t<1.12),8,-1,4.);P['arm_'+q]=tuple(A)
P['pants']=pants((B['leg'][0],dense(*B['leg'][2:4])));A=list(P['leg']);y=P['pants'];n_=PSH['cols'];wf=PSH['waist'];hf=(len(y[1])-wf)//2;TY=np.concatenate([y[1][:wf]]+[y[1][wf+h*hf:wf+h*hf+n_*16] for h in(0,1)]);A[0]=tuck(A[0],A[1],(y[0],tri(TY)),.7,A[0][:,2]>17,8,-1,5.);P['leg']=tuple(A)
sr=lambda z:(lambda r:lambda a:np.interp(a,rs,r,period=2*np.pi))(fillring(ray(sv,CL[1],np.c_[0*rs,0*rs-1,np.full(48,z)],np.c_[np.sin(rs),-np.cos(rs),0*rs],'near')))
R_=sr(76.);V,F,SK3=skirt(3,78.,lambda a:R_(a)-1.0,128,17,49.);P['skirt2']=(V,F,*top4(skirtW(V)))
hr=np.nanmin([sr(z)(rs) for z in(72.6,73.4,74.4,75.6,77)],0);hr=np.minimum(hr,(np.roll(hr,1)+np.roll(hr,-1))/2)
def cone(V,I,g,wide,z0=71.5):
    """the skirt hangs in one line from the hem of the shirt to its own hem. Folds are nothing at the top and full below. wide: half width of the hem on the sheet"""
    n,nR=I['n'],I['rows'];Q=V.reshape(nR,n,3);a=np.arctan2(Q[...,0],-(Q[...,1]+1));r=np.hypot(Q[...,0],Q[...,1]+1);z=Q[...,2];ang=np.arange(n)*2*np.pi/n;top=np.interp(ang,rs,lowpass(hr,4),period=2*np.pi)-g;nr=I['nr'];lo=lowpass(r[nr-1],3);kx=wide/np.abs(np.sin(ang)*lo).max();lo=lo*(1+(kx-1)*np.abs(np.sin(ang)));zh=lowpass(z[nr-1],3)
    o=np.empty_like(r)
    for i in range(nR):
        src=min(i,nr-1) if i<nr else None;b=lowpass(r[i],3);f=r[i]-b;t=(z0-z[i])/(z0-zh);o[i]=top+(lo-top)*np.maximum(t,0)+f*sm((t-.10)/.72)*np.where(t>0,1,0)
    for _ in range(10):      # the folds open softly, no scratches where they begin
        q=np.arange(1,10);o[q]=.25*o[q-1]+.5*o[q]+.25*o[q+1];o[1:9]=.25*np.roll(o[1:9],1,1)+.5*o[1:9]+.25*np.roll(o[1:9],-1,1)
    return np.stack([np.sin(ang)*o,-1-np.cos(ang)*o,z],-1).reshape(-1,3) if False else np.stack([Q[...,0]*o/r,(Q[...,1]+1)*o/r-1,z],-1).reshape(-1,3)
V=cone(P['skirt2'][0],SK3,.75,21.0);P['skirt2']=(V,*P['skirt2'][1:]);R3=lambda a:R_(a)-1.9
V,F,SK2=skirt(2,77.,R3,128,17,36.);V=cone(V,SK2,1.9,22.9);V=tuck(V,F,(P['skirt2'][0],tri(P['skirt2'][1][:128*16])),1.1,V[:,2]>50,14,-1,7.);P['skirt']=(V,F,*top4(skirtW(V)))
V,F,a,b=P['pants'];V=tuck(V,F,(P['skirt'][0],tri(P['skirt'][1][:128*16])),1.5,V[:,2]>36,14,-1,6.);P['pants']=(V,F,a,b)
pickle.dump((NECK,P,CL,H,FI,LMAP,ne,arm,inn,SK2,SK3,PSH),open('base.pkl','wb'))
