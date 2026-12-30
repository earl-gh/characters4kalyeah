"""The wool of Jopay's bag: big puffy tufts, each of two or three fat strands, sculpted as one soft body so that roots melt together and nothing is a plate. White, light lavender in the folds.
python3 woolk.py OUT -> OUT/wool.npz (v, n, col, i)"""
import sys;from bagk import *
from skimage import measure
STEP=.21;rg=np.random.default_rng(int(__import__('os').environ.get('SEED',4)));lo=V(-19,-18,-18.);hi_=V(20,18,20.);sh=np.ceil((hi_-lo)/STEP).astype(int);AX=[lo[k]+np.arange(sh[k])*STEP for k in range(3)]
G=np.stack(np.meshgrid(*AX,indexing='ij'),-1).astype(np.float32)
smin=lambda a,b,k:np.minimum(a,b)-(np.maximum(k-np.abs(a-b),0)/k)**3*k/6
def strand(g,C,O,w,h):
    """distance to a fat soft strand: round belly, blunt soft end"""
    T,B,N=frames(C,O);d,i=cKDTree(C).query(g);q=g-C[i];b,n,t=(q*B[i]).sum(1),(q*N[i]).sum(1),(q*T[i]).sum(1);l=np.sqrt((b/w[i])**2+(n/h[i])**2+(t/np.maximum(h[i],.2))**2);return (l-1)*np.minimum(w[i],h[i])*(.45+.55*np.minimum(l,1))
KM=.24;PROF=([0,.22,.48,.72,.88,1.],[.70,.95,1.,.93,.76,.48])
class Coat:
    def __init__(s):
        X=G;w_=np.where(X[...,0]<0,AI,A_);s.F=(((np.abs(X[...,0]/w_)**PW+np.abs(X[...,1]/B_)**PW+np.abs(X[...,2]/C_)**PW)**(1/PW)-1)*10.4+.45-.95*sm((X[...,1]+6.5)/2.5)).astype(np.float32);s.tip=np.zeros(s.F.shape,np.float32);s.n=0
    def add(s,C,O,w,flat=.62,k=.55):
        t=np.linspace(0,1,len(C));W=np.interp(t,*PROF)*w;H=np.maximum(W*flat,.16);pad=w+1.2;a=np.maximum(((C.min(0)-pad-lo)/STEP).astype(int),0);b=np.minimum(np.ceil((C.max(0)+pad-lo)/STEP).astype(int),sh);sl=tuple(slice(i,j) for i,j in zip(a,b));g=G[sl].reshape(-1,3).astype(float);d=strand(g,C,O,W,H).reshape(s.F[sl].shape).astype(np.float32);u=t[cKDTree(C).query(g)[1]].reshape(d.shape)
        s.tip[sl]=np.where(d<s.F[sl],u,s.tip[sl]);s.F[sl]=smin(s.F[sl],d,k);s.n+=1
def tuft(c,p,L,w,lift=1.,lean=0.,down=(0,0,-1.),curl=0.,n=3,fan=.30,flick=.5):
    """a big tuft: strands from one root, the middle one longest, ends apart and softly bent"""
    p=surf(nz(V(*p)));m=nout(p);d=V(*down);t0=nz(d-m*(m@d));t0=nz(t0+np.cross(m,t0)*lean);b0=np.cross(m,t0)
    for o in {1:[0.],2:[-.55,.6],3:[-1,0.,1.]}[n]:
        l=L*(1-.24*abs(o))*rg.uniform(.92,1.06);q=surf(nz(p+b0*o*w*.66));m_=nout(q);t=nz(t0+b0*o*fan);t=nz(t-m_*(m_@t));P=[q-m_*.9-t*.8];O=[m_];cu=curl+o*.25+rg.uniform(-.15,.15)
        for i,f in enumerate((.25,.75,1.15,1.45,1.55+flick)):
            q=surf(nz(q+t*l/5));m_=nout(q);t=nz(t-m_*(m_@t));t=nz(t+np.cross(m_,t)*cu/5);P.append(q+m_*f*lift*(1.08 if o==0 else .92));O.append(m_)
        C=line(P,.3);O=nz(np.stack([np.interp(np.linspace(0,1,len(C)),np.linspace(0,1,len(O)),np.array(O)[:,k]) for k in range(3)],1));c.add(C,O,w*(.60 if n==3 else .72 if n==2 else 1.)*(1 if o==0 else .92),flat=.80,k=KM)
