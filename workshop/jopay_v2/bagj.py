"""Jopay's bag: a small fluffy creature, a round cube of overlapping tufts, sculpted as one solid from the sheet. Own space: middle 0, face -y, up z, cm.
bagj.py OUT -> OUT_hi.pkl; bagj.py OUT paint -> net, sheet, color, fine normals"""
import sys,os,time,pickle,numpy as np;sys.path.insert(0,'../../kitskill/scripts' if os.path.exists('../../kitskill/scripts') else '../../kitskill')
import glob
for p in glob.glob('../../kitskill/**/hairsculpt.py',recursive=True):sys.path.insert(0,os.path.dirname(p))
from hairsculpt import *
from scipy.spatial import cKDTree
STEP=float(os.environ.get('STEP',.26));A_,B_,C_,PW=12.0,10.6,11.6,2.7
FUR,FACE,MOUTH,TONGUE,TOOTH,HORN,HOOF,EYE,EAR=range(9)
rng=np.random.default_rng(11)
def surf(d,k=1.):
    d=np.asarray(d,float);r=(np.abs(d[...,0]/A_)**PW+np.abs(d[...,1]/B_)**PW+np.abs(d[...,2]/C_)**PW)**(-1/PW);return d*r[...,None]*k
def nrm(p):p=np.asarray(p,float);return nz(np.stack([np.sign(p[...,0])*np.abs(p[...,0]/A_)**(PW-1)/A_,np.sign(p[...,1])*np.abs(p[...,1]/B_)**(PW-1)/B_,np.sign(p[...,2])*np.abs(p[...,2]/C_)**(PW-1)/C_],-1))
def ell(X,c,r,R=None):
    q=(X-np.array(c,float))
    if R is not None:q=q@R
    q=q/np.array(r,float);l=np.sqrt((q*q).sum(-1));return (l-1)*min(r)*(.5+.5*np.minimum(l,1))
class P3:
    """tuft: a petal that grows out of the body, lies down over the next one and ends free"""
    def __init__(s,P,w,h=None,n=2,fan=.55,seed=0,out=None,**k):s.m=Mass([np.array(p,float) for p in P],w,h or w*.50,n=n,fan=fan,seed=seed,out=out,split=.5,root=.75,N0=26,soft=2,prof=([0,.18,.42,.66,.84,.95,1],[.55,.9,1.,.94,.66,.32,.06]),short=(.70,.92),**k)
class S0:
    def out(s,p):return nrm(p)
def lay(p,L,w,lift=1.15,side=0.,down=(0,0,-1.),**k):
    """a tuft on the body from p, L long, downward"""
    n=nrm(p);d=np.array(down,float);t=nz(d-n*(n@d));b=np.cross(n,t);t=nz(t+b*side);pts=[p-n*1.2-t*.6];q=p.copy()
    for i,f in enumerate((.55,1.0,lift,lift*.95)):q=surf(nz(q+t*L/4.2));n=nrm(q);t=nz(t-n*(n@t));pts.append(q+n*f)
    return P3(pts,w,out=tuple(n),**k)
def tufts():
    T=[];face=lambda p:(p[1]<-3)&(abs(p[0])<10.6)&(p[2]<9.8)&(p[2]>-8.6)
    for r,el in enumerate(np.radians([-47,-29,-11,7,25,43,61])):      # rows from below to the top
        ci=np.cos(el);n=max(5,int(round(2*np.pi*12.5*ci/5.0)));
        for j in range(n):
            a=2*np.pi*(j+.5*(r%2)+rng.uniform(-.13,.13))/n;e=el+rng.uniform(-.06,.06);p=surf(np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]))
            if face(p) or (p[1]<-6 and p[2]>7 and abs(p[0])<9):continue
            T.append(lay(p,rng.uniform(6.6,8.0)*(1 if el>-.6 else .72),rng.uniform(2.7,3.3),rng.uniform(1.6,2.3),rng.uniform(-.28,.28),n=int(rng.integers(1,4)),seed=int(rng.integers(1e6))))
    for x,w,l,z in((-8.7,2.5,4.8,9.6),(-4.9,2.9,5.2,11.6),(-.7,3.1,5.7,12.2),(3.6,2.9,5.1,11.8),(7.7,2.6,4.8,10.0)):      # fringe over the brow
        p=surf(nz(np.array([x,-6.2,z])));T.append(lay(p,l,w,1.7,.10*np.sign(x+.1),n=2,seed=int(x*10+200),down=(0,-.55,-1)))
    for a,x in((-32,-3.2),(4,.3),(40,3.6)):      # loose crown
        c=np.array([x,-1.5,11.3]);d=np.array([np.sin(np.radians(a)),-.25,.55]);T.append(P3([c-d*1.2,c+d*1.2,c+d*2.9+[0,-.5,-.2],c+d*3.9+[np.sign(a)*.9,-1.4,-.9]],1.7,n=2,seed=a+90,out=(0,-.3,1)))
    for s in(-1,1):      # sides of the face
        for z,w,l in((5.6,2.0,5.2),(1.5,2.1,5.4),(-2.8,2.1,5.2),(-6.6,2.1,4.4)):
            p=surf(nz(np.array([s*10.6,-7.6,z])));T.append(lay(p,l,w,1.25,s*-.14,n=1,seed=int(z*10+s*5+300)))
    for x,l in((-7.6,3.8),(-3.8,4.2),(0,4.4),(3.8,4.2),(7.6,3.8)):      # under the chin
        p=surf(nz(np.array([x,-8.2,-9.3])));T.append(lay(p,l,2.2,1.,0,n=1,seed=int(x*10+500),down=(0,.35,-1)))
    return T
