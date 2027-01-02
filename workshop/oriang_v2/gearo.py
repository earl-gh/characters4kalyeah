"""Oriang's black bag a little behind the right hip, and its strap: from the left shoulder in front down under the sash, on the back over the sash. Adds bag and strap to parts.pkl"""
import pickle,sys
from clotho import *
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
W_,H_,D_=11.8,12.4,5.6      # size of the bag in cm
ANG=np.radians(-116.);TILT=np.radians(7.)
def bagmesh():
    """soft leather box: body, a lid that comes over the top and down in front, a press stud, two loops with rings for the strap, all with real thickness. x along her hip, -y away from her, z up"""
    VV=[];FF=[];UU=[];tag=[];o=0;u0=0
    def add(V,F,U,t):
        nonlocal o;VV.append(V);FF.append(np.where(F>=0,F+o,-1));UU.append(U);tag.extend([t]*len(F));o+=len(V)
    def sect(z,off=0,p=4.2,n=48):      # outline of the body at a height -1..1
        a=np.arange(n)*2*np.pi/n;e=np.maximum(1-np.abs(z)**5.,.02)**.2;wx=(W_/2+off)*(1-.035*z)*e*(1+.02*np.sin(3*z));dy=(D_/2+off)*(1-.16*z)*e*(1.0+.12*(1-z*z));c,s=np.cos(a),np.sin(a);r=(np.abs(s/wx)**p+np.abs(c/dy)**p)**(-1/p);return np.c_[s*r,-c*r,np.full(n,z*(H_/2))]
    zs=np.array([-.985,-.96,-.9,-.8,-.66,-.5,-.33,-.15,.03,.2,.37,.53,.68,.81,.9,.96,.985]);n=48;R=[sect(z) for z in zs];b=R[0].copy()*[.72,.6,1];b[:,2]-=.12;t=R[-1].copy()*[.72,.6,1];t[:,2]+=.1;bb=b*[.35,.3,1];tt=t*[.35,.3,1];R=[bb,b]+R+[t,tt];V=np.concatenate(R);F=grid_f(len(R),n);st=np.r_[0,np.cumsum([np.linalg.norm(x-y,axis=1).mean() for x,y in zip(R,R[1:])])];per=np.r_[0,np.cumsum(np.linalg.norm(np.roll(R[9],-1,0)-R[9],axis=1))];U=grid_uv(len(R),n,per,st)
    # both ends closed: strips across
    def cap(r,rev):
        i0=r*n;f=[];
        for k in range(n//2-1):f.append([i0+k,i0+k+1,i0+n-2-k,i0+n-1-k])
        f=np.array(f);return f[:,::-1] if rev else f
    c=[cap(0,False),cap(len(R)-1,True)]
    k=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);s=(k*V[F].mean(1)).sum()
    if s<0:F=F[:,::-1];U=U[:,::-1]
    for f,zz in zip(c,(-1,1)):
        g=np.cross(V[f[:,2]]-V[f[:,0]],V[f[:,3]]-V[f[:,1]])[:,2].sum()
        if g*zz<0:f=f[:,::-1]
        F=np.r_[F,f];U=np.r_[U,V[f][:,:,:2]*[1,1]+[50,20*zz]]
    # soft dents, it is worn: belly sinks a little
    V[:,2]-=.35*np.exp(-(V[:,0]/4.)**2)*sm((-V[:,2]-3)/3);add(V,F,U,0)
    # lid: from the back edge over the top down the front; rounded lower corners
    m=22;v=np.linspace(0,1,17);x=np.linspace(-1,1,m);th=.34;L=[]
    topz=H_/2
    for j,vv in enumerate(v):
        row=[]
        for xi in x:
            w=W_/2+.20;X=xi*w;drop=6.9*(1-.16*np.abs(xi)**6);s=vv*(D_+1.0+drop)-.0
            y0=D_/2*.86+.30;yf=-(D_/2+.42)
            if s<.6:Y,Z=y0,topz-1.05+s
            else:
                s2=s-.6;L1=D_*.93+.4
                if s2<L1:f=s2/L1;Y=y0+(yf*.93-y0)*f;Z=topz-.45+.72*np.sin(np.pi*min(f*1.0,1))**.55*1.0
                else:d=s2-L1;Y=yf*.93-.34*sm(np.array(d/2.2))-.22*np.sin(min(d/6.5,1)*np.pi)-.04*d*0;Z=topz-.45-d
            e=np.abs(xi)**8;Z-=.55*e*(1 if s<D_+1 else .0);Y+=.42*e*(1 if Y<0 else -1)*(s>.6);row.append([X*(1-.02*(vv)),Y,Z])
        L.append(row)
    L=np.array(L)
    for _ in range(2):L[1:-1]=.5*L[1:-1]+.25*(L[2:]+L[:-2]);L[:,1:-1]=.6*L[:,1:-1]+.2*(L[:,2:]+L[:,:-2])
    r=len(v);out=L.reshape(-1,3);Fo=np.array([[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j] for i in range(r-1) for j in range(m-1)]);n_=nrmv(out,Fo);cc=out-[0,0,0]
    if (n_*cc).sum()<0:n_=-n_;Fo=Fo[:,::-1]
    inn=out-n_*th;V=np.r_[out,inn];K=len(out);bo=[i for i in range(m)]+[i*m+m-1 for i in range(1,r)]+[(r-1)*m+j for j in range(m-2,-1,-1)]+[i*m for i in range(r-2,0,-1)];bo=np.array(bo);nb=np.roll(bo,-1);Fe=np.stack([bo,nb,nb+K,bo+K],1);g=np.cross(V[Fe[:,2]]-V[Fe[:,0]],V[Fe[:,3]]-V[Fe[:,1]]);cen=out.mean(0);cn=V[Fe].mean(1);dr=cn-cen
    # direction of the edge: away from the middle of the lid along its surface
    nb_=n_[bo];dr=dr-nb_*(dr*nb_).sum(1)[:,None]
    if (g*dr).sum()<0:Fe=Fe[:,::-1]
    out2=out.copy();out2[bo]-=n_[bo]*.10;V[:K]=out2;F=np.r_[Fo,Fo[:,::-1]+K,Fe];sv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L[:,m//2],axis=0),axis=1))];uv=np.stack([np.tile(x*W_/2,r),np.repeat(sv,m)],1);per=np.r_[0,np.cumsum(np.linalg.norm(out[nb]-out[bo],axis=1))];UE=np.stack([np.c_[per[:-1],0*per[1:]],np.c_[per[1:],0*per[1:]],np.c_[per[1:],0*per[1:]+th],np.c_[per[:-1],0*per[1:]+th]],1)
    if (Fe[0]!=np.array([bo[0],nb[0],nb[0]+K,bo[0]+K])).any():UE=UE[:,::-1]
    add(V,F,np.concatenate([uv[Fo]+[100,0],uv[Fo[:,::-1]]+[130,0],UE+[160,0]]),1);front=L[-3,m//2]
    # press stud
    sp=[(.0,.34),(.34,.32),(.52,.22),(.60,.06),(.60,-.10)];q=16;a=np.arange(q)*2*np.pi/q;P=[np.array([front+[0,-.12,.55]+np.array([np.cos(x)*rr,-hh,np.sin(x)*rr]) for x in a]) for rr,hh in sp[1:]];V=np.concatenate([P[0]*0+0*P[0]]+[]) if 0 else np.concatenate(P);F=grid_f(len(P),q);cp=np.array([[k,k+1,q-2-k,q-1-k] for k in range(q//2-1)]);F=np.r_[F,cp];k=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);ce=V.mean(0)+[0,.4,0];F=np.array([f if (kk*(V[f].mean(0)-ce)).sum()>0 else f[::-1] for f,kk in zip(F,k)]);add(V,F,V[F][:,:,[0,2]]*1.+[180,0],2)
    # loops at both upper ends, each a short tab with a ring
    A=[]
    for s in(1,-1):
        p0=np.array([s*(W_/2-.05),0,topz-2.7]);pts=np.array([p0+[0,0,-1.0],p0+[s*.28,0,0],p0+[s*.36,0,1.4],p0+[s*.42,0,2.7],p0+[s*.20,0,3.3]]);C=np.array([np.interp(np.linspace(0,4,12),np.arange(5),pts[:,k]) for k in range(3)]).T;Nn=np.tile([s*1.,0,0],(12,1));V,F,U=band(C,Nn,1.7,.24);add(V,F,U+[190,10*s],3);c=p0+[s*.42,0,3.2]
        t=np.arange(18)*2*np.pi/18;ring_=c+np.c_[0*t,np.cos(t)*1.05,np.sin(t)*.72+.35];tg=nz(np.roll(ring_,-1,0)-np.roll(ring_,1,0));e=np.tile([1.,0,0],(18,1));b_=np.cross(tg,e);w=np.arange(7)*2*np.pi/7;V=np.concatenate([ring_+e*np.cos(x)*.15+b_*np.sin(x)*.15 for x in w]);F=np.array([[j*18+i,j*18+(i+1)%18,((j+1)%7)*18+(i+1)%18,((j+1)%7)*18+i] for j in range(7) for i in range(18)]);k=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);cm=ring_[F[:,0]%18]
        if (k*(V[F].mean(1)-cm)).sum()<0:F=F[:,::-1]
        add(V,F,V[F][:,:,[1,2]]+[200,10*s],2);A.append(c+[0,0,1.0])
    return np.concatenate(VV),np.concatenate(FF),np.concatenate(UU),np.array(tag),A
def resample(C,n):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];t=np.linspace(0,s[-1],n);return np.stack([np.interp(t,s,C[:,k]) for k in range(3)],1),s[-1]
if __name__=='__main__':
    Q=pickle.load(open('parts.pkl','rb'));P=Q['P'];NT=Q['NT'];TV,TF=P['tank'][:2];TF=TF[(TF<NT).all(1)];TT=tri(TF)
    BV,BF,BU,BT,A=bagmesh();o_=np.array([np.sin(ANG),-np.cos(ANG),0]);ex=np.array([o_[1],-o_[0],0]);ex=np.cross([0,0,1.],o_)*-1      # local -y looks away from her
    Rb=np.stack([np.cross(-o_,[0,0,1.]),-o_,[0,0,1.]],1);assert np.linalg.det(Rb)>.99,np.linalg.det(Rb);c,s=np.cos(TILT),np.sin(TILT);Rb=Rb@np.array([[c,0,s],[0,1,0],[-s,0,c]])
    # it leans on shirt and skirt: moved out until nothing of it is inside
    all_=np.r_[P['tank'][0],P['skA'][0],P['rope'][0]];zc=70.6;r=20.
    for _ in range(60):
        cen=o_*r+[0,CY-.3,zc];L=(all_-cen)@Rb;ins=(np.abs(L[:,0])<W_/2)&(np.abs(L[:,2])<H_/2)&(L[:,1]<D_/2+.25)&(L[:,1]>-6)
        if not ins.any():break
        r+=.15
    print('bag',cen.round(1),'out',round(r,2));wp=lambda p:np.asarray(p)@Rb.T+cen;A=[wp(a) for a in A];A.sort(key=lambda a:a[1]);AF_,AB=A      # front ring and back ring
    # strap: ground is shirt in front, shirt and sash behind
    SV,SF=P['sash'][0],tri(P['sash'][1]);GV,GT=np.r_[TV,SV],np.r_[TT,SF+len(TV)]
    fr=np.array([[9.4,1.4,117.2],[10.0,-4.,113.8],[7.4,-10.4,107.4],[3.0,-13.,101.2],[-2.6,-13.8,94.2],[-8.0,-13.4,88.0],[-13.0,-9.2,82.8]]);bk=np.array([[9.4,1.4,117.2],[10.2,6.,114.4],[8.0,10.4,108.0],[3.2,13.2,100.0],[-2.4,14.2,91.8],[-8.6,13.4,84.2],[-13.6,10.6,79.0]])
    C=np.r_[[AF_],fr[::-1],bk[1:],[AB]];sp_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];C=CubicSpline(sp_,C)(np.linspace(0,sp_[-1],400));n=120;C,L=resample(C,n);u=np.linspace(0,1,n);front=u<.5
    def lift(X,gap,it=1):
        for _ in range(it):
            for m,V,T in((front,TV,TT),(~front,GV,GT)):
                q,nn,ed=near(X[m],V,T);d=((X[m]-q)*nn).sum(1);l=np.linalg.norm(X[m]-q,axis=1);Y=X[m];w=(d<gap)&(l<5);X=X.copy();X[m]=Y+nn*np.where(w,gap-d,0)[:,None]
        return X
    X=C.copy();mid=sm((u-.12)/.08)*sm((.88-u)/.08)
    for it in range(90):      # pulled tight: it goes the short way and lies on what is under it
        Y=X.copy();Y[1:-1]=.5*X[1:-1]+.25*(X[2:]+X[:-2]);Y[0],Y[-1]=C[0],C[-1]
        # along the body it keeps its way
        keep=C-Y;q,nn,_=near(X,GV,GT);keep=keep-nn*(keep*nn).sum(1)[:,None];X=lift(Y+.12*keep,.17)
    X=lift(X,.17,3);q,Nn,_=near(X,GV,GT);far=sm((np.linalg.norm(X-q,axis=1)-1)/3)[:,None];Nn=nz(Nn*(1-far)+nz((X-[0,CY,0])*[1,1,0])*far)
    for _ in range(10):Nn[1:-1]=nz(2*Nn[1:-1]+Nn[2:]+Nn[:-2])
    V,F,U=band(X,Nn,1.75,.26);V=V.reshape(n,8,3)
    for j in range(8):
        V[:,j]=lift(V[:,j],.06 if j>4 or j==0 else .2,2)
    V=V.reshape(-1,3);print('strap length',round(L,1));D_t=dense(*P['tank'][2:4]);d,i=cKDTree(TV[:NT]).query(V,k=5);w=1/(d+.3)**2;w/=w.sum(1)[:,None];M=(D_t[:NT][i]*w[...,None]).sum(1);P['strap_b']=(V,F,*top4(M),U)
    # the sash lies over the strap in front: it is lifted there, softly
    A_=list(P['sash']);sv=A_[0].copy();q,nn,_=near(sv,TV,TT);sf=V[np.repeat(front,8)];kt=cKDTree(sf);nw=Q['SA']['nw'];j=np.arange(len(sv))%nw;G=nbr(A_[1],len(sv));up=np.zeros(len(sv))
    for rd in range(4):
        cur=sv+nn*up[:,None];d,i=kt.query(cur,k=6);t_=((cur[:,None]-sf[i])*nn[:,None]);t_=t_.sum(-1);lat=np.sqrt(np.maximum(d**2-t_**2,0));need=np.where(lat<1.7,np.where((j>1)&(j<nw-2),.24,.10)[:,None]-t_,0).max(1);need=np.where((sv[:,1]<CY),np.maximum(need,0),0);up=up+need
        for _ in range(3):up=np.maximum(up,.88*(G@up))
    for _ in range(2):up=np.maximum(up,.5*up+.5*(G@up))
    A_[0]=sv+nn*up[:,None];P['sash']=tuple(A_);print('sash lifted',up.max().round(2))
    BW=wp(BV);P['bag']=(BW,BF,np.tile([IX['bag_root'],0,0,0],(len(BW),1)),np.tile([1.,0,0,0],(len(BW),1)),BU);Q['BAG']=dict(cen=cen,R=Rb,tag=BT,AF=AF_,AB=AB,size=(W_,H_,D_),X=X,N=Nn,n=n)
    # the trousers stay inside both skirts at rest too: in the deep valleys of the folds they give way
    V=P['pants'][0].copy();c=np.array([0,-.6]);ang=lambda p:np.arctan2(p[:,0]-c[0],-(p[:,1]-c[1]));rad=lambda p:np.hypot(p[:,0]-c[0],p[:,1]-c[1]);lim=np.full(len(V),1e9);n_=len(V)
    for k in('skB','skA'):
        S=P[k][0];sa,sr=ang(S),rad(S);lo=S[:,2].min()-.6
        for i in range(n_):
            if V[i,2]<lo:continue
            d=np.abs(np.angle(np.exp(1j*(sa-ang(V[i:i+1])[0]))))*sr;m=(d<1.1)&(np.abs(S[:,2]-V[i,2])<2.2)
            if m.any():lim[i]=min(lim[i],sr[m].min()-.45)
    r=rad(V);f=np.minimum(1,lim/r);print('trousers moved in under the skirts:',int((f<1).sum()),'points, most %.2f cm'%((1-f)*r).max());V[:,:2]=c+(V[:,:2]-c)*f[:,None];P['pants']=(V,)+tuple(P['pants'][1:])
    pickle.dump(Q,open('parts.pkl','wb'));P['head']=(Q['HV'],HD['F']);show(P,'c1.json')
    # places at the hip: bag against pouch
    sys.path.append('../n43');import bag as BG;g=BG.hang(P['rope'][0],float((P['rope'][0][:,1].min()+P['rope'][0][:,1].max())/2),-66.);d=cKDTree(BW).query(g['v'])[0];print('air between pouch and bag',d.min().round(2));from mj import out
    VV=[g['v']];T=np.c_[g['T'],-np.ones(len(g['T']),int)];import json
    show(dict(P,berry=(g['v'],T)),'c2.json')
