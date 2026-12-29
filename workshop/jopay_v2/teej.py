"""Jopay's tee as ONE clean net of quads on her ORIGINAL shirt: 48 columns round the body, a ring of 32 for each sleeve, the collar slides off the left shoulder.
returns V,F and named rings. The torso skin uses the same net idea (bodyj.py)"""
from fitj import *
import collections
from scipy.interpolate import CubicSpline
cl_=np.load('cls.npz');P_=OV[OT[cl_['fk']]].mean(1)
def yellow():
    from PIL import Image
    I=np.array(Image.open('old/site/a.png').convert('RGB')).astype(float)/255;h,w=I.shape[:2];u=Z['uv0'][Z['T0']][cl_['fk']].mean(1);t=I[np.clip((1-u[:,1]%1)*h,0,h-1).astype(int),np.clip((u[:,0]%1)*w,0,w-1).astype(int)];return (t[:,0]>.55)&(t[:,1]>.45)&(t[:,2]<.4)&(np.abs(P_[:,0])<13)&(P_[:,1]<-6)
SH=OT[cl_['fk']][(cl_['fp']>.4)|yellow()]
# collar, front middle first, then to her left
CP=np.array([[0,-5.0,129.0],[4.5,-5.6,127.6],[9,-6,127.0],[14,-5.2,127.0],[18.3,-1.9,128.2],[20.4,3.2,130.0],[18.2,7.4,132.0],[13.5,9.7,133.7],[8,10.7,134.7],[0,11.1,135.2],[-6,10.4,135.6],[-10,7.2,135.9],[-11.4,2.2,135.6],[-10.2,-2.6,133.4],[-6.8,-4.9,131.0],[-3.4,-5.1,129.9]])
from scipy.interpolate import splprep,splev
_tk,_=splprep(np.r_[CP,CP[:1]].T,s=3.,per=1);CP=np.array(splev(np.linspace(0,1,40,False),_tk)).T
def curve(P,t):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))];return CubicSpline(s,np.r_[P,P[:1]],bc_type='periodic')(np.asarray(t)%1*s[-1])
def orient2(V,F,want):
    E=collections.defaultdict(list)
    for i,f in enumerate(F):
        for x,y in zip(f,np.roll(f,-1)):E[tuple(sorted((x,y)))].append((i,x,y))
    fl=np.zeros(len(F),int);st=[0];fl[0]=1
    while st:
        i=st.pop();f=F[i][::fl[i]]
        for x,y in zip(f,np.roll(f,-1)):
            for k,u,v in E[tuple(sorted((x,y)))]:
                if k!=i and fl[k]==0:fl[k]=-1 if (u,v)==(x,y) else 1;st.append(k)
    assert (fl!=0).all();F=np.array([f[::s] for f,s in zip(F,fl)]);c=V[F].mean(1);n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);return F if (n*want(c)).sum()>0 else F[:,::-1]
N=48;NH=24;C0,C1=8,16;HR=8;side=lambda c:min(c%N,N-c%N)
AX={q:nz(H['lowerarm_'+q]-H['upperarm_'+q]) for q in 'lr'}
def ringdir(q):
    s=1 if q=='l' else -1;u=AX[q];a=nz(np.array([-u[2]*0+u[2]*-1*s*1.,0,abs(u[0])]));a=nz(np.array([s*abs(u[2]),0,abs(u[0])]));b=nz(np.cross(u,a));b*=np.sign(b[1]) if b[1] else 1;return a,b      # up across the arm, and backward
def sleeve_ring(q,t,ra,rb,n=32,dc=(0,0)):
    """ring round the arm, starts in front below (row 0 of the front edge) ... order: like the hole: bottom front->up front side is made by the caller. angle 0 = top, grows to the back"""
    a,b=ringdir(q);c=H['upperarm_'+q]+AX[q]*t+a*dc[0]+b*dc[1];th=np.arange(n)*2*np.pi/n;return c+np.outer(np.cos(th)*ra,a)+np.outer(np.sin(th)*rb,b)