LEG=[(-6.6,-5.6),(6.6,-5.6),(-6.8,5.6),(6.8,5.6)]
def legs():
    T=[]
    for x,y in LEG:
        for k in range(6):
            a=k*np.pi/3+.3;d=np.array([np.sin(a),-np.cos(a),0]);c=np.array([x,y,-10.2]);T.append(P3([c+d*1.5+[0,0,1.8],c+d*3.1+[0,0,-.4],c+d*3.3+[0,0,-2.2],c+d*2.9+[0,0,-3.6]],1.9,n=1,seed=k+int(x*7+y*3)+90,out=tuple(d)))
    return T
def rb(X,c,h,r):q=np.abs(X-np.array(c,float))-np.array(h,float)+r;return np.sqrt((np.maximum(q,0)**2).sum(-1))+np.minimum(q.max(-1),0)-r
MC=np.array([0,-12.8,-2.9]);MH=np.array([7.6,7.6,5.5])      # the mouth: wide, tall, open
def mouth(X):
    q=X-MC;t=np.clip((q[...,1])/9,0,1);k=1-.22*t;w=1+.045*(-q[...,2]/6);return rb(np.stack([q[...,0]/k/w,q[...,1],q[...,2]/k-.012*q[...,0]**2*0],-1),(0,0,0),MH,3.1)*.92
HP=[([4.4,-5.0,10.8],[5.2,-5.5,13.9],[6.7,-5.8,15.6],[8.3,-5.5,16.6])]
def horns():return [Mass([np.array(p)*[s,1,1] for p in HP[0]],1.7,1.6,n=0,out=(0,-1,0),root=1.,N0=26,soft=2,groove=0,prof=([0,.35,.7,.9,1],[1.,.92,.66,.42,.16])) for s in(-1,1)]
def parts(X,near=None):
    """distance to every solid part, as (id,distance, how soft it melts)"""
    body=((np.abs(X[...,0]/A_)**PW+np.abs(X[...,1]/B_)**PW+np.abs(X[...,2]/C_)**PW)**(1/PW)-1)*10.6
    face=ell(X,(0,-6.0,-1.0),(10.6,6.3,9.8));chin=ell(X,(0,-7.6,-8.6),(8.8,5.6,3.7));cheek=np.minimum(ell(X,(8.4,-7.6,-3.4),(2.6,3.6,5.)),ell(X,(-8.4,-7.6,-3.4),(2.6,3.6,5.)))
    return dict(body=body,face=face,chin=chin,cheek=cheek)
