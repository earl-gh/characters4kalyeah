"""Oriang's clothes as clean nets of quads, sizes read off her ORIGINAL clothes and the sheet: cream shirt, purple collar and pushed up sleeves, trousers with a rolled cuff, two skirt layers, plaid sash, strap, rope.
Every part also gets its flat place U in cm (corner by corner), so the paint can be drawn in cm of cloth"""
from ct import *
import pickle
rng=np.random.default_rng(5)
HD=dict(np.load('headj.npz',allow_pickle=True));CY=.2
def sup(a,f,b,s,p=2.35):      # closed outline: front, back, side
    sn,cs=np.sin(a),np.cos(a);h=np.where(cs>0,f,b);return (np.abs(sn/s)**p+np.abs(cs/h)**p)**(-1/p)
def grid_f(R,C,closed=True,off=0):
    r,c=np.meshgrid(np.arange(R-1),np.arange(C if closed else C-1),indexing='ij');d=(c+1)%C;return np.stack([r*C+c,r*C+d,(r+1)*C+d,(r+1)*C+c],-1).reshape(-1,4)+off
def grid_uv(R,C,u,v,closed=True):      # u: per row array of C+1 (closed) values, v: R values or R x C+1
    r,c=np.meshgrid(np.arange(R-1),np.arange(C if closed else C-1),indexing='ij');r,c=r.ravel(),c.ravel();u=np.broadcast_to(u,(R,np.shape(u)[-1]));v=np.broadcast_to(np.asarray(v,float).reshape(R,-1),(R,u.shape[1]));g=lambda a,b:np.stack([u[a,b],v[a,b]],-1);return np.stack([g(r,c),g(r,c+1),g(r+1,c+1),g(r+1,c)],1)
def nrmv(V,F):
    n=np.zeros_like(V);T=tri(F);k=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);[np.add.at(n,T[:,i],k) for i in range(3)];return nz(n)
# ---------------------------------------------------------------- shirt
ZT=np.array([71.0,72.3,74,76,78,80.5,84,88,94,100,106,112]);SF=np.array([14.3,15.3,15.5,14.9,14.2,14.2,14.0,13.7,13.2,12.5,11.2,9.8]);SB=np.array([12.6,13.5,13.6,12.9,12.0,11.8,11.5,11.5,12.0,12.4,12.0,10.5]);SS=np.array([14.8,15.9,16.0,15.4,14.6,14.6,14.6,14.5,14.7,15.0,15.0,14.5])
_f,_b,_s=(PC(ZT,x) for x in(SF,SB,SS))
def shr(a,z):z=np.clip(z,71,112);return sup(a,_f(z),_b(z),_s(z))
def on(a,z,off=0):a,z=np.broadcast_arrays(np.asarray(a,float),np.asarray(z,float));r=shr(a,z)+off;return np.stack([np.sin(a)*r,CY-np.cos(a)*r,z],-1)
CP=np.array([[0,-7.3,111.0],[2.6,-6.7,111.5],[5.2,-4.9,112.9],[7.1,-1.6,114.9],[7.5,1.6,116.0],[6.4,4.7,115.9],[3.6,6.7,115.2],[0,7.3,114.9]]);CP=np.r_[CP,CP[1:-1][::-1]*[-1,1,1]]
def purple(P,out,up):      # the same ring, moved to the neck and up
    c=np.array([0,.2,0]);d=(P-c)*[1,1,0];r=np.linalg.norm(d,axis=1)[:,None];return P-d/r*out+[0,0,up]
