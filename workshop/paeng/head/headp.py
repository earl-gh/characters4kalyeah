"""head of Paeng: his own net (h1.npz), lines of the sheet, new clean rings round eyes and mouth, real teeth"""
import sys;sys.path.insert(0,'../n43')
from geo_ import *;from geo import ray
from vj import vj
import scipy.sparse.linalg as sl
from scipy.interpolate import RBFInterpolator,PchipInterpolator as PC
Z=np.load('h1.npz');V,F,mi=Z['V'].copy(),Z['F'],Z['mi']
K,MX,CZ,CY=18.15,543.,130.9,871.
px=lambda p:np.array([[(x-MX)/K,CZ+(CY-y)/K] for x,y in p])
# ---- 1 front view on the coarse net: eyes on the line of the sheet
P0=[(3.56,148.25),(9.55,148.55),(6.9,150.55),(7.05,147.87),(7,153.6),(0,142.2),(3.75,143.3),(0,144.9),(6.6,139.8),(0,139.6),(0,136.9),(0,131),(0,158),(9,158),(12.5,152),(12.5,146),(0,150),(4.5,145.6),(8,144.6),(0,171),(15,160),(18,148),(12,138),(6,133)]
P1=[(3.25,147.6),(8.95,148.15),(6.4,149.9),(6.4,147.45),(6.9,153.2),(0,142.2),(3.75,143.3),(0,144.9),(6.6,139.8),(0,139.6),(0,136.9),(0,131),(0,158),(9,158),(12.5,152),(12.5,146),(0,150),(4.4,145.4),(8,144.4),(0,171),(15,160),(18,148),(12,138),(6,133)]
s2=lambda P:np.array(P+[(-x,z) for x,z in P if x>0],float)
f=RBFInterpolator(s2(P0),s2(P1)-s2(P0),kernel='thin_plate_spline',smoothing=.02);w=sm((-V[:,1]-2)/6);V[:,[0,2]]+=f(V[:,[0,2]])*w[:,None]
# ---- 2 depth: the face hangs under the forehead and nearer to the ear
ear=(np.abs(V[:,0])>12.0)&(V[:,1]>-1.2)&(V[:,1]<9)&(V[:,2]>139.9)&(V[:,2]<153.2);G=nbr(F,len(V));ew=ear.astype(float)
for _ in range(5):ew=np.maximum(ear*1.,.5*ew+.5*(G@ew))
sh=PC([110,124,127.5,131,134,139,142,145,148,153,158,166,172],[0,0,.2,.35,.55,1.35,1.6,1.55,1.25,.95,.45,.05,0]);ED=1.4
fy=sm((-V[:,1]-1.0)/9.5);V[:,1]+=sh(V[:,2])*fy*(1-ew)-ED*ew
# neck: slim and straight, the throat is soft
# outline of cheeks and jaw as on the sheet
OZ=np.array([131.0,131.35,132.35,133.75,134.8,135.95,138.1,140.3,143,146,149]);OX=np.array([0,2.4,4.7,7.1,8.35,9.6,11.35,12.35,12.95,13.15,13.35])
T_=tri(F);fcs=T_[(V[T_][:,:,1].max(1)<1.5)&(V[T_][:,:,1].min(1)>-13)&~ear[T_].any(1)&(ew[T_].max(1)<.02)]
def hull(V):
    P=np.concatenate([V[fcs[:,a]]*(1-t)+V[fcs[:,b]]*t for a,b in((0,1),(1,2),(2,0)) for t in np.linspace(0,1,7)[:-1]]);zz=np.linspace(134,148,30);o=np.array([np.abs(P[np.abs(P[:,2]-z)<.35,0]).max() for z in zz]);return zz,np.convolve(np.pad(o,2,'edge'),[.1,.2,.4,.2,.1],'valid')
