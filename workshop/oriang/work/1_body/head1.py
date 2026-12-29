"""Head of Oriang, side view first. Starts from the net that lies on the front lines of the sheet; moves the depth onto the drawn profile (prof.py); eyes stay; one closed skull.
cm, eye centre = 0, front = -y"""
import numpy as np
from scipy.interpolate import RBFInterpolator
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));O=np.array([0,-12.45,133.1])
H=np.load('head.npz',allow_pickle=True);V=H['V']-O;F=H['F'];tag=H['tag'].astype(str);PR=np.load('profile.npz')['face']
MID={339:(-1.25,10.1),337:(-1.95,7.98),333:(-2.35,5.37),331:(-2.2,3.45),319:(-1.98,2.2),317:(-1.82,1.46),311:(-1.68,.33),705:(-1.85,-.58),307:(-2.2,-1.29),306:(-2.6,-2.05),117:(-2.98,-2.9),116:(-3.28,-3.45),522:(-3.3,-3.5),27:(-3.6,-3.95),476:(-3.62,-4.05),25:(-3.8,-4.65),92:(-3.45,-5.45),513:(-3.42,-5.5),514:(-2.35,-6.2),1319:(-2.38,-6.95),1353:(-2.68,-7.78),1387:(-2.62,-8.3),1421:(-2.1,-8.85),1455:(-1.,-8.85),1438:(-1.85,-8.98),1472:(-.9,-9.05),1404:(-2.25,-9.35),1370:(-2.38,-9.78),1336:(-2.1,-10.08),69:(-1.78,-10.34),62:(-1.5,-10.64),61:(-1.3,-10.98),60:(-1.22,-11.34),56:(-1.24,-11.78),55:(-1.12,-12.3),64:(-.72,-12.9),122:(.0,-13.45),235:(1.7,-13.9),238:(2.9,-13.8),239:(3.8,-13.6),241:(4.6,-13.35),124:(5.4,-13.25),138:(6.2,-13.55),136:(6.85,-14.7),128:(7.05,-17.8),576:(6.5,-20.4),
 438:(16.6,-6.6),437:(16.2,-7.4),432:(15.85,-8.6),430:(15.6,-10.3),427:(15.5,-12),406:(15.65,-13.6),405:(15.8,-14.8),407:(15.95,-15.6)}
P=[];D=[]
def h(p,d,both=True):
    for s in((1,-1) if both and abs(p[0])>.01 else (1,)):P.append([p[0]*s,p[1],p[2]]);D.append([d[0]*s,d[1],d[2]])
for i,(y,z) in MID.items():h(V[i],(-V[i,0]*.8,y-V[i,1],z-V[i,2]),False)
near=lambda x,z,ymax=9:V[(lambda k:k[np.argmin(((V[k][:,[0,2]]-[x,z])**2).sum(1))])(np.where((V[:,1]<ymax)&(V[:,0]>-.2))[0])]
eye=np.array([t.startswith(('eye','ball')) for t in tag])
for i in np.where(eye)[0][::5]:h(V[i],(0,0,0),False)
for (x,z),d in {(4.0,-8.2):(0,.95,.05),(2.2,-7.4):(0,1.25,0),(2.2,-9.6):(0,1.0,0),(2.1,-5.2):(0,1.45,0),(1.8,-3.8):(0,1.35,0),(2.4,-6.6):(0,1.2,0),(5.2,-5):(0,.35,0),(7,-5):(0,.15,0),(5.2,-8):(0,.45,0),(7,-8):(0,.2,0),(3.5,-11):(0,.35,0),(5.5,-10.5):(0,.3,0),(2.5,-12.3):(0,.1,0),(5,4):(0,.75,0),(8,4):(0,.35,0),(5,8):(0,.8,0),(8.6,1):(0,.2,0),(8.6,-3):(0,.5,0)}.items():h(near(x,z),d)
for p in V[(V[:,0]>9.8)&(V[:,2]>-7)&(V[:,2]<2)&(V[:,1]>6.5)][::4]:h(p,(0,1.35,0))
f=RBFInterpolator(np.array(P),np.array(D),kernel='linear',smoothing=.05);W=V+f(V);W[eye]=V[eye]
# ---- skull: one closed form from the drawn outline and a child's width. Everything above brow and ear lies on it
u=PR[(PR[:,1]>-6)];it=np.argmax(u[:,1]);bk,fr=u[:it+1],u[it:];zf,yf=fr[::-1,1],fr[::-1,0];TOP=u[it,1]
yF=lambda z:np.interp(z,zf,yf);yB=lambda z:np.interp(z,bk[:,1],bk[:,0])
WZ=[-6,-3,0,3,6,8.5,11,13,14.6,15.7,TOP-.1,TOP];WX=[8.9,9.9,10.5,10.85,10.85,10.4,9.2,7.4,5.3,3.0,.9,0]
from scipy.interpolate import PchipInterpolator;wX=PchipInterpolator(WZ,WX)
def skull(p):
    """nearest place on the skull, seen from the axis"""
    z=np.minimum(p[:,2],TOP-.02);a,b=yF(z),yB(z);c=a+(b-a)*.54;w=np.maximum(wX(z),.05);y=p[:,1]-c;d=np.where(y<0,c-a,b-c)+1e-6;n=2.35;r=(np.abs(p[:,0]/w)**n+np.abs(y/d)**n)**(1/n)+1e-9;return np.c_[p[:,0]/r,c+y/r,z]
ear=(np.abs(V[:,0])>9.6)&(V[:,2]<2.2)&(V[:,1]>6)&(V[:,1]<14)
k=np.maximum(sm((W[:,2]-3.4)/2.6),sm((W[:,1]-13.5)/2.5)*sm((W[:,2]+6.5)/3))*(~ear)*(~eye);W+=k[:,None]*(skull(W)-W)
if __name__=='__main__':
    from mj import out
    # cap for the look: rows on the same skull
    A=np.linspace(0,2*np.pi,65)[:-1];Z=np.r_[np.linspace(-4,14,28),np.linspace(14.4,TOP-.03,12)];G=np.array([skull(np.c_[30*np.sin(A),9-30*np.cos(A),np.full(64,z)]) for z in Z]);S=G.reshape(-1,3);n=64;Q=np.array([(r*n+c,r*n+(c+1)%n,(r+1)*n+(c+1)%n,(r+1)*n+c) for r in range(len(Z)-1) for c in range(n)]);y=S[Q].mean(1)
    keep=((y[:,2]>4.8+1.0*np.exp(-(y[:,1]-3)**2/20)*0)&(y[:,2]>9.0-(y[:,1]+2)*.42))|((y[:,1]>14.2)&(y[:,2]>-3.4));Q=Q[keep]
    np.savez('head1.npz',V=W+O,F=F,S=S+O,Q=Q)
    VV=np.r_[W,S-[0,0,0]];FF=np.r_[F,Q+len(W)];out('h1.json',VV+O,FF,np.tile([.55,.5,.46],(len(VV),1)))
    from sidenum import marks,nums;T=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
