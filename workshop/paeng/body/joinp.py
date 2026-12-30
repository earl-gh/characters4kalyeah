"""second half of the body: limbs on the original skin, sando and shorts on the original cloth, neck closed to the head, weights"""
import pickle,sys
from bodyp import *
from clo import *
exec(open('lp.py').read())
OV0=OV;H2=np.load('h2.npz',allow_pickle=True);HV,HF,HL=H2['V'].copy(),H2['F'],H2['lab']
CL=OT[OL==2];SK=OT[(OL==0)|(OL==13)]
sk=lambda s:OT[OL==(13 if OV[OT[OL==13]][...,0].mean()*s>0 else 0)]
# ---- arms and legs on his own skin
for q,s in(('l',1),('r',-1)):
    V,F,W,U,_=PT['arm_'+q];u,e,h=H['upperarm_'+q],H['lowerarm_'+q],H['hand_'+q];d1,d2=nz(e-u),nz(h-e);t1=(V-u)@d1;t2=(V-e)@d2;k=sm((t1-6)/8)*sm((np.linalg.norm(h-e)*.97-t2)/6)
    PT['arm_'+q][0]=stick(V,F,OV,sk(s),k,rounds=6,even=4,both=False,amount=.7)
V,F,W,U,_=PT['leg'];z=V[:,2];LG=CL[(OV[CL].mean(1)[:,2]<46)&(OV[CL][:,:,2].max(1)<47.5)]
PT['leg'][0]=stick(V,F,OV,LG,sm((z-13)/4)*sm((39-z)/5),rounds=6,even=4,amount=.7)
V=PT['leg'][0];d,i=cKDTree(V*mir).query(V);PT['leg'][0]=np.where((d<1.3)[:,None],(V+V[i]*mir)/2,V)
# both arms equal
V=PT['arm_l'][0];Vr=PT['arm_r'][0];d,i=cKDTree(Vr*mir).query(V);print('arm sides differ',d.max().round(2),np.median(d).round(3))
# rings that parts share stay one: chest and hips take the points of arms and legs
def share(a,b):
    A,B_=PT[a],PT[b];d,i=cKDTree(B['V'][A[4]]).query(B['V'][B_[4]]);m=d<.03;B_[0][m]=A[0][i[m]];return m
SM={}
for a,b in(('arm_l','chest'),('arm_r','chest'),('leg','hips'),('chest','hips'),('leg','leg_cap')):m_=share(a,b);SM[a,b]=m_;print(a,b,m_.sum())
# ---- sando
V,F,W,U,_=PT['tank'];NT=I['nt'];TF=F[(F<NT).all(1)];n0=V[:NT].copy()
hem=n0[:,2]<82;zt=np.array([76.5,82.]);lo=[l for l in loops(TF)];hl=lo[int(np.argmin([V[l][:,2].mean() for l in lo]))]
a=np.arctan2(n0[:,0],-(n0[:,1]-2));ha=np.arctan2(V[hl][:,0],-(V[hl][:,1]-2));o=np.argsort(ha);hz=np.interp(a,ha[o],V[hl][o,2],period=2*np.pi);want=75.2+.7*np.sin(a/2)**2
n0[:,2]=np.where(n0[:,2]<86,86-(86-n0[:,2])*(86-want)/(86-hz),n0[:,2])
fr_=sm((2-n0[:,1])/4);n0[:,2]-=fr_*5.2*(1-sm((np.abs(n0[:,0])-6.3)/5.2))*sm((n0[:,2]-100)/18)
side=sm((np.abs(n0[:,0])-12.5)/2.5);n0[:,2]-=1.0*side*sm((n0[:,2]-98)/8)*sm((118-n0[:,2])/6)
C2=CL[OV[CL].mean(1)[:,2]>74.3];bd=np.unique(np.concatenate(lo));fr1=np.ones(NT,bool);fr1[bd]=False;G=nbr(TF,NT)
for _ in range(3):
    n0=stick(n0,TF,OV,C2,1.0*np.where(np.isin(np.arange(NT),np.concatenate([l for l in lo if l is not hl])),.0,1)*(1-.75*sm((n0[:,2]-108)/6)*sm((np.abs(n0[:,0])-9)/3)),rounds=4,even=4)
    for _ in range(4):n0=np.where(fr1[:,None],n0+.4*(G@n0-n0),n0)