N=48;NH=24;C0,C1=8,16;HR=8;side=lambda c:min(c%N,N-c%N);RG_={}
def shirt():
    """48 columns round the body, an upright armhole ring of 32, a wide sleeve that hangs under the arm, its under side short as on the sheet"""
    V=[];F=[];lab=[]
    def add(p,l):V.append(np.asarray(p,float));lab.append(l);return len(V)-1
    rows=np.r_[71.0,71.9,73.2,74.8,76.4,78.,79.6,81.4,83.6,86,88.6,91.3,94.0];nt=5;R0=len(rows)-1;Rn=R0+HR+nt;P=np.full((Rn+1,N),-1);an=lambda c:side(c)*np.pi/NH*(1 if c<=NH else -1)
    top=lambda c:curve(CP,c/N)
    def hole(q,k):      # 0 = top, grows to the back
        s=1 if q=='l' else -1;t=k*2*np.pi/32;w=(1-np.cos(t))/2;c=np.array([15.2*s,.5,103.1]);return c+np.array([(-.9*(1-w)*0+(.2*np.cos(t)))*s,np.sin(t)*7.4,np.cos(t)*9.1])
    def cuff(q,k,f,rr=0):
        s=1 if q=='l' else -1;t=k*2*np.pi/32;u=nz(H['lowerarm_'+q]-H['upperarm_'+q]);a=nz(np.array([s*abs(u[2]),0,abs(u[0])]));b=np.array([0,1.,0]);c=H['upperarm_'+q]+u*12.6-a*1.35;return c+a*np.cos(t)*(6.9+rr)+b*np.sin(t)*(6.7+rr)+u*(-.8*np.cos(t)*0)
    for r in range(R0+1):
        for c in range(N):P[r,c]=add(on(an(c),rows[r]),'grid')
    for c in range(N):
        s=side(c);q='l' if c<=NH else 'r'
        for r in range(R0+1,Rn+1):
            i=r-R0
            if C0<s<C1 and i<HR:continue
            b=np.array(V[P[R0,c]]);t=top(c)
            if C0<=s<=C1:
                if i<=HR:
                    k=32-4-(HR-i) if s==C0 else(4+(HR-i) if s==C1 else s-12);p=hole(q,k)
                else:e=hole(q,s-12);f=(i-HR)/nt;p=e*(1-f)+t*f;p[2]+=1.3*np.sin(np.pi*f)
            else:w=i/(HR+nt);p=b*(1-w)+t*w;p[1]=b[1]+(t[1]-b[1])*w**2.4
            P[r,c]=add(p,'col' if r==Rn else 'grid')
    for r in range(Rn):
        for c in range(N):
            d=(c+1)%N;s,e=sorted((side(c),side(d)))
            if C0<=s and e<=C1 and R0<=r<R0+HR:continue
            F.append([P[r,c],P[r,d],P[r+1,d],P[r+1,c]])
    RG_.update(hem=P[0],collar=P[Rn],P=P)
    for q in 'lr':
        col=lambda s:(s if q=='l' else (N-s)%N);ids=[]
        for k in range(32):
            kk=(k+16)%32-16
            if -4<=kk<=4:ids.append(P[R0+HR,col(12+kk)])
            elif 4<kk<12:ids.append(P[R0+HR-(kk-4),col(C1)])
            elif -12<kk<-4:ids.append(P[R0+HR-(-kk-4),col(C0)])
            else:ids.append(P[R0,col(C1-(kk-12) if kk>0 else C0+(-kk-12))])
        pr=ids;RG_['hole_'+q]=np.array(ids);sl=[.2,.4,.6,.78,.92,1.]
        for j,f in enumerate(sl):
            now=[]
            for k in range(32):
                h=np.array(V[ids[k]]);e=cuff(q,k,f);p=h*(1-f)+e*f;up=np.cos(k*2*np.pi/32);s=1 if q=='l' else -1;p=p+np.array([.45*s,0,.75])*np.sin(np.pi*f)*max(up,0)*1.7;now.append(add(p,'cuff' if j==len(sl)-1 else 'sleeve'))
            F+=[[pr[k],pr[(k+1)%32],now[(k+1)%32],now[k]] for k in range(32)];pr=now
        RG_['cuff_'+q]=np.array(pr)
    V=np.array(V);F=np.array(F);lab=np.array(lab);F=orient2(V,F,lambda c:c-np.c_[0*c[:,0],0*c[:,0],np.minimum(c[:,2],100)])
    G=nbr(F,len(V));edge=np.isin(lab,['col','cuff']);low=V[:,2]<92
    for l in(RG_['hem'],):edge[l]=True
    for it in range(26):      # evens the shoulder and the root of the sleeve, the trunk keeps its measure
        D=G@V-V;D[edge]=0;V=V+.5*D*np.where(low&(lab=='grid'),.04,1.)[:,None]
    global SOFT;SOFT=G;return V,F,lab