def net(prof,rows,top,ntop,zhole,ring0,sl):
    """prof(a,z)->point of the trunk; rows: heights below the arm; top: function(c)->end point; ring0(q): 32 points of the hole; sl: list of rings per sleeve"""
    V=[];F=[];lab=[]
    def add(p,l):V.append(np.asarray(p,float));lab.append(l);return len(V)-1
    nr=len(rows);R0=nr-1;Rn=R0+HR+ntop;P=np.full((Rn+1,N),-1);T=np.array([top(c) for c in range(N)]);an=lambda c:side(c)*np.pi/NH*(1 if c<=NH else -1)
    hr={q:ring0(q) for q in 'lr'}      # angle 0 top, to the back
    def hp(q,k):return hr[q][k%32]
    for r in range(nr):
        for c in range(N):P[r,c]=add(prof(an(c),rows[r]),'grid')
    for c in range(N):
        s=side(c);q='l' if c<=NH else 'r'
        for r in range(R0+1,Rn+1):
            i=r-R0
            if C0<s<C1 and i<HR:continue
            b=np.array(V[P[R0,c]]);t=T[c]
            if C0<=s<=C1:      # beside and above the hole: the ring itself
                if i<=HR:
                    if s==C0:k=32-4-(HR-i)      # front side: from below (20) to above (28)
                    elif s==C1:k=4+(HR-i)
                    else:k=(s-12)
                    p=hp(q,k)
                else:
                    e=hp(q,s-12);f=(i-HR)/ntop;p=e*(1-f)+t*f;p=p+[0,0,1.2*np.sin(np.pi*f)*0]
            else:
                w=i/(HR+ntop);p=b*(1-w)+t*w;p[1]=b[1]+(t[1]-b[1])*w**2.2
            P[r,c]=add(p,'col' if r==Rn else 'grid')
    for r in range(Rn):
        for c in range(N):
            d=(c+1)%N;s,e=sorted((side(c),side(d)))
            if C0<=s and e<=C1 and R0<=r<R0+HR:continue
            F.append([P[r,c],P[r,d],P[r+1,d],P[r+1,c]])
    rg={'hem':P[0],'collar':P[Rn],'P':P}
    for q in 'lr':
        col=lambda s:(s if q=='l' else (N-s)%N)
        ids=[]
        for k in range(32):
            kk=(k+16)%32-16      # -16..15
            if -4<=kk<=4:ids.append(P[R0+HR,col(12+kk)])
            elif 4<kk<12:ids.append(P[R0+HR-(kk-4),col(C1)])
            elif -12<kk<-4:ids.append(P[R0+HR-(-kk-4),col(C0)])
            else:ids.append(P[R0,col(C1-(kk-12) if kk>0 else C0+(-kk-12))])
        pr=ids;rg['hole_'+q]=np.array(ids)
        for j,(t,ra,rb,dc) in enumerate(sl):
            X=sleeve_ring(q,t,ra,rb,32,dc);now=[add(X[k],'cuff' if j==len(sl)-1 else 'sleeve') for k in range(32)];F+=[[pr[k],pr[(k+1)%32],now[(k+1)%32],now[k]] for k in range(32)];pr=now
        rg['cuff_'+q]=np.array(pr)
    V=np.array(V);F=np.array(F);lab=np.array(lab);F=orient2(V,F,lambda c:c-np.c_[0*c[:,0],0*c[:,0]+1,np.minimum(c[:,2],110)]);return V,F,lab,rg
def radii(TV,TT,zs,cy,n=96,cap=24):
    a=np.arange(n)*2*np.pi/n;R=[]
    for z in zs:
        d=np.c_[np.sin(a),-np.cos(a),0*a];o=np.c_[0*a,np.full(n,cy),np.full(n,z)];r=ray(TV,TT,o,d,'near');r[r>cap]=np.nan;k=np.isfinite(r);r=np.interp(a,a[k],r[k],period=2*np.pi);r=(r+r[(-np.arange(n))%n])/2;f=np.fft.rfft(r);f[6:]=0;R.append(np.fft.irfft(f,n))
    R=np.array(R)
    for _ in range(3):R[1:-1]=.25*R[:-2]+.5*R[1:-1]+.25*R[2:]
    return a,R
