"""lays Jopay's sculpted hair closer to her head, as decided for the third hero: 2 to 3.5 cm off the skull behind, closing in at the nape, no visor in front, top as high as on the sheet.
The skull is the traced head of headtrace.py. The width seen from the front stays, it is right on the sheet. python3 hairfit.py IN OUT"""
import sys,shutil,numpy as np
CHIN,EYE,BROW=141.2,157.95,-14.6
h=(EYE-CHIN)/.485;l=h*18/19.1;w=h*14.2/19.1;TOP=CHIN+h;C=np.array([0,BROW+l/2,TOP-.40*h]);RD=np.array([w/2,l/2,TOP-C[2]]);sm=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
def skull(d,p=2.25):d=np.asarray(d,float);return (np.abs(d/RD)**p).sum(-1)**(-1/p)
AN=[0,15,30,45,60,75,90,105,120,135,150,165,180]
WANT=[3.1,3.3,3.7,4.4,5.4,6.7,7.9,8.0,6.7,5.2,4.0,3.2,2.9]
# width at every height as traced on the sheet, on her right and left. Below the eyes nothing changes
from scipy.ndimage import gaussian_filter1d as _g
WZ=np.arange(140,196,.5);_w=lambda q:_g(np.interp(WZ,[153,158,164,170,176,181,186],q),4)
WR=_w([1,.955,.93,.93,.89,.86,.84]);WL=_w([1,.955,.945,.925,.915,.905,.905])
def fit(V,N,cur):
    V=V.copy();y,z=V[:,1]-C[1],V[:,2]-C[2];t=np.degrees(np.arctan2(z,y));u=np.radians(AN);sk=skull(np.stack([0*u,np.cos(u),np.sin(u)],1));s=(sk+WANT)/(sk+cur);from_=lambda q:np.interp(q,AN,s)
    from scipy.interpolate import PchipInterpolator as PC
    S=PC(AN,s)
    def go(P):
        P0=P;P=P.copy();y,z=P[:,1]-C[1],P[:,2]-C[2];t=np.degrees(np.arctan2(z,y));k=S(np.clip(t,0,180));up=z>0
        kb=np.interp(z,[-40,-34,-27,-20,-12,-5,0],[.90,.86,.80,.80,.84,S(0)*.995,S(0)]);kf=1+(S(180)-1)*sm((z+9)/9)
        # smooth over the middle line, so nothing breaks at the ears
        m=sm((y+7)/14);low=kf*(1-m)+kb*m;f=np.where(up,k,low);a=sm(z/4);g=low*(1-a)+k*a;P[:,1]=C[1]+y*g;kr=np.interp(P0[:,2],WZ,WR);kl=np.interp(P0[:,2],WZ,WL);b_=sm((P[:,0]+4)/8);P[:,0]*=kr*(1-b_)+kl*b_;P[:,2]=np.where(up,C[2]+z*(1+(k-1)*sm(z/6)),P[:,2]);return P
    e=.05;O=go(V);J=np.stack([(go(V+e*np.eye(3)[i])-go(V-e*np.eye(3)[i]))/(2*e) for i in range(3)],2);n=np.einsum('nij,nj->ni',np.linalg.inv(J).transpose(0,2,1),N);return O,n/np.linalg.norm(n,axis=1)[:,None]
def reach(V):
    c=np.abs(V[:,0])<16;y,z=V[c,1]-C[1],V[c,2]-C[2];t=np.degrees(np.arctan2(z,y));r=np.hypot(y,z);u=np.radians(AN);sk=skull(np.stack([0*u,np.cos(u),np.sin(u)],1));return np.array([np.percentile(r[np.abs((t-a+180)%360-180)<4],98.5) for a in AN])-sk
if __name__=='__main__':
    I,O=sys.argv[1:3];z=dict(np.load(I+'_m.npz'));cur=reach(z['v']);v,n=fit(z['v'].astype(float),z['n'].astype(float),cur);print('off the skull before',cur.round(1).tolist());print('after ',reach(v).round(1).tolist(),'top',v[:,2].max().round(1),'front/back',v[:,1].min().round(1),v[:,1].max().round(1))
    z['v']=v.astype(z['v'].dtype);z['n']=n.astype(z['n'].dtype);np.savez(O+'_m.npz',**z);[shutil.copy(I+f'_{q}.png',O+f'_{q}.png') for q in'cnr']