def folds(V,F,lab):
    """few, calm creases: soft pull lines from the armpit, a loose roll over the rope, uneven hem"""
    n=nrmv(V,F);a=np.arctan2(V[:,0],-(V[:,1]-CY));z=V[:,2];g=lab=='grid';o=np.zeros(len(V));k=sm((86-z)/6)*sm((z-70)/2)
    o+=k*(.34*np.sin(a*7+1.1+.8*np.sin(a*2))+.18*np.sin(a*13+.6*z*.5))*g
    for s in(1,-1):
        for (x0,z0,dx,dz,w,h) in((13.2,93.5,-.62,-.78,1.0,.42),(12.6,96.5,-.95,-.30,.9,.32)):
            d=np.stack([(V[:,0]*s-x0),(z-z0)],1);u=np.array([dx,dz]);u/=np.linalg.norm(u);t=d@u;p=d@np.array([-u[1],u[0]]);o+=g*h*np.exp(-(p/w)**2)*sm(t/2+.3)*sm((11-t)/8)*np.where(V[:,1]<CY,1,.8)
    fr=np.where(V[:,1]<CY,1,.75);x=V[:,0]
    for (x0,z0,x1,z1,w,h) in((-13.0,104,-8.0,80,1.1,.30),(-9.5,101,-3.5,82,.9,.22),(12.6,103,10.5,84,1.0,.26),(-11.5,83,-2.0,76.5,.9,.30),(9.5,82.5,1.5,76,.9,.26),(-6.5,79,4.5,74.6,.8,.22)):
        d=np.array([x1-x0,z1-z0]);L_=np.linalg.norm(d);d=d/L_;p=np.stack([x-x0,z-z0],1);t=p@d/L_;c=p@np.array([-d[1],d[0]])-1.6*np.sin(np.pi*np.clip(t,0,1))
        o+=g*h*(np.exp(-(c/w)**2)-.5*np.exp(-((c-1.5*w)/w)**2))*sm(t/.2)*sm((1-t)/.35)*fr
    o+=g*(.55*np.exp(-((z-74.6)/1.7)**2)+.12*np.exp(-((z-82.6)/2.4)**2)-.45*np.exp(-((z-71.0)/.9)**2))
    sd=1.*(V[:,1]>=CY);xx=np.where(sd>0,-x,x)
    for (x0,z0,x1,z1,w,h) in((-13.5,86.5,0,80.5,.75,.42),(-13.8,82.8,3.5,75.2,.75,.50),(-12.0,78.0,7.,73.6,.65,.36),(12.5,85.5,2.,80.,.75,.36),(12.5,79.,4.,74.2,.7,.36)):
        d=np.array([x1-x0,z1-z0]);L_=np.linalg.norm(d);d=d/L_;p=np.stack([xx-x0,z-z0],1);t=p@d/L_;c=p@np.array([-d[1],d[0]])+1.1*np.sin(np.pi*np.clip(t,0,1));o+=g*h*(np.exp(-(c/w)**2)-.6*np.exp(-((c-1.6*w)/w)**2))*sm(t/.2)*sm((1-t)/.35)
    pk=(1-sm((np.abs(z-(78.2+.3*np.cos(a)))-.95)/1.9))*g;o=o*(1-pk)-.12*pk      # the cord draws the cloth in, no fold runs over it
    U=V.copy()
    for q in 'lr':
        u=nz(H['lowerarm_'+q]-H['upperarm_'+q]);t=(V-H['upperarm_'+q])@u;s=1 if q=='l' else -1;m=np.isin(lab,['sleeve'])&(V[:,0]*s>0);o+=m*.22*np.sin(t*1.25+V[:,1]*.35+(.9 if s>0 else 0))*sm((12.2-t)/2)+.30*m*sm((t-10.6)/.5);o+=.30*np.isin(lab,['cuff'])*(V[:,0]*s>0)
    return U+n*o[:,None]