CYT=1.0
def tee():
    from stick import stick
    zs=np.arange(80,112.1,2.);a,R=radii(OV,SH,zs,CYT,cap=22)
    from scipy.interpolate import RegularGridInterpolator as RG
    f=RG((zs,np.r_[a,2*np.pi]),np.c_[R,R[:,:1]],bounds_error=False,fill_value=None);prof=lambda t,z:np.array([np.sin(t)*(r:=float(f([[np.clip(z,80,112),t%(2*np.pi)]])[0])),CYT-np.cos(t)*r,z])
    HE=lambda c:80.6+.5*np.cos(c*2*np.pi/N)*-1
    rows=np.linspace(80.6,110.5,15);SL=[(3.6,8.2,8.3,(0,.3)),(5.4,7.7,7.9,(0,.3)),(7.2,7.2,7.5,(0,.3)),(9.0,6.8,7.1,(0,.3)),(10.8,6.5,6.8,(0,.3))]
    tt=np.linspace(0,1,1000,False);CC=curve(CP,tt);an=np.arctan2(CC[:,0],-(CC[:,1]-3))      # column c meets the collar at an even share of its length, front and back middle stay in the middle
    sL=lambda c:c/N;
    s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CC,axis=0),axis=1))];bk=np.argmin(np.where(CC[:,1]>5,np.abs(CC[:,0]),99));tb=tt[bk]
    top=lambda c:curve(CP,c/NH*tb if c<=NH else tb+(c-NH)/NH*(1-tb))
    V,F,lab,rg=net(prof,rows,top,4,110.5,lambda q:sleeve_ring(q,2.0,8.7,8.7,32,(0,.3)),SL)
    G=nbr(F,len(V));fx=np.isin(lab,['col']);low=np.zeros(len(V),bool);low[rg['hem']]=True;V0=V.copy();cuff=lab=='cuff'
    CR=[(rg['collar'],1),(rg['cuff_l'],1),(rg['cuff_r'],1),(rg['hem'],1)]
    def tens(V):
        """edges only slide along themselves"""
        D=G@V-V
        for l,_ in CR:q=V[l];D[l]=(np.roll(q,1,0)+np.roll(q,-1,0))/2-q
        return D
    for it in range(50):
        D=tens(V);D[fx]=0;V=V+.5*D*np.where(cuff,.0,1.)[:,None]
        if it%5==4 or it>40:V=stick(V,F,OV,SH,(~fx&~cuff).astype(float),rounds=1,reach=6 if it<30 else 3,even=2,both=False)
        V[low,2]=80.8
    V=stick(V,F,OV,SH,(~fx).astype(float),rounds=6,reach=3,even=2,both=False);V[low,2]=80.8
    for _ in range(3):D=tens(V);D[fx]=0;V=V+.3*D
    # rows over the hem go up evenly: none may lie under the edge
    Pr=rg['P'];K_=6
    for r in range(1,K_):V[Pr[r]]=V[Pr[0]]*(1-r/K_)+V[Pr[K_]]*(r/K_)
    # the hem hangs free: below the ribs the outline goes on straight, both sides alike, without the dent of the bag and without curling under
    for _ in range(2):V=np.where((V[:,2]<104)[:,None]&(lab!='cuff')[:,None],V*.5+.5*hang(V),V)
    k=sm((93-V[:,2])/5)[:,None];V=V*(1-k)+hang(V)*k
    m=(V[:,2]<104)&(V[:,2]>81.5)&(lab=='grid')
    for _ in range(4):V=np.where(m[:,None],V+.4*(G@V-V),V)
    return V,F,lab,rg
_a=None
def hang(V):
    global _a
    if _a is None:
        zs=np.arange(88,108.1,2.);a,R=radii(OV,SH,zs,CYT,cap=22);g=np.fft.rfft(R,axis=1);g[:,5:]=0;_a=(a,zs,np.fft.irfft(g,96))
    a,zs,R=_a;t=np.arctan2(V[:,0],-(V[:,1]-CYT))%(2*np.pi);z=V[:,2]
    from scipy.interpolate import RegularGridInterpolator as RG
    r=RG((zs,np.r_[a,2*np.pi]),np.c_[R,R[:,:1]])(np.c_[np.clip(z,88,108),t])+np.clip(88-z,0,9)*.10;return np.c_[np.sin(t)*r,CYT-np.cos(t)*r,z]
if __name__=='__main__':
    from mj import out
    V,F,lab,rg=tee();print(V.shape,F.shape);np.savez('tee.npz',V=V,F=F,lab=lab,**rg)
    D=body();VV=[V,D['arm_l'][0],D['arm_r'][0]];FF=[F,D['arm_l'][1],D['arm_r'][1]];o=np.cumsum([0]+[len(v) for v in VV]);out('t1.json',np.concatenate(VV),np.concatenate([np.where(f>=0,f+k,-1) for f,k in zip(FF,o)]),np.repeat([[.5,.25,.62],[.75,.55,.42],[.75,.55,.42]],[len(v) for v in VV],0))