for l in lo:
    for _ in range(14):q=n0[l];q=q+.55*((np.roll(q,1,0)+np.roll(q,-1,0))/2-q);n0[l]=q-.56*((np.roll(q,1,0)+np.roll(q,-1,0))/2-q)
for _ in range(3):n0=np.where(fr1[:,None],n0+.4*(G@n0-n0),n0)
q_=1-.065*sm((87-n0[:,2])/12);n0[:,0]*=q_;n0[:,1]=2+(n0[:,1]-2)*np.where(n0[:,1]>2,q_-.03*sm((87-n0[:,2])/12),q_*.5+.5)      # the hem hangs straight, it does not flare
d,i=cKDTree(n0*mir).query(n0);n0=np.where((d<1.5)[:,None],(n0+n0[i]*mir)/2,n0)
# ---- neck: rows from the 30 points of the chest to the 36 points of the head
h1=np.load('h1.npz');E1=catmull(h1['V'],h1['F'])[2];from walk import walk,topo
L,s_=walk(h1['F'],855,724);assert s_=='closed';ed=lambda a,b:E1[(min(a,b),max(a,b))];loop=[];
for a_,b_ in zip(L,L[1:]+L[:1]):loop+=[a_,ed(a_,b_)]
loop=np.array(loop);lset=set(loop.tolist());vf=collections.defaultdict(list)
for i,f in enumerate(HF):
    for x in f:
        if x>=0:vf[int(x)].append(i)
seed=int(np.argmin(np.where(HL=='skin',HV[:,2],1e9)));st=[seed];seen={seed};kill=set()      # everything below the ring goes
while st:
    a_=st.pop()
    for i in vf[a_]:
        kill.add(i)
        for y in HF[i]:
            y=int(y)
            if y>=0 and y not in lset and y not in seen:seen.add(y);st.append(y)
print('head faces cut',len(kill));keep=np.array([i not in kill for i in range(len(HF))]);TOV,TOF=H2['OV'],H2['TO'];NK=TOF[TOV[TOF].mean(1)[:,2]<140]
V,F,W,U,_=PT['chest'];V=V.copy();ring=np.arange(252,282);bad=np.zeros(len(V),bool);bad[:14]=True;bad[282:298]=True;Fc=F[~bad[F].any(1)]
ang=lambda P:np.arctan2(P[:,0],-(P[:,1]-P[:,1].mean()));hp=HV[loop];ha=ang(hp);k0=int(np.argmin(np.abs(ha)));lp=np.roll(loop,-k0);lp=lp if HV[lp[3],0]>0 else np.roll(lp[::-1],1);hp=HV[lp]
rp=V[ring];ra=ang(rp);k0=int(np.argmin(np.abs(ra)));rg=np.roll(ring,-k0);rg=rg if V[rg[3],0]>0 else np.roll(rg[::-1],1);rp=V[rg]
cu=lambda P,m:np.stack([np.interp(np.arange(m)/m,np.arange(len(P)+1)/len(P),np.r_[P[:,c],P[:1,c]]) for c in range(3)],1)
base=cu(rp,36);rows=[];n=len(V);R=4
for r in range(1,R):
    t=r/R;P=base*(1-t)+hp*t;rows.append(np.arange(n,n+36));V=np.r_[V,P];n+=36
hid=np.arange(n,n+36);V=np.r_[V,hp];rows.append(hid);Fn=[]
a,b=0,0;A,Bq=rg,rows[0]      # 30 to 36, six triangles, spread evenly
for j in range(36):
    i0=int(np.floor(j*30/36+.5));i1=int(np.floor((j+1)*30/36+.5));q=[A[i0%30],A[i1%30],Bq[(j+1)%36],Bq[j]];Fn.append(q if i1!=i0 else [A[i0%30],Bq[(j+1)%36],Bq[j],-1])
for x,y in zip(rows,rows[1:]):Fn+=[[x[j],x[(j+1)%36],y[(j+1)%36],y[j]] for j in range(36)]
Fn=np.array(Fn);t=Fn[2];nq=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]);c=V[t[:3]].mean(0)
if nq@(c-[0,2,c[2]])<0:Fn=np.array([[f[1],f[0],f[3],f[2]] if f[3]>=0 else [f[1],f[0],f[2],-1] for f in Fn])
f0=Fc[0];Fch=np.r_[Fc,Fn];fix=np.zeros(len(V),bool);fix[hid]=True;bad=np.r_[bad,np.zeros(len(V)-len(bad),bool)];fix[:458]|=SM['arm_l','chest']|SM['arm_r','chest'];fix[:30+14]|=False;m0=np.zeros(len(V),bool)
z=V[:,2];up=sm((z-112)/6)*(~fix);
G=nbr(Fch,len(V));V0=V.copy();TG=(np.r_[TOV],NK)
for _ in range(10):V=np.where(fix[:,None],V,V+.5*(up*(np.abs(V[:,0])<14))[:,None]*(G@V-V))
inner=up*(1-sm((np.abs(V[:,0])-9.5)/3))
for _ in range(3):
    V=stick(V,Fch,TOV,NK,inner*(~bad),rounds=4,even=3)
    for _ in range(3):V=np.where(fix[:,None],V,V+.35*up[:,None]*(G@V-V))