for it in range(6):
    zz,hw_=hull(V);g=np.interp(zz,OZ,OX)/hw_
    if it in(0,5):print('outline off',(np.interp(zz,OZ,OX)-hw_).round(2)[::3])
    k=np.interp(V[:,2],zz,g);hx=np.interp(V[:,2],zz,hw_);a=sm((np.abs(V[:,0])/hx-.35)/.55)*sm((2.5-V[:,1])/3)*sm((V[:,2]-133.2)/3)*np.where(V[:,2]<139,sm((-V[:,1]-1.5)/3),1)*sm((149.5-V[:,2])/3)*(1-np.minimum(ew*2,1));V[:,0]*=1+(k-1)*a*.8
# ---- 3 fine net
co=V.copy();cF=F;V,F,E=catmull(V,F);MI=np.arange(len(V));MI[:len(mi)]=mi
ed=lambda a,b:E[(min(a,b),max(a,b))]
def fine(L,closed):
    o=[]
    for a,b in zip(L,L[1:]+(L[:1] if closed else [])):o+=[a,ed(a,b)]
    return o if closed else o+[L[-1]]
TO=tri(F);OV=V.copy()                                   # his skin as a target
fr=lambda x,z:-60+ray(OV,TO,np.c_[x,np.full(len(x),-60.),z],np.tile([0,1.,0],(len(x),1)),'near')
M=mi
EL=[433,366,306,254,232,226,222,225,238,267,323,355,393,480,573,668,652,705,723,688,663,579,520]
ML=[809,784,728,645,554,496,444,424,392,372,369,413,380,450,533,621,706,766,830]
def inside(F,loop,seed):
    """faces inside a closed loop, from a seed point"""
    vf=collections.defaultdict(list)
    for i,f in enumerate(F):
        for a in f:vf[int(a)].append(i)
    S=set(loop);seen={seed};st=[seed];out=set()
    while st:
        a=st.pop()
        for i in vf[a]:
            out.add(i)
            for b in F[i]:
                b=int(b)
                if b not in S and b not in seen:seen.add(b);st.append(b)
    return out
elL=fine(EL,True);elR=[MI[a] if a<len(mi) else None for a in elL];mm=lambda L:[int(mi[a]) for a in L];elR=fine(mm(EL),True)
mh=fine(ML,False);mh2=fine(mm(ML),False);mlo=mh+mh2[::-1][1:-1]
kill=inside(F,elL,451)|inside(F,elR,int(mi[451]))|inside(F,mlo,804);print('faces out',len(kill),'loops',len(elL),len(mlo));F=[list(map(int,f)) for i,f in enumerate(F) if i not in kill]
V=list(V);lab=['skin']*len(V);row=[-1]*len(V)
def add(p,l,r=-1):V.append(np.asarray(p,float));lab.append(l);row.append(r);return len(V)-1
def band(a,b,flip=False):
    n=len(a)
    for i in range(n):q=[a[i],a[(i+1)%n],b[(i+1)%n],b[i]];F.append(q[::-1] if flip else q)