# ---------------------------------------------------------------- trousers
def pants():
    """waist, crotch, two loose legs, each rolled up below the knee: the cloth runs down inside, turns, comes up outside and turns in again"""
    HW=22;n=2*HW;CJ=5;a=np.arange(n)*2*np.pi/n;V=[];F=[];U=[];zz=[76.5,74.8,73,71,69,67,65,63.2,61.6,60.2];ip=lambda z,*v:np.interp(-z,[-77,-73,-69,-65,-62,-60],v);rows=[]
    for z in zz:
        f,b,s=ip(z,10.0,10.6,11.0,11.1,10.8,10.5),ip(z,9.6,10.6,11.4,11.6,11.3,10.9),ip(z,12.6,13.6,14.5,15.4,16.2,16.9);r=sup(a,f,b,s,2.4);rows.append(list(range(len(V),len(V)+n)));V+=list(np.c_[np.sin(a)*r,-.6-np.cos(a)*r,np.full(n,z)-np.where(z<63,.7,0)*np.abs(np.cos(a))**8])
    zc=57.6
    for r in range(len(zz)-1):F+=[[rows[r][j],rows[r][(j+1)%n],rows[r+1][(j+1)%n],rows[r+1][j]] for j in range(n)]
    U=[grid_uv(len(zz),n,np.arange(n+1)*(2*np.pi*13.6/n)-0,[-(76.5-z) for z in zz])]
    f0,b0=V[rows[-1][0]],V[rows[-1][HW]];c=[]
    for k in range(1,CJ+1):t=k/(CJ+1);p=b0+(f0-b0)*t;p[2]=zc+(p[2]-zc)*abs(2*t-1)**2.4;c.append(len(V));V.append(p)
    m=HW+1+CJ;ae=np.linspace(0,2*np.pi,m,False)-(2*np.pi*HW/m-np.pi)/2;T0,K0,A0=(H[x+'_l'] for x in('thigh','calf','foot'))
    def ax(z):return T0+(K0-T0)*(T0[2]-z)/(T0[2]-K0[2]) if z>K0[2] else K0+(A0-K0)*(K0[2]-z)/(K0[2]-A0[2])
    # outline of a leg at a height: middle against the bone line and half sizes, mean of both legs of the original
    HZ=np.array([57,52,46,40,34,29,25,22,19,16.5,15]);HX=np.array([8.4,8.6,8.8,8.9,8.8,8.7,8.5,8.3,8.2,8.2,8.2]);HY=np.array([9.6,9.4,9.2,9.1,9.0,8.9,8.6,8.4,8.2,8.2,8.2]);MX=np.array([.1,.1,.15,.2,.25,.3,.3,.3,.3,.3,.3]);MY=np.array([0,.2,.4,.5,.9,1.2,.9,.5,.2,0,0])
    ip2=lambda z,A:float(np.interp(-z,-HZ,A))
    def ring(z,off,fold=0.,tilt=0.):
        cc=ax(z);rx,ry=ip2(z,HX)+off,ip2(z,HY)+off;p=2.15;sn,cs=np.sin(ae),np.cos(ae);r=(np.abs(sn/rx)**p+np.abs(cs/ry)**p)**(-1/p)+fold;return np.c_[cc[0]+ip2(z,MX)+sn*r,cc[1]+ip2(z,MY)-cs*r,z+tilt*sn]
    global PI;PI=dict(first=len(V),m=m,rows=[])
    lz=[55.5,52.5,49.5,46.5,43.5,41,38.5,36,33.5,31,28.5,26.2,24.2,22.4];nl=0
    for s in(1,-1):
        half=[rows[-1][j%n] for j in range(0,HW+1)] if s==1 else [rows[-1][j%n] for j in range(n,HW-1,-1)];L=half+c;P0=np.array([V[i] for i in L])*[s,1,1];pr=L;st=[0.];last=P0;fr=[]
        def put(P,pr):
            q=list(range(len(V),len(V)+m));V.extend(P*[s,1,1]);F.extend([[pr[j],pr[(j+1)%m],q[(j+1)%m],q[j]] for j in range(m)]);return q
        def wav(z,j0):      # loose cloth sinks a little: soft slanting folds, deepest behind the knee and over the cuff
            u=.30*np.sin(2*ae+z*.36+s*.7)*sm((56-z)/8)+.42*np.exp(-((z-37)/6.)**2)*np.sin(z*1.05+ae*1.0+s)*(.55-.45*np.cos(ae+0))+.34*np.exp(-((z-26.5)/3.2)**2)*np.sin(z*1.3+2*ae+s*.5)
            # the cloth sinks over the cuff like on the sheet: a soft belly above it, then in under the roll. Long folds run slanting from the inner thigh to the outer knee
            u=u+(.95+.25*np.sin(2*ae+1+s))*np.exp(-((z-27.2)/3.1)**2)-.45*np.exp(-((z-22.2)/1.2)**2);f=np.sin(z*.42+1.5*ae+.8*s);return u+.42*np.sign(f)*np.abs(f)**1.4*sm((52-z)/6)*sm((z-29)/4)
        H1=ring(52.5,0)
        for i,z in enumerate(lz):
            P=ring(z,0,wav(z,0))
            if z>50:t=(60.2-z)/(60.2-49.5);t=t**.9;P=P0*(1-t)+ring(z,0)*t;P[:,2]=P0[:,2]*(1-t)+z*t
            pr=put(P,pr);st.append(st[-1]+np.linalg.norm(P-last,axis=1).mean());last=P
        # the cuff: down inside, round the lower edge, up outside, over the top edge and back in
        cu=[(20.5,-.25),(18.0,-.35),(16.0,-.30),(15.05,.10),(14.8,.50),(15.0,.95),(16.2,1.18),(18.3,1.22),(20.6,1.18),(22.2,1.10),(22.75,.72),(22.5,.30),(21.6,.05)]
        for i,(z,o) in enumerate(cu):
            P=ring(max(z,15),o,(.10*np.sin(3*ae+s+z*.2) if 3<i<11 else 0),.35);P[:,2]+=z-max(z,15);pr=put(P,pr);st.append(st[-1]+np.linalg.norm(P-last,axis=1).mean());last=P
        U.append(grid_uv(len(st),m,np.arange(m+1)*(2*np.pi*8.7/m)+200+100*(s<0),-np.array(st)));PI['cufrow']=len(lz);PI['nr']=len(st)-1
    V=np.array(V);F=np.array(F);G=nbr(F,len(V));fx=np.zeros(len(V),bool);fx[rows[0]]=True;k=sm((V[:,2]-46)/6)*~fx
    for _ in range(12):V=V+.42*k[:,None]*(G@V-V)
    V0=V;U=np.concatenate(U);F2=orient_front(V,F);fl=(F2[:,0]!=F[:,0]);U[fl]=U[fl][:,::-1];F=F2;PI['cuff']=(V[:,2]<23.2)
    # weights: hips, thigh, shin with a soft knee
    x,y,z=V.T;t=sm((80-z)/17);L=sm((x+3.)/6);kn=sm((K0[2]+5.5-z)/11);d={'pelvis':1-t}
    for q,s in(('l',1),('r',-1)):l=L if s>0 else 1-L;d['thigh_'+q]=t*l*(1-kn);d['calf_'+q]=t*l*kn
    return V,F,*W(d,len(V)),U
