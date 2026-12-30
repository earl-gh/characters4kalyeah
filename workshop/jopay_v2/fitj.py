# Jopay: equal left and right joints, then arms, hands, legs, feet and slippers from the audited template, moved bone by bone and pressed to his own old outline
import sys;sys.path.insert(0,'../n43')
import numpy as np,json
from scipy.spatial import cKDTree
import scipy.sparse as sp
nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
from geo import ray,closest
COMP=np.load('comp.npz')['COMP']      # pieces of the original: 0 skin of face, neck and arms, 1 legs, 3 shirt, 4 shorts, 7 and 8 cuffs
A=json.load(open('../nrd/narda.json'));B=json.load(open('old/site/hero.json'));Z=np.load('old/hero.npz')
Hn=dict(zip(A['names'],np.array(A['H'],float)));Ho=dict(zip(B['names'],np.array(B['H'],float)));names=B['names'];X0=0.
OV=(Z['v0']-[0,0,Z['v0'][:,2].min()])*B['S']-[X0,0,0];OT=Z['lv0'][Z['T0']];S=B['S']
# ---- joints: mean of both sides, middle line at x = 0
mir=np.array([-1,1,1]);H={}
for n in names:
    if n.endswith('_l'):
        r=n[:-1]+'r';p=((Ho[n]-[X0,0,0])+(Ho[r]-[X0,0,0])*mir)/2;H[n]=p;H[r]=p*mir
    elif not n.endswith('_r'):H[n]=Ho[n]-[X0,0,0]*np.array([1,0,0]);H[n][0]=0 if n!='pouch_swing' else H[n][0]
# the elbow of the original sits too high: forearm 1.12 of the upper arm, on the first three heroes 0.77 to 0.91. Shoulder and wrist stay, the elbow goes to 0.86
for q,s_ in(('l',1),('r',-1)):
    U_,E_,W_=(H[x+'_'+q] for x in('upperarm','lowerarm','hand'));d_=W_-U_;T_=np.linalg.norm(d_);d_=d_/T_;b_=E_-U_;b_=b_-d_*(b_@d_);H['lowerarm_'+q]=U_+d_*T_*.5376+b_*.95
fr=lambda d,n:(lambda d,n:np.c_[d,n,np.cross(d,n)])(*(lambda d,n:(nz(d),nz(n-nz(d)*(n@nz(d)))))(np.asarray(d,float),np.asarray(n,float)))
RH={};MP={};FW,FL,FZ=1.40,1.24,.80;FA=.485;FO=np.zeros(3);SC=np.array([25.7,-2.2]);SN=np.array([16.9,-3.2])      # foot: across, along, up, direction and place, found on his own feet and soles
KH=1.40      # his hands are larger than hers, everything of the hand grows together
def seg(b,na,nb,ja,jb,g):      # one bone: along its length by the ratio, across by g
    F0,F1=fr(nb-na,[0,-1,0]),fr(jb-ja,[0,-1,0]);L=np.linalg.norm(jb-ja)/np.linalg.norm(nb-na);MP[b]=(na,ja,F1@np.diag([L,g,g])@F0.T)