# ---- 4 eyes
RJ=4.1;CJ=np.array([6.15,-12.1+RJ,148.72]);IX_=6.42
SU=px([(602,569.5),(609,558),(619,548),(632,537),(646,530),(661,527.5),(676,529),(688,535),(697,542.5),(704,551),(708.5,556.5)]);SL=px([(602,569.5),(615,568),(630,568),(646,568.2),(661,568),(676,566.8),(690,564),(701,560),(708.5,556.5)])
def lidline(P,n):      # n+1 points, even along the line
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=PC(t,P);return f(np.linspace(0,t[-1],n+1))
def ball(x,z,R):return CJ[1]-np.sqrt(np.maximum(R*R-(x-CJ[0])**2-(z-CJ[2])**2,(.45*R)**2))
RW=7;eyeinfo={}
for s,L in((1,elL),(-1,elR)):
    q='l' if s==1 else 'r';B=np.array([V[a] for a in L])*[s,1,1];n=len(L);k_in=int(np.argmin(B[:,0]+.35*np.abs(B[:,2]-147.8)));k_out=int(np.argmax(B[:,0]-.35*np.abs(B[:,2]-148.6)))
    # columns from the inner corner over the upper lid to the outer corner and back below
    d=1 if B[(k_in+3)%n,2]>B[k_in,2] else -1;order=[(k_in+d*i)%n for i in range(n)];o=order.index(k_out);L=[L[i] for i in order];B=B[order]
    up,lo=lidline(SU,o),lidline(SL,n-o);m2=np.r_[up[:-1],lo[::-1][:-1]];isup=np.r_[np.ones(o),np.zeros(n-o)].astype(bool);corner=np.zeros(n);corner[[0,o]]=1
    # front rim of the lid lies before the ball, the corners a little in front of it
    ti=np.exp(-((m2[:,0]-3.25)/.7)**2);rim=ball(m2[:,0],m2[:,1],RJ+.34)-.35*ti;rows=[L];mid_=np.r_[np.zeros(1)];R_=[]
    M0=np.c_[m2[:,0],rim,m2[:,1]]
    ts=np.array([0,.17,.34,.51,.68,.84,1.0])
    for r in range(1,RW):
        t=ts[r];xz=B[:,[0,2]]*(1-t)+M0[:,[0,2]]*t;y=fr(xz[:,0],xz[:,1]);yb=ball(xz[:,0],xz[:,1],RJ+.36);y0=B[:,1]*(1-t)+M0[:,1]*t;w=sm((t-.45)/.5)
        y=np.where(np.isfinite(y)&(np.abs(y-y0)<1.4),y,y0)*(1-w)+rim*0*w+yb*w
        if r==RW-1:y=rim
        rows.append([add([x*s,yy,z],'eye'+q,r) for (x,z),yy in zip(xz,np.minimum(y,yb+.0))])
    c=np.array([m2[:,0].mean(),0,m2[:,1].mean()]);inn=lambda e:np.c_[m2[:,0]+(c[0]-m2[:,0])*e*.0,m2[:,1]]
    rows.append([add([x*s,ball(np.array([x]),np.array([z]),RJ+.05)[0]-.18*g,z],'eye'+q,RW) for (x,z),g in zip(m2,ti)])
    # inner wall: behind the lid along the ball
    dv=nz(np.c_[m2[:,0]-CJ[0],m2[:,1]-CJ[2]]);p=m2+dv*.55;rows.append([add([x*s,ball(np.array([x]),np.array([z]),RJ-.12)[0],z],'eye'+q,RW+1) for x,z in p])
    for a,b in zip(rows,rows[1:]):band(a,b,flip=(d==1)==(s==1))
    eyeinfo[q]=dict(rows=rows,o=o,isup=isup,m2=m2)
# ---- 5 mouth: lines of the sheet
cur=lambda P:(lambda a:PC((a[:,0])/K,CZ+(CY-a[:,1])/K))(np.array(P,float))
UB=cur([(0,695.5),(18,692.6),(33,692),(55,694),(75,698),(95,702.5),(110,707),(119,711)]);UI=cur([(0,710),(40,709),(70,709.3),(90,710),(105,710.6),(119,711.5)])
LI=cur([(0,763),(20,762.3),(40,759),(60,752),(76,743),(92,731),(106,720),(119,711.5)]);LB=cur([(0,793),(20,791.5),(38,786),(57,776),(76,761.5),(93,743),(106,727),(119,712.5)])
CX=119/K;n=len(mlo);B=np.array([V[a] for a in mlo]);kr=mh.index(369);kl=n-kr          # column of the corner
hw=PC(np.array([0,.25,.5,.75,.9,1])*CX,[-14.95,-14.82,-14.35,-13.45,-12.7,-12.05])      # the row of teeth pulls the lips flat: depth of the lips over the width
def lipx(k):      # place of a column along the lip, 0 middle to 1 corner
    return k