def build(out,faces=18000):
    c=Coat();face=lambda p:p[1]<-4.3 and abs(p[0])<8.6 and -10.4<p[2]<8.
    # locks as big as in the first version (4 to 5 cm wide, 5 to 7 long), but round, melted at the root and each with its own bend
    for r,el in enumerate(np.radians([-64,-51,-38,-25,-12,1,14,27,40,53,66,80])):
        n=max(4,int(round(2*np.pi*11.2*np.cos(el)/3.45)))
        for j in range(n):
            a=2*np.pi*(j+.5*(r%2)+rg.uniform(-.15,.15))/n;e=el+rg.uniform(-.055,.055);p=surf(V(np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)))
            if face(p) or face(surf(nz(p+V(0,0,-3.2)))):continue
            z=rg.uniform(.84,1.2);inn=sm((-p[0]-5.5)/3);tuft(c,p,3.9*z**.7*(1-.12*(el<-.7)),1.84*z,rg.uniform(1.0,1.3)*(1-.45*inn),rg.uniform(-.26,.26),curl=rg.uniform(-.55,.55),n=1,flick=rg.uniform(.2,.9)*(1-inn))
    for s in(1,-1):      # they frame the face
        for z,L in((7.4,3.7),(4.8,3.8),(2.2,3.9),(-.4,3.9),(-3.0,3.8),(-5.6,3.6)):tuft(c,(s*10.5,-5.3+.5*rg.uniform(-1,1),z),L,1.7*rg.uniform(.9,1.1),1.2,s*.08,n=1,curl=s*.3)
    for x,L in((-7.4,3.4),(-4.4,3.8),(-1.4,4.0),(1.6,4.0),(4.6,3.8),(7.6,3.4)):tuft(c,(x,-7.,-9.7),L,1.7,.9,rg.uniform(-.2,.2),down=(0,.55,-1),n=1)      # beard
    for q,(y,z,L) in enumerate(((-5.8,9.9,4.3),(-3.4,10.6,4.4))):
        for x in np.arange(-8.4,8.5,2.8)+1.4*q-(.7 if q else 0):tuft(c,(x,y,z),L*rg.uniform(.86,1.08)*(1-.18*(abs(x)>7)),1.65*rg.uniform(.9,1.15),.95,rg.uniform(-.2,.2),(0,-.65,-1),n=1,curl=rg.uniform(-.4,.4),flick=.2)      # fringe
    for x,y,L,le in((-4.4,-1.6,4.4,-.3),(-1.4,-1.0,4.8,.2),(1.8,-1.4,4.8,-.15),(4.6,-1.4,4.2,.3)):tuft(c,(x,y,11.),L,1.9,1.45,le,(.12*x,-1.,-.1),n=1,flick=.7,curl=le)
    X=G      # legs: fat stockings of wool
    for x,y in LEG:
        c.F=smin(c.F,((np.sqrt(((X[...,0]-x)/2.7)**2+((X[...,1]-y)/2.7)**2+((X[...,2]+10.2)/3.6)**2)-1)*2.6).astype(np.float32),1.2)
        for j in range(8):
            a=j*np.pi/4+rg.uniform(-.15,.15);d=V(np.sin(a),-np.cos(a),0);q=V(np.cos(a),np.sin(a),0)*rg.uniform(-.5,.5);l=rg.uniform(4.9,5.9);o=V(x,y,-8.4);C=line([o+d*1.6+V(0,0,.8),o+d*2.5+V(0,0,-1.2),o+d*3.0+V(0,0,-.68*l)+q*.5,o+d*3.25+V(0,0,-l)+q],.3);c.add(C,np.tile(d,(len(C),1)),rg.uniform(1.25,1.5),.74,.34)
    for s in(1,-1):      # ears: a soft furry back, two tufts at the upper outside, one at the root
        c0=V(s*(9.0 if s>0 else 8.3),-.6,9.6);ax=nz(V(s*.62,-.12,.78));f=nz(V(s*.28,-1,-.02));f=nz(f-ax*(f@ax));sd=np.cross(ax,f)*s;m=c0+ax*2.1-f*2.0;q=X-m;c.F=smin(c.F,((np.sqrt(((q@sd)/3.75)**2+((q@ax)/4.15)**2+((q@f)/1.0)**2)-1)*1.0).astype(np.float32),.8)
        if s*np.sign(np.cross(ax,f)[2]*0+sd[0])<0:sd=-sd
        for an,l,w in((-20,1.5,1.4),(18,1.8,1.5),(56,1.9,1.5),(94,1.7,1.4),(130,1.4,1.3)):
            an=np.radians(an);d=nz(ax*np.cos(an)+sd*np.sin(an));e=nz(sd*np.cos(an)-ax*np.sin(an));C=line([m+d*1.0-f*.7,m+d*2.8-f*.8,m+d*(3.1+l*.5)-f*.6+e*.35,m+d*(3.0+l)-f*.2+e*.7],.3);c.add(C,np.tile(-f,(len(C),1)),w,.6,.6)
    F=nd.gaussian_filter(c.F,.8);mth=np.maximum(np.maximum(np.abs(X[...,0])-8.3,np.abs(X[...,2]-MZ)-6.2),np.maximum(X[...,1]-3.6,-X[...,1]-13));F=np.maximum(F,-mth.astype(np.float32))      # room for the mouth
    # the ear cup stays open
    for s in(1,-1):
        c0=V(s*(9.0 if s>0 else 8.3),-.6,9.6);ax=nz(V(s*.62,-.12,.78));f=nz(V(s*.28,-1,-.02));f=nz(f-ax*(f@ax));sd=np.cross(ax,f);q=X-(c0+ax*2.1);r=np.sqrt(((q@sd)/3.75)**2+((q@ax)/4.15)**2);cut=np.maximum(np.maximum((r-1.0)*3.7,-(q@f)-1.75),(q@f)-3.);F=np.maximum(F,-cut.astype(np.float32))
    v,i,_,_=measure.marching_cubes(F,0.,spacing=(STEP,)*3);v=v+lo;import trimesh,pyfqmr;t=trimesh.Trimesh(v,i[:,::-1],process=True);t.fix_normals();cs=t.split(only_watertight=False);t=max(cs,key=lambda q:len(q.faces));q=pyfqmr.Simplify();q.setMesh(np.asarray(t.vertices),np.asarray(t.faces));q.simplify_mesh(target_count=faces,aggressiveness=5,preserve_border=True,verbose=False);v,i,_=q.getMesh();v=np.asarray(v,float);i=np.asarray(i)
    at=lambda A,p,o=1:nd.map_coordinates(A,((p-lo)/STEP).T,order=o,mode='nearest');Fs=nd.gaussian_filter(F,1.5);n=nz(np.stack([at(g_,v) for g_ in np.gradient(Fs)],-1));fn=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]);i=i[:,::-1] if (fn*n[i[:,0]]).sum()<0 else i
    occ=np.mean([np.clip(1-at(F,v+n*d)/d,0,1.4) for d in(.35,.9,2.)],0);tip=at(nd.gaussian_filter(c.tip,1.2),v);low=sm((-v[:,2]-1)/12)
    LT,MD,SH=V(247,247,253),V(216,213,244),V(158,149,214);col=MD+(LT-MD)*(sm((tip-.18)/.42))[:,None];col=col+(SH-col)*np.clip(.95*sm((occ-.10)/.55)+.14*low,0,.95)[:,None]
    e=cKDTree(t.sample(80000)).query(v)[0];np.savez(out+'/wool.npz',v=v,n=n,col=(col/255)**2.2,i=i);print(c.n,'strands',len(i),'triangles',len(v),'points, open',not trimesh.Trimesh(v,i,process=False).is_watertight,'pieces',len(cs))
if __name__=='__main__':build(sys.argv[1])