for q in'lr':
    s=1 if q=='l' else -1;u,e,h=(Hn[x+'_'+q] for x in('upperarm','lowerarm','hand'));U,E,W=(H[x+'_'+q] for x in('upperarm','lowerarm','hand'));H['hand_'+q]=W
    seg('upperarm_'+q,u,e,U,E,1.2);seg('lowerarm_'+q,e,h,E,W,1.2);R=fr(W-E,[0,-1,0])@fr(h-e,[0,-1,0]).T;RH[q]=R;MP['hand_'+q]=(h,W,R*KH)
    for n in names:
        if n.endswith('_'+q) and n.split('_')[0] in('thumb','index','middle','ring','pinky'):H[n]=KH*R@(Hn[n]-h)+W;MP[n]=MP['hand_'+q]
    for n,(a,b,t) in dict(upperarm_twist_01=('upperarm','lowerarm',1/3),upperarm_twist_02=('upperarm','lowerarm',2/3),lowerarm_twist_02=('lowerarm','hand',1/3),lowerarm_twist_01=('lowerarm','hand',2/3)).items():H[n+'_'+q]=H[a+'_'+q]*(1-t)+H[b+'_'+q]*t;MP[n+'_'+q]=MP[a+'_'+q]
    MP['clavicle_'+q]=MP['upperarm_'+q]
    s=1 if q=='l' else -1;th,ca,fo,ba=(Hn[x+'_'+q] for x in('thigh','calf','foot','ball'));T,C,F,Q=(H[x+'_'+q] for x in('thigh','calf','foot','ball'))
    seg('thigh_'+q,th,ca,T,C,1.2);seg('calf_'+q,ca,fo,C,F,1.2)
    # foot: turned like his own, his own length, standing on the floor
    a0=np.arctan2(*(ba-fo)[[0,1]]*[1,-1]);a1=FA*s;d=a1-a0;c_,s_=np.cos(d),np.sin(d);rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]);M=rz(a1)@np.diag([FW,FL,F[2]/fo[2]*FZ])@rz(-a0)
    F=np.array([F[0],F[1],fo[2]*M[2,2]]);FO[:2]=SC*[s,1]-F[:2]-(M@(np.r_[SN*[s,1],0]-fo*[1,1,0]))[:2];H['foot_'+q]=F;MP['foot_'+q]=(fo,F+FO,M);H['ball_'+q]=F+FO+M@(ba-fo);MP['ball_'+q]=MP['foot_'+q];seg('calf_'+q,ca,fo,C,F,1.2)
    for n,(a,b,t) in dict(thigh_twist_01=('thigh','calf',1/3),thigh_twist_02=('thigh','calf',2/3),calf_twist_02=('calf','foot',1/3),calf_twist_01=('calf','foot',2/3)).items():H[n+'_'+q]=H[a+'_'+q]*(1-t)+H[b+'_'+q]*t;MP[n+'_'+q]=MP[a+'_'+q]
MP['pelvis']=(Hn['pelvis']*[0,1,1],H['pelvis'],np.diag([1.3,1.3,1.]))
BS=np.load('../n43/base.npz');pn=[str(x) for x in BS['parts']];bn=[str(x) for x in BS['names']]
def part(*ps):
    f=np.isin(BS['FP'],[pn.index(p) for p in ps]);F=BS['F'][f];v=np.unique(F[F>=0]);m=np.full(len(BS['V'])+1,-1);m[v]=np.arange(len(v));return BS['V'][v],np.where(F>=0,m[F],-1),BS['wi'][v],BS['ww'][v],v
def move(V,wi,ww):
    o=np.zeros_like(V);t=np.zeros(len(V))
    for i,b in enumerate(bn):
        w=(ww*(wi==i)).sum(1)
        if w.max()<=0:continue
        b_=b if b in MP else 'pelvis';a,j,M=MP[b_];o+=w[:,None]*((V-a)@M.T+j);t+=w
    return o/t[:,None]
def nbr(F,n):
    e=np.concatenate([np.c_[F[:,i],np.where(F[:,(i+1)%4]>=0,F[:,(i+1)%4],F[:,0])] for i in range(4)]);e=e[(e>=0).all(1)&(e[:,0]!=e[:,1])];G=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();G=((G+G.T)>0).astype(float);return sp.diags(1/np.maximum(G.sum(1).A1 if hasattr(G.sum(1),'A1') else np.asarray(G.sum(1)).ravel(),1))@G
def smooth(G,d,it,w=.6):
    for _ in range(it):d=d+w*(G@d-d)
    return d
# the surface of the old hero that is skin of a limb, without towel, bands and shirt
def piece(pred):return OT[pred(OV[OT].mean(1)).astype(bool)]
def press(V,F,ja,jb,Ts,t0,t1,it=10,fade=.12,twoside=True):
    """points of a limb between t0 and t1 of the bone move away from its axis until they lie on the old skin; what is not seen there follows its neighbours"""
    ax=jb-ja;L=np.linalg.norm(ax);u=ax/L;t=(V-ja)@u/L;c=ja+np.outer(t*L,u);d=V-c;r=np.linalg.norm(d,axis=1);k=(t>t0-.02)&(t<t1+.02)&(r<14);G=nbr(F,len(V));o=np.full(len(V),np.nan);o[k]=ray(OV,Ts,c[k],d[k],'far');bad=~np.isfinite(o)|(np.abs(o-r)>3.2);o[bad]=np.nan
    dl=np.where(np.isfinite(o),o-r,0);w=np.isfinite(o).astype(float)
    for _ in range(it):n=G@(dl*w);m=G@w;w2=np.maximum(w*.999,m);dl=np.where(w>0,.4*dl+.6*np.where(m>0,n/np.maximum(m,1e-9),dl),np.where(m>0,n/np.maximum(m,1e-9),0));w=(w2>1e-6).astype(float)
    g=sm((t-t0)/fade)*sm((t1-t)/fade);return V+nz(d)*(dl*g)[:,None]
