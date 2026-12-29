"""The shoulder muscle and upper arm of Inggo follow the outline of the sheet. Only the outer and upper side comes in, skin and shirt edge move together. python3 deltoid.py IN.json OUT.json"""
import sys,json,numpy as np
from midl import load
from bk import samp
from kidtraps import sm,nz,enc
from scipy.interpolate import PchipInterpolator as PI
# outline of the sheet from the front, mean of both sides: distance from the middle, height, cm
SHEET=np.array([(11.0,120),(14.6,118),(18.3,116),(19.85,114),(20.85,112),(21.65,110),(22.6,108),(24.05,106),(25.65,104),(26.9,102),(28.3,100),(30.8,98),(32.9,96),(34.55,94)])
def run(a,b):
    J,v,nn,T,sr,p=load(a);H=np.array(J['H']);N=J['names'];A=H[N.index('upperarm_l')];L=H[N.index('lowerarm_l')];D=nz((L-A)*[1,0,1]);n=np.array([-D[2],0,D[0]]);q=lambda P:((P-A)@D,(P-A)@n)
    P=np.concatenate([samp(v,T,p,k,9) for k in('chest','arm_l')]);P=P[P[:,0]>8];s,u=q(P);S=np.arange(-7,21,1.);R=np.array([u[abs(s-t)<.5].max() for t in S]);ss,su=q(np.c_[SHEET[:,0],0*SHEET[:,0]+A[1],SHEET[:,1]]);o=np.argsort(ss);W=np.interp(S,ss[o],su[o]);r=np.clip(W/R,.7,1.);print('along the arm',S[::3]);print('outline now  ',R[::3].round(1));print('sheet        ',W[::3].round(1))
    from scipy.ndimage import gaussian_filter1d
    r=gaussian_filter1d(r,1.6,mode='nearest');f=PI(S,r)
    w=v.copy();mv=np.isin(p,['chest','arm_l','arm_r','tank']);sg=np.where(v[:,0]>=0,1.,-1.);M=v.copy();M[:,0]*=sg;s,u=q(M);t=np.clip(s,-7,20);k=(1-f(t))*sm((s+9.5)/5.5)*(1-sm((s-13)/8))*sm((M[:,0]-np.where(p=='tank',7.5,10.))/np.where(p=='tank',5.5,5.5))*mv
    du=-np.maximum(u,0)*k*sm(u/1.5);y=M[:,1]-A[1];dy=-y*.10*sm((s+3)/6)*(1-sm((s-13)/8))*sm((M[:,0]-13)/5)*mv*np.isin(p,['arm_l','arm_r','chest'])
    w[:,0]+=sg*du*n[0];w[:,2]+=du*n[2];w[:,1]+=dy
    tt=T[mv[T].all(1)];_,I=np.unique(np.c_[np.round(v,3),p=='tank'],axis=0,return_inverse=True);I=I.ravel()
    def nor(X):
        o=np.zeros((I.max()+1,3));g=nz(np.cross(X[tt[:,1]]-X[tt[:,0]],X[tt[:,2]]-X[tt[:,0]]))
        for i in range(3):e1,e2=nz(X[tt[:,(i+1)%3]]-X[tt[:,i]]),nz(X[tt[:,(i+2)%3]]-X[tt[:,i]]);np.add.at(o,I[tt[:,i]],g*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
        return nz(o)[I]
    B,C=nor(v),nor(w);k=mv&(abs(C-B).max(1)>1e-4);nn[k]=nz(nn[k]+(C-B)[k]);g=lambda X:np.cross(X[tt[:,1]]-X[tt[:,0]],X[tt[:,2]]-X[tt[:,0]]);print('moved up to',np.linalg.norm(w-v,axis=1).max().round(2),'turned faces',int(((g(w)*g(v)).sum(1)<0).sum()));J['v']=enc(w);J['nn']=enc(nn);json.dump(J,open(b,'w'),separators=(',',':'))
if __name__=='__main__':run(*sys.argv[1:3])