u=np.zeros(n);up=np.zeros(n,bool);h=len(mh)-1
for i in range(n):
    j=i if i<=h else n-i;sg=1 if i<=h else -1
    if j<=kr:t=np.sin(j/kr*np.pi/2)**1.0;up[i]=True
    else:t=np.sin((h-j)/(h-kr)*np.pi/2)
    u[i]=sg*min(t,1)*CX
au=np.abs(u);cz=np.where(au>=CX-1e-6,1,0);mrow=[mlo];q_=au/CX;fat=np.sqrt(np.maximum(1-q_**2,0))
zb=np.where(up,UB(au),LB(au));zi=np.where(up,UI(au),LI(au));yb=np.where(up,hw(au)+.10,hw(au)+1.00*fat+.12);ym=np.where(up,hw(au)-.28*fat,hw(au)+.22*fat);yi=np.where(up,hw(au)+.05,hw(au)+.50*fat)
out=lambda e:np.where(up,1,-1)*e
rv=np.c_[u,yb,zb];rm1=np.c_[u,(yb*.45+ym*.55)-.10*fat,zb*.62+zi*.38];rm2=np.c_[u,ym+.02,zb*.26+zi*.74];ri=np.c_[u,yi+.10,zi];r1=np.c_[u*.985,yi+.55,zi+out(.10)];r2=np.c_[u*.97,yi+1.1,zi+out(.45)*(.4+.6*fat)]
NS=6;ts=np.linspace(0,1,NS+2)[1:-1]
for r,t in enumerate(ts):
    p=B*(1-t)+rv*t;mrow.append([add(x,'mskin',r) for x in p])
for l,p in(('lip0',rv),('lip',rm1),('lip',rm2),('lip',ri),('lipin',r1),('lipin',r2)):mrow.append([add(x,l) for x in p])
flip=np.cross(B[1]-B[0],rv[1]-B[1])[1]<0
for a,b in zip(mrow,mrow[1:]):band(a,b,flip=not flip)
# the bag of the mouth behind: wider than the lips, closed at the back
bag=[mrow[-1]];cm=np.array([0,-6.,138.4])
for e,y,k,sx in((.25,-11.6,1.12,1.02),(.55,-9.6,1.3,.98),(.8,-7.2,1.25,.85),(1,-5.4,.75,.6)):
    p=np.c_[r2[:,0]*sx*(1-.0),np.maximum(y+.045*r2[:,0]**2*(1-e)*1.0,r2[:,1]+.25),138.3+(r2[:,2]-138.3)*k];bag.append([add(x,'cave') for x in p])
for a,b in zip(bag,bag[1:]):band(a,b,flip=not flip)
c_=add([0,-5.0,138.3],'cave')
for i in range(n):f=[bag[-1][i],bag[-1][(i+1)%n],c_,-1];F.append(f if flip is False else [f[1],f[0],c_,-1])
V=np.array(V);F=np.array(F);lab=np.array(lab);row=np.array(row)
# ---- 6 smooth skin between boundary and lips / lids: bends evenly, stays near his own skin
def fair(V,F,mv,att,ya,lam=6.):
    G=nbr(F,len(V));L=sp.identity(len(V))-G;A=L.T@L;w=np.where(mv,att,1e5);R=V.copy();R[mv,1]=np.where(np.isfinite(ya[mv]),ya[mv],V[mv,1]);w=np.where(mv&~np.isfinite(ya),1e-3,w);return sl.splu((lam*A+sp.diags(w)).tocsc()).solve(w[:,None]*R)