FI={};LMAP={}      # which template face and point every face and point comes from
# width and depth of the arm from shoulder to wrist as parts of the arm length, between the three finished heroes: elbow no thinner than the arm over it, the forearm swells right below it, a real wrist
AT=np.array([.30,.45,.60,.75,.90,1.0,1.1,1.2,1.35,1.5,1.65,1.8,1.9,2.0,2.08,2.25]);AWI=np.array([.180,.176,.174,.172,.171,.174,.179,.180,.171,.158,.142,.123,.108,.097,.103,0]);ADE=np.array([.212,.207,.203,.196,.182,.177,.182,.183,.174,.161,.149,.136,.127,.136,.184,0])
# against the length of the limb her arms and legs were as thick as on the three, against her broad shoulders and her height too thin (limbs.py): both rulers count the same
ATH=np.array([1.16,1.17,1.165,1.155,1.145,1.14,1.13,1.115,1.10,1.085,1.09,1.09,1.07,1.04,1.02,1]);AWI=AWI*ATH;ADE=ADE*ATH
LTH=(np.array([.2,.4,.6,.8,1.,1.2,1.4,1.6,1.75,1.9,2.02]),np.array([1.,1.06,1.065,1.10,1.115,1.095,1.10,1.08,1.055,1.05,1.]))
def legthick(V,G):
    from scipy.interpolate import PchipInterpolator as PC
    f=PC(*LTH);V=V.copy()
    for q,s in(('l',1),('r',-1)):
        T0,K0,F0=H['thigh_'+q],H['calf_'+q],H['foot_'+q];m=V[:,0]*s>0;z=V[:,2];t=np.where(z>K0[2],(T0[2]-z)/(T0[2]-K0[2]),1+(K0[2]-z)/(K0[2]-F0[2]));tt=np.arange(.2,2.05,.05);C=[]
        for a in tt:
            w=np.exp(-((t-a)/.045)**2)*m;P=V-0;an=np.arctan2(P[:,1]-(P[:,1]*w).sum()/w.sum(),P[:,0]-(P[:,0]*w).sum()/w.sum());n=w>.2;C.append((V[n].max(0)+V[n].min(0))/2 if n.sum()>5 else [np.nan]*3)
        C=np.array(C);ok=np.isfinite(C[:,0]);C=np.stack([np.interp(tt,tt[ok],C[ok,k]) for k in(0,1)],1)
        for _ in range(3):C[1:-1]=.5*C[1:-1]+.25*(C[2:]+C[:-2])
        n=m&(t>.2)&(t<2.02);k=f(t[n]);c=np.stack([np.interp(t[n],tt,C[:,e]) for e in(0,1)],1);V[n,:2]=c+(V[n,:2]-c)*k[:,None]
    return V
