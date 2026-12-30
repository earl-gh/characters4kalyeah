gl=lambda x:float(LI(min(abs(x),CX)))

def box(l,cx,z0,z1,w,th,lean,tip,sq=3.2,nx=9,nz_=9):
    """one tooth: a rounded block on the row of teeth. z0 at the gum, z1 at the edge"""
    th_=np.linspace(0,2*np.pi,20,False);sg=lambda c:np.sign(c)*np.abs(c)**(2/sq);rings=[];ts_=[0,.2,.45,.7,.86,.95,1.0];sc=[.80,.92,1.0,1.02,.99,.90,.70]
    y0=float(arch(abs(cx)));sl_=float((arch(abs(cx)+.05)-arch(abs(cx)-.05))/.1)*np.sign(cx+1e-9);a=np.arctan(sl_);u_=np.array([np.cos(a),np.sin(a),0]);v_=np.array([-np.sin(a),np.cos(a),0])
    for t,k in zip(ts_,sc):
        z=z0+(z1-z0)*t;c=np.array([cx+lean*(t-.5),y0,0])+v_*(th/2+.05*(1-t));x_=sg(np.cos(th_))*w/2*k;yy=sg(np.sin(th_))*th/2*k*(1-.35*t);zz=z-np.sign(z1-z0)*(tip*np.abs(np.cos(th_))**3*t)
        rings.append([add2(c*[1,1,0]+u_*x+v_*y+[0,0,zz_],l) for x,y,zz_ in zip(x_,yy,zz)])
    fl=(z1>z0)
    for a_,b_ in zip(rings,rings[1:]):
        for i in range(20):f_=[a_[i],a_[(i+1)%20],b_[(i+1)%20],b_[i]];NF.append(f_ if fl else f_[::-1])
    e=np.mean([NV[i-len(V)] for i in rings[-1]],0);c=add2(e+[0,0,.02*np.sign(z1-z0)],l)
    for i in range(20):f_=[rings[-1][i],rings[-1][(i+1)%20],c,-1];NF.append(f_ if fl else [f_[1],f_[0],c,-1])
NV=[];NF=[];NL=[]
def add2(p,l):NV.append(np.asarray(p,float));NL.append(l);return len(V)+len(NV)-1
arch=lambda x:-13.75+.062*np.asarray(x,float)**2          # front of the row of teeth
Zp=lambda y:CZ+(CY-y)/K;Xp=lambda x:(x-544)/K
for cx,w,z1,lean,tip,th in((468,24,731.5,.05,.18,.75),(496,22,736.5,0,.10,.7),(528,33.5,740.5,0,.07,.8),(597,25,739.5,-.05,.16,.75),(619,19,733,-.05,.18,.75)):box('tooth',Xp(cx),Zp(705),Zp(z1),w/K,th,lean,tip)
box('tooth',Xp(446),Zp(704),Zp(725),21/K,.7,0,.15);box('tooth',Xp(640),Zp(704),Zp(725),21/K,.7,0,.15)
arch0=arch;arch=lambda x:-13.30+.066*np.asarray(x,float)**2
for cx,w,z1,lean,tip in((497,23,742.5,0,.1),(562,28,751,0,.05),(592,22,743.5,0,.12),(613,19,741,0,.12),(474,20,740,0,.12)):box('tooth',Xp(cx),min(Zp(772),gl(Xp(cx))-.4),Zp(z1),w/K,.65,lean,tip)
def ridge(ar,zf,l,thick,n_=41,X=6.0):
    """gum: a soft ridge along the row of teeth. zf(x): list of (offset back, height)"""
    xs=np.linspace(-X,X,n_);rows_=[]
    for x in xs:
        y=float(ar(abs(x)));sl_=float((ar(abs(x)+.05)-ar(abs(x)-.05))/.1)*np.sign(x);a=np.arctan(sl_);v_=np.array([-np.sin(a),np.cos(a),0]);rows_.append([add2(np.array([x,y,0])+v_*o+[0,0,z],l) for o,z in zf(x)])
    for a_,b_ in zip(rows_,rows_[1:]):
        for i in range(len(a_)-1):NF.append([a_[i],b_[i],b_[i+1],a_[i+1]])
UT=[Xp(c) for c in(446,468,496,528,563,597,619,640)];wave=lambda x:float(np.min(np.abs(np.array(UT)-x)))
ridge(arch0,lambda x:[(-.12,Zp(690)),(-.14,Zp(708)),(-.06,Zp(715)-.10*min(wave(x)/.7,1)),(.16,Zp(718)-.10*min(wave(x)/.7,1)),(.55,Zp(718)),(.95,Zp(714)),(1.3,Zp(700))],'gum',0)
LT=[Xp(c) for c in(474,497,530,562,592,613)];wavl=lambda x:float(np.min(np.abs(np.array(LT)-x)))
ridge(arch,lambda x:[(1.3,gl(x)-1.3),(.95,gl(x)-.2),(.55,gl(x)+.06),(.16,gl(x)+.05+.08*min(wavl(x)/.6,1)),(-.04,gl(x)-.06+.08*min(wavl(x)/.6,1)),(-.08,gl(x)-.35),(-.02,gl(x)-.75)],'gum',0,41,4.9)
# tongue: a soft mound with a shallow middle line, behind the lower teeth
gx=np.linspace(-1,1,15);gy=np.linspace(0,1,10);tg_=[[add2([x*3.5*(1-.35*(1-t)**3)*(1-.12*t),-12.0+t*6.2+1.1*x*x*(1-t),136.35+1.45*np.sin(min(t*2.2+.10,1)*np.pi/2)*(1-abs(x)**3*.8)-.16*np.exp(-(x/.12)**2)*(t>.05)+.25*t],'tongue') for x in gx] for t in gy]
fr0=[add2([x*3.5*.62,-11.85+1.1*x*x,135.5],'tongue') for x in gx];tg_=[fr0]+tg_
for a_,b_ in zip(tg_,tg_[1:]):
    for i in range(14):NF.append([a_[i],a_[i+1],b_[i+1],b_[i]])
V=np.r_[V,np.array(NV)];F=np.r_[F,np.array(NF)];lab=np.r_[lab,np.array(NL)];row=np.r_[row,np.full(len(NV),-1)]