mv=np.char.startswith(lab,'mskin');L2=set(sum(mrow[:2],[]))
near=np.zeros(len(V),bool);near[mlo]=True;Gn=nbr(F,len(V))
for _ in range(2):near=near|((Gn@near.astype(float))>0)
okreg=near&(lab=='skin')&(V[:,1]<-6)
mv=mv|okreg;ya=np.full(len(V),np.nan);k=mv;ya[k]=fr(V[k,0],V[k,2]);dl=np.minimum(np.abs(V[:,2]-np.where(V[:,2]>139,UB(np.clip(np.abs(V[:,0]),0,CX)),LB(np.clip(np.abs(V[:,0]),0,CX)))),9)+np.maximum(np.abs(V[:,0])-CX,0);att=.02+.5*sm((dl-1.0)/2.0)*0+np.where(okreg,.35,0)+.12*sm((dl-.8)/1.5)
V=fair(V,F,mv,att,ya)
# lids: even skin from the brow to the rim of the lid, a soft fold over the upper lid, never inside the ball
ey=np.char.startswith(lab,'eye');mv=ey&(row<RW-1);near=np.zeros(len(V),bool);near[elL+elR]=True
for _ in range(2):near=near|((Gn@near.astype(float))>0)
ok2=near&(lab=='skin');ya=np.full(len(V),np.nan);k=mv|ok2;ya[k]=fr(V[k,0],V[k,2]);att=np.where(ok2,.4,np.array([0,.25,.12,.05,.0,.0,.0,0,0,0])[np.clip(row,0,9)]);V=fair(V,F,k,att+.004,ya,3.)
def out_ball(V,R,k):
    V=V.copy()
    for s in(1,-1):
        c=CJ*[s,1,1];i=k&(V[:,0]*s>0);d=V[i]-c;l=np.linalg.norm(d,axis=1);V[i]=c+d*np.maximum(1,R/l)[:,None]
    return V
for _ in range(3):V=out_ball(V,RJ+.34,mv);V=np.where((mv&(row<RW-1))[:,None],V+.3*(Gn@V-V),V)
V=out_ball(V,RJ+.34,mv);fold=np.zeros(len(V))
for q in 'lr':
    e=eyeinfo[q];R=np.array(e['rows'])
    for r,g in((3,.10),(4,.22),(5,-.02)):fold[R[r]]=np.where(e['isup'],g*np.clip(np.minimum(np.arange(len(R[0])),e['o']-np.arange(len(R[0])))/4,0,1),0)
V[:,1]+=fold
# ---- 7 teeth of the sheet, gums, tongue
exec(open('teeth.py').read())
np.savez('h2.npz',V=V,F=F,lab=lab,row=row,CJ=CJ,RJ=RJ,mlo=np.array(mlo),OV=OV,TO=TO,ear=np.array([]),**{'er_'+q:np.array(eyeinfo[q]['rows']) for q in 'lr'},**{'eo_'+q:eyeinfo[q]['o'] for q in 'lr'})
if __name__=='__main__':
    C=np.tile([.80,.58,.43],(len(V),1));C[np.char.startswith(lab,'lip')]=[.66,.36,.32];C[lab=='cave']=[.3,.08,.07];C[lab=='tooth']=[.93,.89,.78];C[lab=='gum']=[.62,.27,.26];C[lab=='tongue']=[.62,.24,.23]
    a=np.linspace(0,np.pi,25);b=np.linspace(0,2*np.pi,49);A,Bb=np.meshgrid(a,b);sp_=np.stack([np.sin(A)*np.cos(Bb),-np.cos(A),np.sin(A)*np.sin(Bb)],-1).reshape(-1,3);qf=[[i*25+j,i*25+j+1,(i+1)*25+j+1,(i+1)*25+j] for i in range(48) for j in range(24)]
    VV=[V];FF=[F];CC=[C];o=len(V)
    for s in(1,-1):
        VV.append(sp_*RJ+CJ*[s,1,1]);FF.append(np.array(qf)+o);o+=len(sp_);g_=np.array([IX_*s-CJ[0]*s,0,0]);g_[1]=-np.sqrt(RJ**2-g_[0]**2);r=np.arccos(np.clip(sp_@g_/RJ,-1,1))*RJ;CC.append(np.where((r<1.6)[:,None],[.25,.15,.08],[.93,.92,.9]))
    vj('h2.json',np.concatenate(VV),np.concatenate(FF),np.concatenate(CC))
    print(len(V),len(F))