def armshape(V,F,q):
    """round, dent free rings along the bones. Each ring is a soft curve of three waves, the rings change slowly along the arm"""
    from scipy.interpolate import BSpline,PchipInterpolator as PC
    U,E,W=(H[x+'_'+q] for x in('upperarm','lowerarm','hand'));l1,l2=np.linalg.norm(E-U),np.linalg.norm(W-E);L=l1+l2;d1,d2=(E-U)/l1,(W-E)/l2
    # the middle line bends softly at the elbow
    tt=np.linspace(-.2,2.5,271);C=np.where((tt<1)[:,None],U+(tt*l1)[:,None]*d1,E+((tt-1)*l2)[:,None]*d2);K=np.exp(-.5*(np.arange(-30,31)/11.)**2);K/=K.sum();Cs=np.stack([np.convolve(np.pad(C[:,c],30,'reflect',reflect_type='odd'),K,'valid') for c in range(3)],1);TG=nz(np.gradient(Cs,axis=0))
    def loc(V):
        j=cKDTree(Cs).query(V)[1];t=tt[j]+np.einsum('ij,ij->i',V-Cs[j],TG[j])/np.where(tt[j]<1,l1,l2);c=np.stack([np.interp(t,tt,Cs[:,k]) for k in range(3)],1);u=nz(np.stack([np.interp(t,tt,TG[:,k]) for k in range(3)],1));e2=nz(np.cross(u,[0,1,0]));e3=np.cross(u,e2);return t,c,u,e2,e3
    t,c,u,e2,e3=loc(V);x,y=np.einsum('ij,ij->i',V-c,e2),np.einsum('ij,ij->i',V-c,e3);h=np.einsum('ij,ij->i',V-c,u);m=(t>.15)&(t<2.05)&(np.hypot(x,y)<.2*L)
    kn=np.r_[[.1]*4,.45,.75,1.,1.25,1.55,1.85,[2.1]*4];nb=len(kn)-4;Bs=lambda t:BSpline.design_matrix(np.clip(t,.1001,2.0999),kn,3).toarray();ph=np.arctan2(y,x);wv=lambda p:np.stack([np.ones_like(p)]+[f(k*p) for k in(1,2,3) for f in(np.cos,np.sin)],1)
    Ph=(Bs(t)[:,:,None]*wv(ph)[:,None,:]).reshape(len(V),-1);co=np.linalg.lstsq(np.r_[Ph[m],.12*np.eye(Ph.shape[1])],np.r_[np.hypot(x,y)[m],np.zeros(Ph.shape[1])],rcond=None)[0];R=Ph@co
    k=sm((t-.05)/.2)*sm((1.98-t)/.22)*(np.hypot(x,y)<.2*L);r=np.hypot(x,y);f=np.where(k>0,(r*(1-k)+R*k)/np.maximum(r,1e-6),1);x,y=x*f,y*f
    # size of the rings: the fitted ring against the wanted one
    p=np.linspace(0,2*np.pi,72,False);g=[];
    for a in AT[:-1]:
        if a<=1.9:rr=(Bs(np.full(72,a))[:,:,None]*wv(p)[:,None,:]).reshape(72,-1)@co;g.append((np.ptp(rr*np.cos(p)),np.ptp(rr*np.sin(p)),(rr*np.cos(p)).max()+(rr*np.cos(p)).min(),(rr*np.sin(p)).max()+(rr*np.sin(p)).min()))
        else:n=(np.abs(t-a)<.05)&(r<.2*L);g.append((np.ptp(x[n]),np.ptp(y[n]),x[n].max()+x[n].min(),y[n].max()+y[n].min()))
    g=np.array(g);fx,fy=AWI[:-1]*L/g[:,0],ADE[:-1]*L/g[:,1];print('arm',q,'width x',fx.round(2),'depth x',fy.round(2));w=sm((t+.1)/.2);A=np.r_[AT[:-1],2.3,2.6]
    FX,FY,OX,OY=(PC(A,np.r_[a,b_,b_]) (np.clip(t,.3,2.6)) for a,b_ in((fx,1),(fy,1),(g[:,2]/2,0),(g[:,3]/2,0)))
    x2,y2=OX+(x-OX)*(1+(FX-1)*w),OY+(y-OY)*(1+(FY-1)*w);on=t<2.3
    return np.where(on[:,None],c+x2[:,None]*e2+y2[:,None]*e3+h[:,None]*u,V)