# ---------------------------------------------------------------- skirt
NC=72;SKZ=dict(A=np.linspace(76.0,53.2,13),B=np.linspace(76.0,40.6,19))
PH=np.cumsum(np.r_[0,1+.30*np.sin(np.arange(NC)*2*np.pi*3/NC+.7)+.22*np.sin(np.arange(NC)*2*np.pi*5/NC+2.)]);PH=PH/PH[-1]*2*np.pi      # folds of unequal width
def skirt(w):
    """gathered at the waist under the shirt, folds open downward. Both layers share their columns and their folds, so they lie in each other"""
    z=SKZ[w];a=np.arange(NC)*2*np.pi/NC;R=len(z);t=(76-z)/35.4
    if w=='A':f,b,s=(np.interp(-z,[-76,-73,-68,-62,-56,-53],v) for v in([10.9,12.7,15.1,16.8,18.3,19.1],[9.9,11.5,13.9,15.8,17.8,18.8],[12.0,13.8,16.6,18.9,21.0,21.9]))
    else:f,b,s=(np.interp(-z,[-76,-73,-68,-62,-56,-53,-47,-40.6],v) for v in([10.5,12.0,13.8,14.9,15.9,16.4,17.6,18.8],[9.5,10.9,12.5,13.8,15.3,16.1,17.8,19.4],[11.6,13.0,15.2,16.8,18.5,19.4,21.4,23.2]))
    am=np.interp(-z,[-76,-72,-60,-40],[.15,.60,1.35,1.80])*(1.0 if w=='A' else .9);X=np.zeros((R,NC,3))
    for r in range(R):
        fo=np.cos(11*PH[:-1]);fo=np.where(fo>0,.72*np.abs(fo)**.7,-1.25*np.abs(fo)**1.25)+.30*np.cos(5*PH[:-1]+1.3);q=sup(a,f[r],b[r],s[r],2.1)+am[r]*fo;X[r]=np.c_[np.sin(a)*q,-.6-np.cos(a)*q,np.full(NC,z[r])+(-.55*np.cos(3*a+.8)-.35*fo)*t[r]*(1 if w=='B' else 1.4)]
    V=X.reshape(-1,3);F=grid_f(R,NC)
    st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=2).mean(1))];cl_=np.linalg.norm(np.roll(X[-1],-1,0)-X[-1],axis=1);u=np.r_[0,np.cumsum(cl_)];U=grid_uv(R,NC,u,-st)
    # the hem turns in: a real edge and a little lining
    n=nrmv(V,F);c=V-[0,-.6,0];n*=np.sign((n*c*[1,1,0]).sum(1).mean());e=np.arange((R-1)*NC,R*NC);ins=-nz(n[e]*[1,1,.0]);ex=[V[e]+[0,0,-.12]+ins*.20,V[e]+[0,0,.35]+ins*.40,V[e-NC]*.72+V[e]*.28+ins*.42];L=len(V);V2=np.concatenate([V]+ex);k=np.arange(NC);d=(k+1)%NC;rr=[e]+[np.arange(L+i*NC,L+(i+1)*NC) for i in range(3)];F2=[F];UU=[U];h=[0,.25,.6,1.6]
    for i in range(3):F2.append(np.stack([rr[i][k],rr[i][d],rr[i+1][d],rr[i+1][k]],1));UU.append(grid_uv(2,NC,u,[-st[-1]-h[i],-st[-1]-h[i+1]]))
    F=np.concatenate(F2);U=np.concatenate(UU);nn=np.cross(V2[F[0,2]]-V2[F[0,0]],V2[F[0,3]]-V2[F[0,1]])
    if nn[1]>0:F=F[:,::-1];U=U[:,::-1]
    p=sm((78-V2[:,2])/30)*.5;L_=sm((V2[:,0]+6)/12);wi,ww=W({'pelvis':1-p,'thigh_l':p*L_,'thigh_r':p*(1-L_)},len(V2));return V2,F,wi,ww,U,dict(R=R,C=NC,u=u.tolist(),v=st.tolist())
