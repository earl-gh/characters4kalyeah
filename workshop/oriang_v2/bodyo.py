"""puts Oriang together: closed body inside the clothes, edges of the shirt, purple collar and sleeves, sash, bag and strap, and all weights -> parts.pkl"""
import clotho as K
from clotho import *
from scipy import ndimage as nd
def caps(P):
    V,F,wi,ww=P['leg'][:4];VV=[];FF=[];WI=[];WW=[];o=0
    for l in loops(F):
        if len(l)<40:continue
        l=np.array(l);n=len(l);p=V[l];d=np.linalg.norm(p[:,None]-p[None],axis=2);i,j=np.unravel_index(d.argmax(),d.shape);l=np.roll(l,-i);p=V[l];a=1;b=n-1;f=[[0,1,n-1,-1]]
        while b-a>1:
            if b-a==2:f.append([a,a+1,b,-1]);break
            f.append([a,a+1,b-1,b]);a+=1;b-=1
        f=np.array(f);k=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])[:,2].sum()
        if k>0:f=np.array([[x for x in g[::-1] if x>=0]+[-1]*int((g<0).sum()) for g in f])
        VV.append(p);FF.append(np.where(f>=0,f+o,-1));WI.append(wi[l]);WW.append(ww[l]);o+=n
    return np.concatenate(VV),np.concatenate(FF),np.concatenate(WI),np.concatenate(WW)
def hips(P,NT):
    U,L=P['chest'],P['leg'];tu=[l for l in loops(U[1]) if len(l)==30][0];tl=max(loops(L[1]),key=lambda l:L[0][l][:,2].mean());M=len(tl);N=len(tu)
    def order(l,V):
        l=np.array(l);k=np.where(V[l][:,1]<V[l][:,1].mean())[0];k=k[np.argmin(np.abs(V[l][k,0]))];l=np.roll(l,-k);return l if V[l[len(l)//4],0]>0 else np.roll(l[::-1],1)
    tu,tl=order(tu,U[0]),order(tl,L[0]);A,B=U[0][tu],L[0][tl];ta=lambda P:(lambda a:(a-a[0])%(2*np.pi))(np.arctan2(P[:,0],-(P[:,1]-P[:,1].mean())));Kn=4
    at=lambda t:np.stack([np.interp(t,np.r_[ta(A),2*np.pi],np.r_[A[:,k],A[0,k]]) for k in range(3)],1);A2=at(np.maximum.accumulate(ta(B)));V=[*B];row=[np.arange(M)]
    for r in range(1,Kn):t=r/Kn;row.append(np.arange(len(V),len(V)+M));V+=list(B*(1-t)+A2*t)
    ia=np.arange(len(V),len(V)+N);V+=list(A);V=np.array(V,float);F=[[row[r][j],row[r][(j+1)%M],row[r+1][(j+1)%M],row[r+1][j]] for r in range(Kn-1) for j in range(M)]
    i=j=0;pa,pb=np.r_[ta(A),2*np.pi],np.r_[np.maximum.accumulate(ta(B)),2*np.pi];lo=row[-1]
    while i<N or j<M:
        if i<N and j<M and abs(pa[i+1]-pb[j+1])<.12:F.append([lo[j],lo[(j+1)%M],ia[(i+1)%N],ia[i]]);i+=1;j+=1
        elif j>=M or (i<N and pa[i+1]<pb[j+1]):F.append([lo[j%M],ia[(i+1)%N],ia[i],-1]);i+=1
        else:F.append([lo[j],lo[(j+1)%M],ia[i%N],-1]);j+=1
    F=np.array(F);fx=np.zeros(len(V),bool);fx[row[0]]=True;fx[ia]=True;G=nbr(F,len(V));c0=V[F[:,:3]].mean(1);n0=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if (n0*(c0-[0,0,0])*[1,1,0]).sum()<0:F=np.array([[x for x in f[::-1] if x>=0]+[-1]*int((f<0).sum()) for f in F])
    D=dense(*torsoW(V,0.,1.));D[row[0]]=dense(L[2],L[3])[tl];D[ia]=dense(U[2],U[3])[tu];free=~fx
    for _ in range(10):D=np.where(fx[:,None],D,.5*D+.5*(G@D))
    return V,F,*top4(D)
def ring_strip(L,closed=True):R=len(L);C=len(L[0]);return np.concatenate(L),grid_f(R,C,closed)
SV_=ST_=None
def pcollar(S):
    """the undershirt shows as a narrow purple band inside the cream collar, with a rolled edge that lies on the neck"""
    t=np.linspace(0,1,56,False);C=curve(CP,t);rows=[];o_=[(.10,-1.9,1.5),(.28,-.8,1.0),(.55,.05,.45),(.95,.62,.12),(1.25,.86,0),(1.52,.80,-.05),(1.60,.45,-.02),(1.45,-.1,.0)]
    dn=1-.55*sm((C[:,1]+4)/7)
    for out_,up,_ in o_:rows.append(purple(C,(out_*1.0)*np.ones((len(C),1))*dn[:,None]+.05,0)+np.c_[0*t,0*t,up*np.ones(len(t))*(.8+.2*dn)])
    if S is not None:      # the edge lies on her skin: neck and top of the shoulder
        SV,ST=S;k_=lambda X,off:(lambda r:r[0]+r[1]*np.asarray(off))(near(X,SV,ST));e0=rows[0];mid=C;inn=purple(C,.95*dn[:,None]+.15,0);a=k_(inn,.62);a[:,2]+=.1
        for _ in range(4):a=.5*a+.25*(np.roll(a,1,0)+np.roll(a,-1,0))
        q,n,_e=near(a,SV,ST);h=((a-q)*n).sum(1);a=a+n*np.maximum(.42-h,0)[:,None];nn=nz(n+[0,0,.25]);w=nz(a-C-nn*((a-C)*nn).sum(1)[:,None]);cn=nz(near(C-w*.8,SV_,ST_)[1]);b0=near(C-w*1.3,SV_,ST_)[0]-cn*.75;b1=near(C-w*.35,SV_,ST_)[0]-cn*.32;b2=C+(a-C)*.45+nn*.16
        rows=[b0,b1,b2,a-w*.10+nn*.06,a+w*.16-nn*.02,a+w*.20-nn*.26,a-w*.05-nn*.42,a-w*.7-nn*.40]
    V,F=ring_strip(rows);F=F if (lambda n,c:(n*(c-[0,0,100])).sum())(np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]),V[F].mean(1))>0 else F[:,::-1];s=np.linalg.norm(np.roll(C,-1,0)-C,axis=1);u=np.r_[0,np.cumsum(s)];st=[0,1.1,2.0,2.7,3.1,3.4,3.8,4.3];U=grid_uv(len(rows),len(t),u,st)
    F0=grid_f(len(rows),len(t));
    if (F[0]!=F0[0]).any():U=U[:,::-1]
    return V,F,U
