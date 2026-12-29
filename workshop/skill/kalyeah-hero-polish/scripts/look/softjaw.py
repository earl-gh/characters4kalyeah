"""A child has a soft round jaw. Rounds chin, underside and the corner to the throat; sideways nothing moves and the lowest line of the jaw from the front stays.
python3 softjaw.py HERO IN.json OUT.json [rounds]"""
import sys,json,base64,numpy as np
import scipy.sparse as sp
from midl import load
from wearlib import *
from sidenum import cut,marks
TH={'nar':1.5,'jum':1.2,'ing':-.8}    # in front of the throat, the neck must not count as chin
LI={'nar':-6.3,'jum':-7.7,'ing':-8.6}
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def run(k,a,b,it=14):
    J,v,nn,T,sr,p=load(a);T=T.reshape(-1,3);c=np.array(J['eyes']['l']['c'],float);O=np.array([0,c[1],c[2]]);hd=np.where(p=='head')[0]
    ball=set(np.where(np.isin(sr,J['eyes']['l']['i']+J['eyes']['r']['i']))[0]);t=T[(p=='head')[T].all(1)];u,Q=np.unique(np.round(v,3),axis=0,return_inverse=True);Q=Q.ravel();q=u-O;F=Q[t]
    E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];E=np.r_[E,E[:,::-1]];n=len(u);A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr();A.data[:]=1
    ed=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1);W=sp.coo_matrix((1/(ed+.15),(E[:,0],E[:,1])),(n,n)).tocsr();d=np.asarray(W.sum(1)).ravel();d[d==0]=1;W=sp.diags(1/d)@W
    x,y,z=np.abs(q[:,0]),q[:,1],q[:,2];top=LI[k]-.35+(4.0+LI[k]*-.0-(-LI[k]-4.6)*0-0)*0+np.interp(y,[-2.5,1.5],[0,-LI[k]-5.0]);m=sm((top-z)/1.5)*sm((z+19)/3)*sm((7.5-y)/3.);m[np.setdiff1d(np.arange(n),np.unique(F))]=0
    # open edges (lips, neck end) stay
    ec=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr();op=np.unique(E[np.asarray(ec[E[:,0],E[:,1]]).ravel()<2]);m[op]=0;m*=1-.45*sm((y+1)/2.5)      # the corner to the throat gets less, or the jaw melts into the neck
    X=q.copy()
    for i in range(it):N=W@X;X[:,1:]+=(.55*m[:,None]*(N-X)[:,1:])
    # the lowest line from the front: give back what the rounding took, by distance from the middle
    fr=(y<TH[k])&(m>.02)&(z>-15.5);gx=np.arange(-6.5,6.6,.5)
    def lowest(P):          # lowest height of the chin and jaw edge, on the net itself, at each place beside the middle
        o=np.full(len(gx),np.inf);f=F[fr[F].any(1)]
        for a_,b_ in((0,1),(1,2),(2,0)):
            A_,B_=P[f[:,a_]],P[f[:,b_]]
            for h,g in enumerate(gx):
                k2=((A_[:,0]<=g)!=(B_[:,0]<=g))&(A_[:,1]<TH[k])&(B_[:,1]<TH[k])
                if k2.any():s_=(g-A_[k2,0])/(B_[k2,0]-A_[k2,0]);o[h]=min(o[h],(A_[k2,2]+s_*(B_[k2,2]-A_[k2,2])).min())
        return np.where(np.isinf(o),np.nan,o)
    L0=lowest(q)
    for _ in range(6):
        L1=lowest(X);gap=np.nan_to_num(L0-L1);gap=np.convolve(np.pad(gap,1,mode='edge'),[.25,.5,.25],'valid');zl=np.interp(q[:,0],gx,np.where(np.isnan(L1),-14,L1));X[:,2]+=np.interp(q[:,0],gx,gap)*sm((zl+3.2-X[:,2])/3.2)*sm((4.5-X[:,1])/5)*sm(m/.25)*sm((7.5-x)/2)
    w=(X+O)[Q];fl=np.isin(p,['head']);w[~fl]=v[~fl]
    fn=lambda P:np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]])
    def nor(P):
        o=np.zeros((n,3));f=fn(P)
        for i in range(3):np.add.at(o,Q[t[:,i]],f)
        return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
    g=np.where(fl&(m[Q]>0))[0];mm=m[Q[g]][:,None];n2=nn.copy();s=nn[g]*(1-sm(mm*2))+nor(w)[Q[g]]*sm(mm*2);n2[g]=s/np.linalg.norm(s,axis=1)[:,None]
    enc=lambda x:base64.b64encode(np.asarray(x,np.float32).tobytes()).decode();J['v']=enc(w);J['nn']=enc(n2);json.dump(J,open(b,'w'),separators=(',',':'))
    M0,M1=[cut((P-O),t).reshape(-1,2) for P in(v,w)];print(k,'left',np.round(L0-lowest(X),2).tolist()[8:19],'moved max %.2f'%np.linalg.norm(w-v,axis=1).max(),'sideways %.3f'%abs(w-v)[:,0].max(),'turned',int(((fn(w)*fn(v)).sum(1)<0).sum()),'lowest from front changed by %.2f max'%np.nanmax(abs(lowest(X)-L0)))
if __name__=='__main__':run(*sys.argv[1:4],*(map(int,sys.argv[4:5])))
