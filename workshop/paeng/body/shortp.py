"""shorts of Paeng: one net, waist, crotch, two loose legs, the hem turned in and a lining that goes up inside. Laid on his original shorts"""
from joinp import *
SHN={}
Z0=88.
def shorts():
    HW=22;n=2*HW;CJ_=5;a=np.arange(n)*2*np.pi/n;V=[];F=[];zc=61.8;zz=[Z0,85.2,82.4,79.6,76.8,74.2,71.8,69.4,67.2,65.4];ip=lambda z,*v:np.interp(-z,[-88,-80,-74,-70,-67,-65],v)
    sg=lambda v,p=2.35:np.sign(v)*np.abs(v)**(2/p);rows=[];yc=2.4
    for z in zz:
        rx,f,b=ip(z,16.6,18.0,19.0,20.0,20.4,20.9),ip(z,14.0,15.0,14.8,14.2,13.4,12.6),ip(z,11.8,13.2,14.3,14.6,14.0,13.2);c,s_=np.cos(a),np.sin(a);rows.append(list(range(len(V),len(V)+n)));V+=list(np.c_[rx*sg(s_),yc-np.where(c>0,f,b)*sg(c),np.full(n,z)-np.where(z<67,1.2,0)*np.abs(c)**8])
    for r in range(len(zz)-1):F+=[[rows[r][j],rows[r][(j+1)%n],rows[r+1][(j+1)%n],rows[r+1][j]] for j in range(n)]
    SHN['waist']=len(F);top=np.array(V[rows[-1][0]:rows[-1][0]+n]);f0,b0=top[0],top[HW];c=[]
    for k in range(1,CJ_+1):t=k/(CJ_+1);p=b0+(f0-b0)*t;p[2]=zc+(p[2]-zc)*abs(2*t-1)**2.4;c.append(len(V));V.append(p)
    m=HW+1+CJ_;ae=np.linspace(0,2*np.pi,m,False)-(2*np.pi*HW/m-np.pi)/2;cx,cy=12.9,2.6
    T=CL[(OV[CL].mean(1)[:,2]<64)];ZH=lambda x:46.6+.12*np.maximum(np.abs(x)-5,0)
    def rad(z):
        o=[]
        for s in(1,-1):
            d=np.c_[np.sin(ae)*s,-np.cos(ae),0*ae];tt=T[(OV[T][:,:,0]*s>1.2).all(1)&(OV[T].mean(1)[:,2]>z-9)];h=ray(OV,tt,np.c_[np.full(m,cx*s),np.full(m,cy),np.full(m,z)]+d*30,-d,'near');o.append(30-h)
        o=np.nanmean(o,0);k=np.isfinite(o)&(o>4);o=np.interp(ae,ae[k],o[k],period=2*np.pi);return lowpass(o,4)
    zs=np.array([48.6,51,54,57,60]);RC=np.array([rad(z) for z in zs]);RC[0]=np.minimum(RC[0],RC[2]+.25);RC[1]=np.minimum(RC[1],RC[2]+.12);print('leg radii',RC.mean(1).round(1));rc=lambda z:np.array([np.interp(z,zs,RC[:,j]) for j in range(m)])
    SHN['cols']=m;SHN['first']=len(V);SHN['rings']=[];SHN['NL']=6
    for s in(1,-1):
        half=[rows[-1][j%n] for j in range(0,HW+1)] if s==1 else [rows[-1][j%n] for j in range(n,HW-1,-1)];L=half+c;P0=np.array([V[i] for i in L]);pr=L;rr=[]
        def ring(P):
            nonlocal pr
            q=list(range(len(V),len(V)+m));V.extend(P);F.extend([[pr[j],pr[(j+1)%m],q[(j+1)%m],q[j]] for j in range(m)]);pr=q;rr.append(q)
        at=lambda r_,dz:(lambda x,y:np.c_[x*s,y,ZH(x)+dz])(cx+r_*np.sin(ae),cy-r_*np.cos(ae))
        H1=at(rc(56.5),9.6)
        for r in range(1,4):
            t=r/3;e=t**.85;P=P0*(1-t)+H1*t;P[:,:2]=P0[:,:2]*(1-e)+H1[:,:2]*e;P[HW+1:,0]=P0[HW+1:,0]*(1-t**.55)+H1[HW+1:,0]*t**.55;ring(P)
        for z,dz in((54,7.4),(51.5,5.2),(49.5,3.2),(48.6,1.4)):ring(at(rc(z),dz))
        ring(at(rc(48.6)-.10,0));ring(at(rc(48.6)-.42,1.25));ring(at(rc(49)-.55,2.9))
        SHN['rings'].append(rr)
    V=np.array(V,float);F=np.array(F);SHN['nout']=8;G=nbr(F,len(V));fx=np.zeros(len(V),bool);fx[rows[0]]=True;lin=np.zeros(len(V),bool)
    for rr in SHN['rings']:
        for q in rr[6:]:fx[q]=True
        for q in rr[8:]:lin[q]=True
    for _ in range(14):V=np.where(fx[:,None],V,V+.4*(G@V-V))
    F=orient2(V,F);free=~fx;tg=CL[OV[CL].mean(1)[:,2]<74.5];k=sm((74.5-V[:,2])/2.5)*sm((V[:,2]-51)/6)*(~lin)*np.where(fx,.0,1);nout=F[~lin[F].any(1)]
    for _ in range(3):
        V=stick(V,nout,OV,tg,k,rounds=4,even=2)
        for _ in range(3):V=np.where((free&(V[:,2]<78))[:,None],V+.35*(G@V-V),V)
    V=stick(V,nout,OV,tg,k,rounds=4,even=2);d,i=cKDTree(V*mir).query(V);V=np.where((d<1.2)[:,None],(V+V[i]*mir)/2,V)
    # from the side one calm line down the front and one down the back, no step under the sando
    zz_=np.arange(46,90,1.5);y0=2.4;ex=lambda f:np.array([f(V[(abs(V[:,2]-z)<1.6)&~lin][:,1]) for z in zz_]);fr_,bk_=ex(np.min),ex(np.max)
    yf=np.interp(zz_,[46,56,64,70,76,90],[-9.6,-9.9,-10.5,-11.2,-11.8,-11.8]);yb=np.interp(zz_,[46,56,64,70,76,90],[14.9,15.1,15.5,15.7,15.5,14.6])
    gs=lambda a:np.convolve(np.pad(a,2,mode='edge'),[.1,.2,.4,.2,.1],'valid');kf=np.interp(V[:,2],zz_,gs((yf-y0)/(fr_-y0)));kb=np.interp(V[:,2],zz_,gs((yb-y0)/(bk_-y0)));dy=V[:,1]-y0;u=sm(dy/4+.5);V[:,1]=y0+dy*(kf*(1-u)+kb*u)
    G2=G
    for _ in range(3):V=np.where((free&(V[:,2]<76))[:,None],V+.45*(G2@V-V),V);V=np.where((free&(V[:,2]<76))[:,None],V-.42*(G2@V-V),V)
    x,y,z=V.T;t=sm((80-z)/17);L=sm((x+3)/6);W=np.zeros((len(V),len(names)));W[:,IX['pelvis']]=1-t;W[:,IX['thigh_l']]=t*L;W[:,IX['thigh_r']]=t*(1-L);SHN['n0']=len(V);SHN['rows']=n
    return V,F,W