# ---------------------------------------------------------------- what lies on the shirt
class Lay:
    def __init__(s,V,F):s.V=V;s.T=tri(F);s.VS=V;G=nbr(F,len(V));W_=V.copy()
    def put(s,P,off,it=1):
        q,n,ed=near(P,s.V,s.T);return q,n
def sash(S):
    """plaid cloth: gathered on the right shoulder, spread over the left hip. nu rows round, nv across. Its folds run along it"""
    U_=[(-10.6,-1,116.6,-13.6,-1,115.6)]
    # upper and lower edge, front from the right shoulder to the left hip, then up the back. angle, height
    up=[(-8.4,1.5,117.0),(-7.9,-3.6,114.2),(-5.6,-9.5,110.6),(-1.5,-12.2,106.6),(3.2,-13.4,103.2),(8.6,-12.4,99.0),(13.2,-8.2,95.6),(15.6,0,93.4),(14.2,7.6,94.6),(9.5,11.6,97.6),(3.5,12.6,102.4),(-2.2,12.4,107.4),(-6.2,9.4,112.4),(-8.3,5.6,115.8)]
    lo=[(-14.4,1.0,114.6),(-13.4,-4.6,111.6),(-10.8,-10.4,106.2),(-6.4,-13.4,99.6),(-1.2,-14.4,93.2),(5.0,-14.8,84.6),(11.8,-12.0,75.4),(16.4,0,71.2),(13.4,9.6,73.2),(6.8,12.6,82.6),(.6,12.6,91.2),(-5.2,12.2,99.6),(-10.6,9.2,107.8),(-13.6,5.0,113.0)]
    nu,nv=112,29;cu=lambda u:(curve(np.array(up,float),u),curve(np.array(lo,float),u));uf=np.arange(2000)/2000;A,B=cu(uf);C_=(A+B)/2
    ds=np.linalg.norm(np.roll(C_,-1,0)-C_,axis=1)/np.clip(np.linalg.norm(A-B,axis=1),5,19)**.75;cs=np.r_[0,np.cumsum(ds)];u=np.interp(np.arange(nu)/nu*cs[-1],cs,np.r_[uf,1.]);A,B=cu(u)      # rows closer where it is narrow, so the faces stay near square
    v=np.linspace(0,1,nv);P=A[:,None]*(1-v[None,:,None])+B[:,None]*v[None,:,None];X=P.reshape(-1,3);F=[]
    F=np.array([[i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+j+1,i*nv+j+1] for i in range(nu) for j in range(nv-1)]);G=nbr(F,len(X));low=Lay(*S)
    for it in range(12):
        q,n,ed=near(X,low.V,low.T);X=.35*X+.65*(q+n*.62) if it<11 else X
        D=G@X-X;X=X+.4*D
        q,n,ed=near(X,low.V,low.T);h=((X-q)*n).sum(1);X=X+n*np.maximum(.55-h,0)[:,None]
    q,n,ed=near(X,low.V,low.T);X=q+n*.55
    for _ in range(2):n=.5*n+.5*nz(G@n)
    n=nz(n);wd=np.linalg.norm(A-B,axis=1);i,j=np.divmod(np.arange(nu*nv),nv);g=np.clip((24-wd[i])/16,0,1);ph=v[j]*2*np.pi;uu=u[i]
    import pleat;h=.42+(.95+.55*(1-g))*pleat.ridge(uu,v[j])*pleat.depth(uu,v[j])+.10*np.sin(uu*2*np.pi*3+v[j]*9)*(1-g);h*=np.minimum(1,np.minimum(v[j],1-v[j])*14+.25);X=X+n*np.maximum(h,.05)[:,None]
    # it hangs loose under the arm at the hip: the lower edge bows out
    k=np.exp(-((uu-.52)/.12)**2)*sm((v[j]-.35)/.6);X=X+n*(k*.7)[:,None]
    # both long edges turn under
    n2=n.reshape(nu,nv,3);Q=X.reshape(nu,nv,3)
    def tk(j,s):      # half a cm in along the real front, so the turned edge always lies under it, also where the front dips
        a,b,c=Q[:,j],Q[:,j+s],Q[:,j+2*s];l=np.linalg.norm(b-a,axis=1)[:,None];l2=np.linalg.norm(c-b,axis=1)[:,None];p=np.where(l>.5,a+(b-a)/l*.5,b+(c-b)*np.clip((.5-l)/l2,0,1));low=np.minimum(((b-p)*n2[:,j]).sum(1),0)[:,None];return p+n2[:,j]*low
    t0,t1=nz(Q[:,1]-Q[:,0]),nz(Q[:,-2]-Q[:,-1]);Y=np.concatenate([(tk(0,1)-n2[:,0]*.6)[:,None],(Q[:,0]-n2[:,0]*.42+t0*.05)[:,None],Q,(Q[:,-1]-n2[:,-1]*.42+t1*.05)[:,None],(tk(nv-1,-1)-n2[:,-1]*.6)[:,None]],1);nw=nv+4;V=Y.reshape(-1,3)
    F=np.array([[i*nw+j,((i+1)%nu)*nw+j,((i+1)%nu)*nw+j+1,i*nw+j+1] for i in range(nu) for j in range(nw-1)]);c=(A+B)/2;s_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(c,-1,0)-c,axis=1))];w=np.r_[-1.6,-.4,v*23,23.4,24.6];w=w[None]*np.ones((nu+1,1))
    U=np.array([[[s_[i],w[i,j]],[s_[i+1],w[i+1,j]],[s_[i+1],w[i+1,j+1]],[s_[i],w[i,j+1]]] for i in range(nu) for j in range(nw-1)]);k=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]])
    m=((F%nw)>1).all(1)&((F%nw)<nw-2).all(1);cc=V[F].mean(1);d=(k*nz(cc-near(cc,low.V,low.T)[0]))[m].sum()
    if d<0:F=F[:,::-1];U=U[:,::-1]
    return V,F,U,dict(nu=nu,nw=nw,c=c)