def body():
    out={}
    V,F,wi,ww,id_=part('leg');z_=V[:,2];up_=(z_>42)&(z_<43.2);pr=[];nb_=nbr(F,len(V)).tocoo()
    for a,b in zip(nb_.row,nb_.col):
        if up_[a] and up_[b] and a<b:
            d_=V[a]-V[b];o_=(V[a]+V[b])/2-[np.sign(V[a][0])*10.8,-.3,42.6];o_=nz(o_*[1,1,0]);
            if abs(d_@np.cross(o_,[0,0,1]))<.45*np.linalg.norm(d_):pr.append((a,b))
    rt=np.arange(len(V))
    for a,b in pr:
        for x in(a,b):V[x]=(V[a]+V[b])/2
        rt[rt==rt[b]]=rt[a]
    k_,i_=np.unique(rt,return_inverse=True);print('welded',len(V)-len(k_));V,wi,ww=V[k_],wi[k_],ww[k_];F=np.where(F>=0,i_[F],-1);LMAP['leg']=(id_,i_);kf_=np.array([len(set(f[f>=0]))>=3 and not(len(set(f))<4 and (f>=0).all()) for f in F]);FI['leg']=np.where(BS['FP']==pn.index('leg'))[0][kf_];F=F[kf_];G=nbr(F,len(V));
    # weights of the shape change run softly over the knee
    Wm={b:(ww*(wi==i)).sum(1) for i,b in enumerate(bn) if (ww*(wi==i)).any()};bs=list(Wm);M_=smooth(G,np.stack([Wm[b] for b in bs],1),14,.7);foot=np.array([b.startswith(('foot','ball')) for b in bs]);o=np.zeros_like(V)
    hold=(np.stack([Wm[b] for b in bs],1)[:,foot].sum(1)>.5);M_[hold]=np.stack([Wm[b] for b in bs],1)[hold]
    for j,b in enumerate(bs):a,q,M=MP[b if b in MP else 'pelvis'];o+=M_[:,j:j+1]*((V-a)@M.T+q)
    V=o/M_.sum(1)[:,None]
    leg=lambda s:piece(lambda c:np.isin(COMP,[5,6])&(c[:,0]*s>1)&(c[:,2]<66)&(c[:,2]>9))
    for q,s in(('l',1),('r',-1)):
        m=V[:,0]*s>0;T=leg(s);A0,B0=H['calf_'+q],H['foot_'+q];V=np.where(m[:,None],press(V,F,A0,B0,T,-.12,.98),V)
    # thickness along the leg: the template is thicker over the knee than his old leg. A smooth line of mean radius takes its place
    for q,s in(('l',1),('r',-1)):
        zz=np.arange(12,70,2.);ax=lambda z:np.where(np.asarray(z)[:,None]>H['calf_'+q][2],H['thigh_'+q]+(H['calf_'+q]-H['thigh_'+q])*((H['thigh_'+q][2]-np.asarray(z))/(H['thigh_'+q][2]-H['calf_'+q][2]))[:,None],H['calf_'+q]+(H['foot_'+q]-H['calf_'+q])*((H['calf_'+q][2]-np.asarray(z))/(H['calf_'+q][2]-H['foot_'+q][2]))[:,None])
        an=np.linspace(0,2*np.pi,24,False);Tn=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];Tn=Tn[(V[Tn][:,:,0]*s>-.5).all(1)]
        def mr(VV,TT,z,m):c=ax(np.full(24,z));d=np.c_[np.cos(an),np.sin(an),0*an];t=ray(VV,TT,c,d,m);t=t[np.isfinite(t)&(t<13)];return np.sqrt((t**2).mean()) if len(t)>14 else np.nan
        old=np.array([mr(OV,leg(s),z,'far') if z<62 else np.nan for z in zz]);new=np.array([mr(V,Tn,z,'far') for z in zz]);g=np.interp(zz,zz[np.isfinite(old)],old[np.isfinite(old)]);
        if q=='l':print('leg radius old',old.round(1).tolist(),'new',new.round(1).tolist())
        from scipy.interpolate import PchipInterpolator as PC
        tg=np.where(np.isfinite(old),old,new);k_=tg/new;k_=np.convolve(np.pad(k_,1,'edge'),[.25,.5,.25],'valid');k_=np.where(zz>66,k_[np.argmin(np.abs(zz-64))],k_);k_=k_*(1-.06*np.exp(-((zz-25)/10)**2)+.07*sm((zz-46)/8));m=(V[:,0]*s>0)&(V[:,2]>15)&(V[:,2]<67);f=np.interp(V[m,2],zz,k_);c=ax(V[m,2]);V[m]=c+(V[m]-c)*np.c_[f,f,np.ones(len(f))]
    zk=np.exp(-((V[:,2]-43.5)/5)**2)[:,None]
    for _ in range(8):V=V+.45*zk*(G@V-V)
    # both legs exactly the same: the mean of a point and its partner
    k=cKDTree(V*mir).query(V);p=k[1];ok=k[0]<1.2;V=np.where(ok[:,None],(V+V[p]*mir)/2,V);
    # her shorts are short: the fork of the legs goes up under them
    b_=np.exp(-(V[:,0]/7.5)**2);f_=np.interp(V[:,2],[50,61.5,82],[50,73,82]);V[:,2]+=b_*(np.where((V[:,2]>50)&(V[:,2]<80),f_,V[:,2])-V[:,2]);k_=sm((V[:,2]-50)/6)*sm((82-V[:,2])/8)
    for _ in range(8):V=V+.45*k_[:,None]*(G@V-V);V=V-.46*k_[:,None]*(G@V-V)
    # the knee as on the first three heroes: narrowest just below the joint, the calf begins lower and goes back slowly, the thigh stays on the bone line
    _t=np.r_[-.60,-.40,-.30,-.20,-.10,0,.05,.10,.20,.30,.40,.50,.62];_g=lambda *a:PC(_t,np.array(a,float))
    KW=_g(1,1,.99,.99,.985,.98,.945,.90,.89,.93,.97,1,1);KD=_g(1,.99,.97,.98,.99,1,.985,.96,.945,.97,1,1,1);KY=_g(0,.5,.75,.6,.2,-.15,-.55,-.75,-.60,-.30,-.05,0,0);KX=_g(0,.35,.4,.3,.05,-.2,-.25,-.25,-.2,-.1,0,0,0)
    for q,s in(('l',1),('r',-1)):
        T0,K0,F0=H['thigh_'+q],H['calf_'+q],H['foot_'+q];m=(V[:,0]*s>0);z=V[m,2];t=np.where(z>K0[2],-(z-K0[2])/(T0[2]-K0[2]),(K0[2]-z)/(K0[2]-F0[2])).clip(-.6,.62);c=np.where((z>K0[2])[:,None],K0+(T0-K0)*(-t)[:,None],K0+(F0-K0)*t[:,None])
        # the middle of the ring at every height, so a ring shrinks about itself
        cy=np.interp(t,[-.6,-.3,-.1,0,.1,.2,.3,.5,.62],[-.5,-1.5,0,1.4,2.5,3.1,3.3,2.9,2.7]);o=c[:,1]+cy;V[m,1]=o+(V[m,1]-o)*KD(t)+KY(t);V[m,0]=c[:,0]+(V[m,0]-c[:,0])*KW(t)+s*KX(t)
    V=legthick(V,G)
    out['leg']=(V,F,wi,ww)
    for q,s in(('l',1),('r',-1)):
        V,F,wi,ww,_=part('arm_'+q);V=move(V,wi,ww);T=piece(lambda c:np.isin(COMP,[3,4])&(c[:,0]*s>20)&(c[:,2]>84));U,E,W=(H[x+'_'+q] for x in('upperarm','lowerarm','hand'));V=press(V,F,U,E,T,.3,1.1,14,.3);T=piece(lambda c:np.isin(COMP,[3,4])&(c[:,0]*s>28)&(c[:,2]>74));V=press(V,F,E,W,T,-.1,.9,14,.4);V=armshape(V,F,q);out['arm_'+q]=(V,F,wi,ww)
        V,F,wi,ww,_=part('sole_'+q);out['sole_'+q]=(move(V,wi,ww),F,wi,ww)
    V,F,wi,ww,_=part('strap');out['strap']=(move(V,wi,ww),F,wi,ww);return out
if __name__=='__main__':
    from mj import out
    D=body();VV=[];FF=[];C=[];of=0;col=dict(leg=(.85,.62,.47),arm_l=(.85,.62,.47),arm_r=(.85,.62,.47))
    for p,(V,F,_,_) in D.items():VV.append(V);FF.append(np.where(F>=0,F+of,-1));C.append(np.tile(col.get(p,(.45,.36,.31)),(len(V),1)));of+=len(V)
    out('f1.json',np.concatenate(VV),np.concatenate(FF),np.concatenate(C))
    for q in'lr':
        V=D['arm_'+q][0]
    gi=lambda V,j,u,h=.8:(lambda P:(lambda a:np.linalg.norm(np.diff(np.r_[a,a[:1]],axis=0),axis=1).sum())(P[np.argsort(np.arctan2(P[:,1]-P[:,1].mean(),P[:,0]-P[:,0].mean()))]))((lambda k:np.c_[(V[k]-j)@nz(np.cross(u,[0,1,0])),(V[k]-j)@nz(np.cross(np.cross(u,[0,1,0]),u))])(np.abs((V-j)@u)<h))
    print({k:H[k].round(1).tolist() for k in('hand_l','foot_l','ball_l','calf_l')})