def build():
    t0=time.time();lo=np.array([-20,-17.5,-19.5]);sh=np.ceil((np.array([20,16.5,19.0])-lo)/STEP).astype(int);ax=[lo[k]+np.arange(sh[k])*STEP for k in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
    q=parts(G);F=smin(q['body'],q['face'],1.6);F=smin(F,q['chin'],2.2);F=smin(F,q['cheek'],2.2).astype(np.float32)
    for x,y in LEG:F=smin(F,ell(G,(x,y,-11.6),(3.2,3.2,3.6)),1.6)
    for s in(-1,1):F=smin(F,np.maximum(ell(G,(s*11.4,-1.2,11.0),(4.3,2.6,4.6)),-ell(G,(s*11.7,-4.6,11.3),(3.0,3.4,3.3))),.8)      # round ears with a cup
    T=tufts()+legs();s=S0()
    for s_ in(-1,1):      # tufts at the ears
        for a,l in((-50,2.6),(-8,2.8),(34,2.8),(78,2.5)):
            an=np.radians(a);c=np.array([s_*11.4,-.3,11.0]);d=np.array([s_*np.sin(an+.35),.15,np.cos(an+.35)]);T.append(P3([c+d*1.2+[0,1.6,0],c+d*3.2+[0,1.2,0],c+d*4.6+[0,.3,-.2],c+d*5.3+[s_*.5,-.5,-.9]],2.0,n=1,seed=a+200,out=(0,1,0)))
    ST=[]
    def add(m,F,k):
        S=strands(m,s);X=np.concatenate([p[0] for p in S]);pad=m.w+1;a=np.maximum(np.floor((X.min(0)-pad-lo)/STEP).astype(int),0);b=np.minimum(np.ceil((X.max(0)+pad-lo)/STEP).astype(int),sh);sl=tuple(slice(i,j) for i,j in zip(a,b));g=G[sl].reshape(-1,3).astype(float);E=[dist(g,*[np.ascontiguousarray(z,np.float64) for z in p],1.9) for p in S];mn=np.min([e[0] for e in E],0);acc=0
        for e in E:acc=acc+np.exp(-np.minimum((e[0]-mn)/.35*3.2,40))
        F[sl]=smin(F[sl],(mn-.35/3.2*np.log(acc)).reshape(F[sl].shape).astype(np.float32),k);ST.append(S)
    for t in T:add(t.m,F,.34)
    fl=np.maximum(ell(G,(0,-13.6,-1.6),(10.2,3.6,9.1)),0)      # the face stays free of tufts
    M=mouth(G).astype(np.float32);F=-smin(-F,M,1.1)
    tg=np.minimum(ell(G,(-2.5,-7.6,-8.0),(3.7,5.6,2.9)),ell(G,(2.5,-7.6,-8.0),(3.7,5.6,2.9)));tg=smin(ell(G,(-2.4,-6.9,-8.1),(3.6,5.2,3.1)),ell(G,(2.4,-6.9,-8.1),(3.6,5.2,3.1)),.9);F=smin(F,tg.astype(np.float32),.25)
    for x in(-5.9,5.9):F=smin(F,ell(G,(x,-12.0,-7.3),(1.2,1.0,1.9)).astype(np.float32),.12)
    for m in horns():add(m,F,.35)
    for x,y in LEG:
        for d in(-1,1):F=smin(F,ell(G,(x+d*.95,y-1.1,-15.6),(1.55,2.3,1.55)),.30)
        F=smin(F,ell(G,(x,y+.3,-14.8),(2.0,2.0,1.6)),.5)
    for x in(-4.7,4.7):F=smin(F,ell(G,(x,-11.55,4.7),(1.15,1.0,1.75)),.10)
    F=F.astype(np.float32);v,f,_,_=measure.marching_cubes(nd.gaussian_filter(F,.7),0.,spacing=(STEP,)*3);v=v+lo;import trimesh;t=trimesh.Trimesh(v,f[:,::-1],process=True);c=t.split(only_watertight=False);t=max(c,key=lambda q:len(q.faces));trimesh.smoothing.filter_taubin(t,lamb=.5,nu=.52,iterations=6);t.fix_normals()
    print('bag',len(t.faces),'fine triangles',len(T),'tufts',len(c),'pieces',round(time.time()-t0,1),'s');return dict(hi=t,F=F,lo=lo,step=STEP,ST=ST)
class O:pass
def slim(t,faces):
    import pyfqmr,trimesh;q=pyfqmr.Simplify();q.setMesh(np.asarray(t.vertices),np.asarray(t.faces));q.simplify_mesh(target_count=faces,aggressiveness=6,preserve_border=True,verbose=False);v,f,n=q.getMesh();l=trimesh.Trimesh(v,f,process=True);l.update_faces(l.nondegenerate_faces());l.remove_unreferenced_vertices();e=cKDTree(l.sample(150000)).query(t.vertices[::7])[0];print(f'net {len(l.faces)} triangles, off the sculpt: usual {np.median(e):.3f}, worst 1% {np.percentile(e,99):.3f}, most {e.max():.2f} cm');return l
def bag_paint(out,faces=6000,size=1024):
    b=pickle.load(open(out+'_hi.pkl','rb'));o=O();o.hi,o.F,o.lo,o.step=b['hi'],b['F'],b['lo'],b['step'];o.St=b['ST'];o.pw=1.9;o.M=[]
    for S in o.St:m=O();m.w=float(S[0][3].max());o.M.append(m)
    l=slim(o.hi,faces);v,n,u,i=unwrap(l,size,5);q=bake(o,v,n,u,i,size);X=q['X'].astype(float);nT=len(o.St);horn=q['own']>=nT-2
    C=lambda *a:np.array(a,float);mix=lambda c,k,a:c+(k-c)*np.clip(a,0,1)[:,None]
    gn=np.random.default_rng(5);N3=nd.gaussian_filter(gn.standard_normal((64,64,64)),2.2,mode='wrap');N3/=N3.std();noise=lambda f,s=0:nd.map_coordinates(N3,(X*f+s+100).T%64,order=1,mode='grid-wrap')
    # fur: dark at the root, light at the tip and on what looks up, violet in the gaps
    LT,MD,SH,DP=C(232,234,251),C(196,194,230),C(146,139,197),C(98,90,152);uu=q['u'];own=q['own'];rnd=np.random.default_rng(2).uniform(-1,1,nT)[own];far=q['far'];free=sm((far+.02)/.5);uu=np.where(free>.5,.35,uu);nz_=q['n'][:,2]
    c=np.tile(MD,(len(X),1));c=mix(c,SH,.62*(1-sm(uu/.42)));c=mix(c,LT,.72*sm((uu-.36)/.42)*(1-.35*sm((uu-.86)/.14)));c=mix(c,SH*1.05,.50*sm((-X[:,2]+1)/12));c=mix(c,LT,.22*sm((nz_-.05)/.8));c*=(1+.028*rnd+.018*noise(1.6))[:,None]
    rg,rv=np.clip(q['r2']/.30,0,1.2),np.clip(-q['r2']/.26,0,1.3);c=mix(c,LT*1.02,.40*rg);c=mix(c,SH*.95,.62*rv);c=mix(c,DP,.62*sm((q['occ']-.35)/1.5));c=mix(c,LT,.18*np.clip(q['r1']/.09,0,1))
    par=lambda *a:ell(X,*a);wm=lambda d,k=.5:1-sm((d+k*.2)/k)
    # smooth face
    fd=np.minimum(ell(X,(0,-6.,-1.),(10.6,6.3,9.8)),ell(X,(0,-7.6,-8.6),(8.8,5.6,3.7)));fc=wm(np.abs(fd)-.32,.5)*(X[:,1]<-6.5);fcol=mix(np.tile(C(233,234,250),(len(X),1)),C(180,176,220),.65*sm((-X[:,2]-6)/6)+.5*sm((q['occ']-.3)/1.4));c=mix(c,fcol,fc)
    # cup of the ears
    for s in(-1,1):e=ell(X,(s*11.7,-4.6,11.3),(3.0,3.4,3.3));k=wm(np.abs(e)-.3,.5)*(X[:,1]<-1.2);c=mix(c,mix(np.tile(C(176,174,214),(len(X),1)),C(142,136,186),sm((q['occ']-.5)/1.5)),k)
    # mouth, painted deep: light at the lips, a dark throat with the little tongue in it
    md=mouth(X);k=wm(md-.42,.55)*(X[:,1]<4);r_=np.clip((X[:,1]+12.5)/7.,0,1);mc=mix(np.tile(C(247,112,122),(len(X),1)),C(214,58,74),sm(r_*1.4));mc=mix(mc,C(164,32,52),.75*sm((r_-.45)/.5));px,pz=X[:,0],X[:,2]
    back=sm((X[:,1]+7.6)/1.);th=1-sm((np.sqrt((px/3.9)**2+((pz+2.6)/3.0)**2)-.92)/.14);mc=mix(mc,C(108,16,36),.92*th*back);uv_=1-sm((np.sqrt((px/.85)**2+((pz+.9)/1.7)**2)-.9)/.2);mc=mix(mc,C(208,62,78),uv_*back);mc=mix(mc,C(250,150,150),.35*sm((nz_-.5)/.4)*(1-r_));c=mix(c,mc,k)
    lip=np.exp(-((md-.62)/.34)**2)*(X[:,1]<-6);c=mix(c,C(247,240,250),.55*lip)
    t1=np.minimum(ell(X,(-2.4,-6.9,-8.1),(3.6,5.2,3.1)),ell(X,(2.4,-6.9,-8.1),(3.6,5.2,3.1)));k=wm(np.abs(t1)-.34,.3)*(md<.7);tc=mix(np.tile(C(255,146,104),(len(X),1)),C(232,84,82),.8*sm((X[:,1]+8.5)/6));tc=mix(tc,C(222,82,74),.7*np.exp(-(px/.42)**2)*sm((X[:,1]+12.5)/3));tc=mix(tc,C(255,186,146),.55*sm((nz_-.55)/.4)*(1-sm((X[:,1]+10)/3)));c=mix(c,tc,k)
    for x in(-5.9,5.9):e=ell(X,(x,-12.0,-7.3),(1.2,1.0,1.9));k=wm(np.abs(e)-.22,.25)*(X[:,1]<-10.6);c=mix(c,mix(np.tile(C(255,238,208),(len(X),1)),C(238,190,160),sm((-pz-7.2)/2)),k)
    # eyes: ink with a light
    for x in(-4.7,4.7):
        e=ell(X,(x,-11.55,4.7),(1.15,1.0,1.75));k=wm(np.abs(e)-.26,.25)*(X[:,1]<-10.6);ec=mix(np.tile(C(16,22,44),(len(X),1)),C(52,78,124),.7*sm((3.9-pz)/1.1));g=np.sqrt(((px-x+.28)/.40)**2+((pz-5.55)/.52)**2);ec=mix(ec,C(252,253,255),1-sm((g-.8)/.3));g=np.sqrt(((px-x-.40)/.22)**2+((pz-3.75)/.24)**2);ec=mix(ec,C(170,200,240),.8*(1-sm((g-.7)/.5)));c=mix(c,ec,k)
    # hoofs, and the horns of a young carabao: short, round, dark horn with soft rings and a light tip
    hz=np.min([np.hypot(X[:,0]-x,X[:,1]-y) for x,y in LEG],0);k=sm((-13.55-pz+.25*noise(1.1))/.35);hc=mix(np.tile(C(104,166,176),(len(X),1)),C(58,112,128),.75*sm((-15-pz)/1.6)+.5*sm((q['occ']-.3)/1.2));c=mix(c,hc,k)
    for s in(-1,1):
        P=curve(np.array(HP[0])*[s,1,1],40);d,j=cKDTree(P).query(X);t=j/39;k=wm(d-1.72*np.interp(t,[0,.35,.7,.9,1],[1.,.92,.66,.42,.2])-.1,.3)*sm((t-.12)/.05);hc=mix(np.tile(C(70,62,72),(len(X),1)),C(122,110,112),.8*sm((t-.35)/.6));hc=hc*(1-.13*np.exp(-((np.sin(t*24))/.35)**2)*(1-sm((t-.6)/.2)))[:,None];hc=mix(hc,C(168,158,160),.35*sm((nz_-.35)/.6));c=mix(c,hc,k)
    pic=np.zeros((size,size,3))+MD;nor=np.zeros((size,size,3))+C(127.5,127.5,255);pic[q['m']]=c.clip(5,250);nor[q['m']]=q['nt']*127.5+127.5;ix=nd.distance_transform_edt(~q['m'],return_distances=False,return_indices=True);pic,nor=pic[tuple(ix)],nor[tuple(ix)]
    for k,a in(('c',pic),('n',nor)):Image.fromarray(a.clip(0,255).astype(np.uint8)).save(f'{out}_{k}.png')
    np.savez(out+'_m.npz',v=v,n=n,u=u,i=i);import json,base64;e=lambda a,t:base64.b64encode(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes()).decode();json.dump(dict(wide=1,v=e(v,'f4'),nn=e(n,'f4'),T=e(i,'u4'),uv=e(np.c_[u[:,0],1-u[:,1]],'f4')),open('bg.json','w'))
if __name__=='__main__':
    if len(sys.argv)>2:bag_paint(sys.argv[1])
    else:
        o=build();pickle.dump(o,open(sys.argv[1]+'_hi.pkl','wb'));t=o['hi'];import mj
        f=np.c_[np.asarray(t.faces),-np.ones(len(t.faces),int)];mj.out('bg.json',np.asarray(t.vertices),f,np.tile((.82,.82,.93),(len(t.vertices),1)))