V=np.where(bad[:,None],V0,V)
# ---- weights of neck and head
def neckW(P):
    h=P[:,2]-129-.44*(P[:,1]+3.4);f=sm((-P[:,1]-4.6)/2.4)*sm((P[:,2]-128.5)/2);W=np.zeros((len(P),len(names)));kn=[-9,-3,2.0,8.0];b=['spine_05','neck_01','neck_02','head']
    for i,n_ in enumerate(b):
        l=sm((h-kn[i-1])/(kn[i]-kn[i-1])) if i else 1;r=1-sm((h-kn[i])/(kn[i+1]-kn[i])) if i<3 else 1;W[:,IX[n_]]=l*r*(1-f)
    W[:,IX['head']]+=f;return W
WH=neckW(HV);WH[HL!='skin']=0;WH[HL!='skin',IX['head']]=1;Gh=nbr(HF,len(HV))
for _ in range(4):WH=.5*WH+.5*(Gh@WH)
WH[lp]=neckW(HV[lp])
Wc=np.r_[W,neckW(V[458:])];nw=neckW(V);k=sm((V[:,2]-118)/9)*(1-sm((np.abs(V[:,0])-8)/4));k[458:]=1;Wc=Wc*(1-k)[:,None]+nw*k[:,None];fw=fix.copy();Gc=nbr(Fch,len(V))
for _ in range(5):Wc=np.where(fw[:,None],Wc,.5*Wc+.5*(Gc@Wc))
Wc[hid]=WH[lp]
V,Fch,m_,Wc=(lambda r:(r[0],r[1],r[2],r[3]))(drop_loose(V,Fch,Wc));PT['chest']=[V,Fch,Wc,None,None];hid=m_[hid]
hv,hf,hm,hW,hL=drop_loose(HV,HF[keep],WH,HL);lp=hm[lp]
HX=dict(V=hv,F=hf,W=hW,lab=hL,m=hm,loop=lp);print('head',len(hv),len(hf),'seam gap',np.abs(hv[lp]-V[hid]).max())
# straps, neckline and armholes lie on the skin, half a centimetre of cloth over it
V,F,W,U,_=PT['tank'];G=nbr(TF,NT);c=PT['chest'];SV=np.r_[c[0],PT['arm_l'][0],PT['arm_r'][0]];o1=len(c[0]);o2=o1+len(PT['arm_l'][0]);SF=np.r_[tri(c[1]),tri(PT['arm_l'][1])+o1,tri(PT['arm_r'][1])+o2]
SF=SF[(SV[SF][:,:,2].min(1)>100)&(np.abs(SV[SF][:,:,0]).max(1)<21)]
k_=sm((n0[:,2]-111)/7);isb=np.zeros(NT,bool);isb[np.concatenate([l for l in lo if l is not hl])]=True
ke=np.maximum(k_,np.where(isb,sm((n0[:,2]-104)/4),0))
for it in range(18):
    q,n_,ed_=near(n0,SV,SF);n_=nz(n_);dd=((n0-q)*n_).sum(1);mvv=(.42-dd);D=n_*(np.clip(mvv,-1.2,1.2)*ke*(np.linalg.norm(n0-q,axis=1)<6))[:,None]
    n0=n0+.6*D
    if it<9:n0=np.where((fr1&(n0[:,2]>104))[:,None],n0+.35*(G@n0-n0),n0)
# the bound edges settle on the skin, on top of the shoulder most, so no corner stands up and no dark gap opens
for it in range(8):
    q,n_,ed_=near(n0,SV,SF);n_=nz(n_);dd=((n0-q)*n_).sum(1);on=sm((n0[:,2]-110)/8);D=n_*(np.clip((np.where(isb,.10,.38)-dd),-1.,.6)*on)[:,None];n0=n0+.6*D