def psleeve(q,A):
    """long sleeve pushed up over the elbow: rolls of cloth lie behind each other, deepest inside the bend. It lies on the arm"""
    U0,E,W0=(H[x+'_'+q] for x in('upperarm','lowerarm','hand'));l1,l2=np.linalg.norm(E-U0),np.linalg.norm(W0-E);d1,d2=(E-U0)/l1,(W0-E)/l2;s=1 if q=='l' else -1
    tt=np.linspace(0,2,401);C=np.where((tt<1)[:,None],U0+(tt*l1)[:,None]*d1,E+((tt-1)*l2)[:,None]*d2);C=np.stack([nd.gaussian_filter1d(C[:,k],16,mode='nearest') for k in range(3)],1);TG=nz(np.gradient(C,axis=0));AV,AT=A[0],tri(A[1]);n=36;th=np.arange(n)*2*np.pi/n
    rows=[];prof=[(t,None) for t in np.linspace(.40,1.17,44)];cs=[]
    for i,(t,_) in enumerate(prof):
        c=np.array([np.interp(t,tt,C[:,k]) for k in range(3)]);u=nz(np.array([np.interp(t,tt,TG[:,k]) for k in range(3)]));e2=nz(np.cross([0,1,0],u));e2*=np.sign(e2[2]);e3=np.cross(u,e2);e3*=np.sign(e3[1]);D=np.outer(np.cos(th),e2)+np.outer(np.sin(th),e3)
        r=ray(AV,AT,np.tile(c,(n,1)),D,'far');r=np.where(np.isfinite(r)&(r<9),r,np.nan);r=np.where(np.isfinite(r),r,np.nanmean(r) if np.isfinite(r).any() else 4.4);f=np.fft.rfft(r);f[4:]=0;r=np.fft.irfft(f,n)
        x=t-.055*np.cos(th+.5*s)-.02*np.sin(2*th+1.);b=sm((x-.62)/.3);fo=np.sin(2*np.pi*(x-.4)/.128+.9*np.sin(th*1+.7*s)+.5*np.sin(2*th+2*s))
        lo=.75*(1-.25*b)+b*(.60+.68*np.where(fo>0,np.abs(fo)**.75,-.62*np.abs(fo)**1.5)+.16*np.sin(3*th+t*20))
        e=sm((t-1.09)/.08);lo=lo*(1-e)+.42*e;rows.append(c+D*(r+lo)[:,None]);cs.append(r)
    c_,D_=c,D
    rows.append(c+D*(r+.10)[:,None]+u*.12);rows.append(c+D*(r+.04)[:,None]-u*.7);F=grid_f(len(rows),n);V=np.concatenate(rows);k=(np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]])*(V[F].mean(1)-np.repeat([np.mean(r_,0) for r_ in rows[:-1]],n,0))).sum(1)
    st=np.r_[0,np.cumsum([np.linalg.norm(a-b,axis=1).mean() for a,b in zip(rows,rows[1:])])];UV=grid_uv(len(rows),n,np.arange(n+1)*(2*np.pi*5.2/n),-st)
    if k[:n*30].sum()<0:F=F[:,::-1];UV=UV[:,::-1]
    M=dense(A[2],A[3]);kd,i=cKDTree(AV).query(V,k=6);w=1/(kd+.2)**2;w/=w.sum(1)[:,None];M=(M[i]*w[...,None]).sum(1);G=nbr(F,len(V))
    for _ in range(3):M=.5*M+.5*(G@M)
    return V,F,*top4(M),UV