def band(C,Nn,w,th,m=8):
    """flat strap along C, wide side on the body: rounded box"""
    t=nz(np.gradient(C,axis=0));e=nz(np.cross(Nn,t));Nn=nz(np.cross(t,e));o=[(-1,-.6),(-1,.6),(-.72,1),(.72,1),(1,.6),(1,-.6),(.72,-1),(-.72,-1)];V=np.concatenate([(C+e*x*w/2+Nn*y*th/2)[:,None] for x,y in o],1).reshape(-1,3);n=len(C);F=np.array([[i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8] for i in range(n-1) for j in range(8)]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];pw=np.r_[0,np.cumsum([np.hypot((o[(j+1)%8][0]-o[j][0])*w/2,(o[(j+1)%8][1]-o[j][1])*th/2) for j in range(8)])]
    U=np.array([[[s[i],pw[j]],[s[i+1],pw[j]],[s[i+1],pw[j+1]],[s[i],pw[j+1]]] for i in range(n-1) for j in range(8)]);k=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);cc=V[F].mean(1);ci=C[F[:,0]//8]
    if (k*(cc-ci)).sum()<0:F=F[:,::-1];U=U[:,::-1]
    return V,F,U
def rope(S):
    """thin cord round the waist over the shirt, a flat knot in front to her right, two short ends. It goes under sash and strap"""
    n=96;a=np.arange(n)*2*np.pi/n;z=78.2+.3*np.cos(a);c=on(a,z,.10)
    def tube(C,r,m=8,cl=True):
        n=len(C);t=nz(np.roll(C,-1,0)-np.roll(C,1,0)) if cl else nz(np.gradient(C,axis=0));u=nz(np.cross(t,[0,0,1.])+1e-6);v=np.cross(t,u);r=np.broadcast_to(r,n);V=np.concatenate([C+(np.cos(x)*r)[:,None]*u+(np.sin(x)*r)[:,None]*v for x in 2*np.pi*np.arange(m)/m]);F=np.array([[j*n+i,j*n+(i+1)%n,((j+1)%m)*n+(i+1)%n,((j+1)%m)*n+i] for j in range(m) for i in range(n if cl else n-1)]);return V,orient(V,F,lambda c_:c_-C[cKDTree(C).query(c_)[1]])
    VV=[];FF=[];UU=[]
    def add(C,r,cl=False):V,F=tube(np.array(C),r,8,cl);FF.append(F+sum(len(v) for v in VV));VV.append(V);UU.append(tubeuv(len(C),8,(60 if cl and len(C)==n else 4.2*len(C)/12)))
    add(c,.58,True);k0=on(np.array(-.10),np.array(78.3),.75);t=np.linspace(0,2*np.pi,20,False);add(np.c_[1.05*np.cos(t),0*t-.12*np.cos(2*t),.8*np.sin(t)]+k0,.44,True)
    for s,l,b in((1,5.6,1.3),(-1,4.8,-1.5)):
        t=np.linspace(0,1,12);C=np.c_[b*t**.8+.45*s,0*t-.3,-l*t]+k0;ot=on(np.arctan2(C[:,0],-(C[:,1]-CY)),C[:,2],1.05+1.05*np.exp(-((C[:,2]-74.4)/2.)**2));C[:,1]=np.minimum(ot[:,1],k0[1]+.2);add(C,np.r_[np.full(9,.36),.52,.52,.42])
    V=np.concatenate(VV);F=np.concatenate(FF);return V,F,*torsoW(V,0,1.),np.concatenate(UU),c
def show(P,fn,only=None):
    from mj import out
    C_=dict(tank=(.88,.82,.72),pcol=(.38,.12,.26),psl_l=(.38,.12,.26),psl_r=(.38,.12,.26),pants=(.48,.13,.13),skA=(.86,.36,.1),skB=(.38,.42,.12),sash=(.5,.52,.48),strap_b=(.2,.22,.24),rope=(.75,.6,.38),bag=(.15,.16,.18));VV=[];FF=[];C=[];o=0
    for p,q in P.items():
        if p[0]=='_' or only and p not in only:continue
        VV.append(q[0]);FF.append(np.where(q[1]>=0,q[1]+o,-1));C.append(np.tile(C_.get(p,(.70,.47,.32)),(len(q[0]),1)));o+=len(q[0])
    out(fn,np.concatenate(VV),np.concatenate(FF),np.concatenate(C))
if __name__=='__main__':
    P={};V,F,lab=shirt();V=folds(V,F,lab);NT=len(V);P['tank']=(V,F);P['pants']=pants();P['skA']=skirt('A');P['skB']=skirt('B');P['sash']=sash((V,F));P['rope']=rope((V,F));P['head']=(HD['V'],HD['F']);B=body();P.update(B);show(P,'c1.json');pickle.dump((P,lab,RG_),open('c1.pkl','wb'));print({k:len(v[0]) for k,v in P.items()})