d,i=cKDTree(n0*mir).query(n0);n0=np.where((d<1.5)[:,None],(n0+n0[i]*mir)/2,n0)
nn=normals(n0,TF);V2=n0;F2=TF
lp0=len(V)-NT
# turned in edges: the same two rows as before, laid new
old=IV[PT['tank'][4]];d,i=cKDTree(old[bd]).query(old[NT:]);own=bd[i]
X=np.r_[n0,np.zeros((lp0,3))]
row1=np.zeros(lp0,bool)
FL=F[(F>=NT).any(1)];nb=[None]*lp0
for f in FL:
    g=[x for x in f if x>=0]
    if any(x<NT for x in g):
        for x in g:
            if x>=NT:row1[x-NT]=True
E=collections.defaultdict(set)
for f in FL:
    g=[int(x) for x in f if x>=0]
    for x,y in zip(g,g[1:]+g[:1]):E[x].add(y);E[y].add(x)
par=np.zeros(lp0,int)
for k in np.where(row1)[0]:par[k]=[y for y in E[k+NT] if y<NT][0]
for k in np.where(~row1)[0]:y=[y for y in E[k+NT] if y>=NT and row1[y-NT]][0];par[k]=par[y-NT]
Lb=G@n0;back=np.zeros((lp0,3))
bs=set(bd.tolist());vn=collections.defaultdict(set)
for f in TF:
    g=[int(x) for x in f if x>=0]
    for x,y in zip(g,g[1:]+g[:1]):vn[x].add(y);vn[y].add(x)
inn=np.array([nz(np.mean([n0[y] for y in vn[p] if y not in bs] or [n0[p]],0)-n0[p]) for p in par]);nr=nn[par]
X[NT:]=np.where(row1[:,None],n0[par]-nr*.30+inn*.10,n0[par]-nr*.42+inn*1.25)
PT['tank'][0]=X
CT=(X[:NT],tri(TF));
q,n_,_e=near(PT['chest'][0],*CT);
low_=min(loops(PT['chest'][1]),key=lambda l:PT['chest'][0][l][:,2].mean());lq=PT['chest'][0][low_];q,n_,_e=near(lq,*CT);dd=((lq-q)*n_).sum(1);lq2=lq-n_*np.maximum(1.3+dd,0)[:,None]
d_,i_=cKDTree(PT['hips'][0]).query(lq);PT['hips'][0][i_[d_<.05]]=lq2[d_<.05];PT['chest'][0][low_]=lq2;print('ring in',(d_<.05).sum(),len(low_))
c=PT['chest'];mk=np.ones(len(c[0]),bool);mk[hid]=False;bdc=np.unique(np.concatenate([l for l in loops(c[1])]));mk[bdc]=False;
for _ in range(2):c[0]=tuck(c[0],c[1],CT,.75-.37*sm((c[0][:,2]-113)/8),mk&(c[0][:,2]<131),10,-1,7.)
hp_=PT['hips'];hm_=np.ones(len(hp_[0]),bool);hm_[np.concatenate(loops(hp_[1]))]=False;hp_[0]=tuck(hp_[0],hp_[1],CT,1.4,hm_&(hp_[0][:,2]>78),10,-1,9.)
pickle.dump(dict(PT=PT,HX=HX,H=H,MP=MP,RH=RH,KH=KH,NT=NT),open('b1.pkl','wb'))
from vj import vj
def show(fn,skip=(),head=True):
    col=dict(tank=(.30,.42,.25),shorts=(.08,.15,.38),sole_l=(.4,.4,.4),sole_r=(.4,.4,.4),strap=(.15,.32,.2));VV=[];FF=[];C=[];o=0
    for p,x in PT.items():
        if p in skip:continue
        VV.append(x[0]);FF.append(np.where(x[1]>=0,x[1]+o,-1));C.append(np.tile(col.get(p,(.52,.33,.22)),(len(x[0]),1)));o+=len(x[0])
    if head:VV.append(hv);FF.append(np.where(hf>=0,hf+o,-1));C.append(np.tile((.52,.33,.22),(len(hv),1)))
    V=np.concatenate(VV);F=np.concatenate(FF);k=np.unique(V.round(3),axis=0,return_inverse=True)[1].ravel();nn=normals(V,F);s=np.zeros((k.max()+1,3));np.add.at(s,k,nn);vj(fn,V,F,np.concatenate(C),n=nz(s)[k])
if __name__=='__main__':show('b2.json',('shorts',))