V,F,W=shorts();tk=(PT['tank'][0][:NT],tri(PT['tank'][1][(PT['tank'][1]<NT).all(1)]))
V=tuck(V,F,tk,1.0,V[:,2]>72,14,-1,8.);PT['shorts']=[V,F,W,None,None]
# skin stays under the shorts
wq=PT['shorts'][1][:SHN['waist']];out=[wq]
for s in(0,1):b0=SHN['waist']+s*(len(F)-SHN['waist'])//2;out.append(F[b0:b0+SHN['cols']*8])
ys=(V,tri(np.concatenate(out)));SHC=ys
A=PT['leg'];A[0]=tuck(A[0],A[1],ys,1.0,A[0][:,2]>50,8,-1,6.);
rg_=[l for l in loops(PT['hips'][1])];A=PT['hips'];mh=A[0][:,2]<79;A[0]=tuck(A[0],A[1],ys,1.3,mh,10,-1,9.)
d,i=cKDTree(B['V'][PT['leg'][4]]).query(B['V'][PT['hips'][4]]);m=d<1e-3;c=(PT['hips'][0][m]+PT['leg'][0][i[m]])/2;PT['hips'][0][m]=c;PT['leg'][0][i[m]]=c
pickle.dump(dict(PT=PT,HX=HX,H=H,MP=MP,RH=RH,KH=KH,NT=NT,SHN=SHN),open('b2.pkl','wb'))
if __name__=='__main__':show('b3.json')