def build():
    B_=body();HV,HF=HD['V'],HD['F'];SV0,SF0,lab=shirt();SV0=folds(SV0,SF0,lab);NT=len(SV0);n0=nrmv(SV0,SF0);T0=tri(SF0)
    # skin under the shirt: the shirt goes in by its air, beside the neck her own skin
    IN=SV0-n0*np.where(np.isin(lab,['sleeve','cuff']),1.6,1.25)[:,None];_T=OT[(COMP==0)];_c=OV[_T].mean(1);_T=_T[(_c[:,2]<116.5)&(_c[:,2]>108)&(np.hypot(_c[:,0],_c[:,1])<10)];OI=np.r_[IN,OV];TS=np.r_[T0,_T+len(IN)]
    V,F,lb,ne,arm=upper(HV,HF,{q:B_['arm_'+q][:2] for q in 'lr'},OI,TS);V,HV=neckjoin(V,F,HV,HF,ne);HD['V']=HV
    IXb=np.array([IX.get(b,-1) for b in bn]);wi,ww=bodyW(V,F,lb,ne,arm,B_,(HD['wi'],HD['ww']))
    for q in 'lr':
        A=list(B_['arm_'+q]);w2=np.array([[IX.get(bn[i],0) for i in r] for r in A[2]]);D=dense(w2,A[3]);U,E_=H['upperarm_'+q],H['lowerarm_'+q];X=(A[0]-U)@nz(E_-U);s=1 if q=='l' else -1;a=sm((X+4.4)/11.)*sm((A[0][:,0]*s*UX-13.5)/5.);nr=X<11;DU=np.zeros_like(D);DU[:,IX['clavicle_'+q]]=.66;DU[:,IX['spine_05']]=.34;D=np.where(nr[:,None],D*a[:,None]+DU*(1-a)[:,None],D);A[2],A[3]=top4(D);B_['arm_'+q]=tuple(A);ib,ia=arm[q];wi[ib],ww[ib]=A[2][ia],A[3][ia]
    A=list(B_['leg']);A[2]=np.maximum(IXb[A[2]],0);B_['leg']=tuple(A);P={'chest':(V,F,wi,ww),**B_}
    # shirt: weights from the skin at shoulder and sleeve, from the spine below. Its edges turn in
    SV=np.r_[V,B_['arm_l'][0],B_['arm_r'][0]];SK=np.r_[dense(wi,ww),dense(*B_['arm_l'][2:4]),dense(*B_['arm_r'][2:4])];V2,F2=SV0,SF0
    for l in(RG_['collar'],RG_['cuff_l'],RG_['cuff_r'],RG_['hem']):V2,F2=lip(V2,F2,l,-n0[l]*(1.2 if l is RG_['collar'] else 1.7),.22,.9 if l is RG_['collar'] else 1.5)
    F2=orient2(V2,F2,lambda c:c-np.c_[0*c[:,0],0*c[:,0],np.minimum(c[:,2],100)]);TW=dense(*torsoW(V2,0.,1.));k=sm((V2[:,2]-84)/9);M=TW*(1-k)[:,None]+ride(V2,F2,SV,SK,k);G=nbr(F2,len(V2))
    for _ in range(4):M=.5*M+.5*(G@M)
    # the ribs under the arm belong to the chest
    ar=[IX['upperarm_l'],IX['upperarm_r']];fa=.14+.86*sm((V2[:,2]-86)/10);isl_=np.r_[np.isin(lab,['sleeve','cuff']),np.zeros(len(V2)-NT,bool)];d_,near_i=cKDTree(SV0).query(V2);isl_=np.isin(lab,['sleeve','cuff'])[near_i];sl_=sm((np.linalg.norm(0*V2,axis=1)))
    M[:,ar]*=np.where(isl_,1,fa)[:,None];sb=[IX[b] for b in SPN];M/=np.maximum(M.sum(1),1e-9)[:,None]
    for _ in range(3):M=.5*M+.5*(G@M)
    P['tank']=(V2,F2,*top4(M/M.sum(1)[:,None]));cl=(SV0,T0)
    def follow(X,FX):      # what lies on the shirt moves with the shirt
        d,i=cKDTree(V2[:NT]).query(X,k=5);w=1/(d+.3)**2;w/=w.sum(1)[:,None];return top4((M[:NT][i]*w[...,None]).sum(1))
    for nm in('chest',):A=list(P[nm]);A[0]=tuck(A[0],A[1],cl,.42,~np.isin(lb,['neck','arml','armr']),8,-1,4.);P[nm]=tuple(A)
    for q in 'lr':
        A=list(P['arm_'+q]);X=(A[0]-H['upperarm_'+q])@AXJ[q];A[0]=tuck(A[0],A[1],cl,1.0,X<9.0,6,-1,5.);ib,ia=arm[q];P['chest'][0][ib]=A[0][ia];P['arm_'+q]=tuple(A)
    P['pants']=pants();P['skA']=skirt('A');P['skB']=skirt('B');SKI=dict(A=P['skA'][5],B=P['skB'][5]);P['skA']=P['skA'][:5];P['skB']=P['skB'][:5]
    A=list(P['leg']);py=(P['pants'][0],tri(P['pants'][1][:(9*44+2*28*14)]));P['hips']=hips(P,NT);P['leg_cap']=caps(P)
    global SV_,ST_;SV_,ST_=SV0,T0;SKN=(np.r_[V,HV],np.r_[tri(F),tri(HF)+len(V)]);SKN=(SKN[0],SKN[1][(SKN[0][SKN[1]].mean(1)[:,2]<121)]);SKN[0][:len(V)]=P['chest'][0];v,f,u=pcollar(SKN);nk=dense(wi,ww);P['pcol']=(v,f,*follow(v,f),u)
    for q in 'lr':P['psl_'+q]=psleeve(q,P['arm_'+q])
    v,f,u,SA=sash((SV0,SF0));P['sash']=(v,f,*follow(v,f),u);r=rope((SV0,SF0));P['rope']=r[:5];return P,dict(NT=NT,SKI=SKI,SA=SA,PI=K.PI,lab=lab,RG=RG_,ROPEC=r[5],SEAMS=dict(neck=ne,arm=arm))
if __name__=='__main__':
    P,X=build();pickle.dump(dict(P=P,H=H,RH=RH,MP=MP,FI=FI,LMAP=LMAP,KH=KH,names=names,HV=HD['V'],**X),open('parts.pkl','wb'));P['head']=(HD['V'],HD['F']);show(P,'c1.json')
    print({k:len(v[0]) for k,v in P.items()})
