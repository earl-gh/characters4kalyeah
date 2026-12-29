"""side view of Jumong. Only the depth changes, so the front view keeps the lines of the sheet. python3 jprofile.py IN.json OUT.json"""
import sys,json,importlib.util,numpy as np
from scipy.interpolate import PchipInterpolator,RBFInterpolator
from midl import load
from midp import prof
sp=importlib.util.spec_from_file_location('pf',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'profile.py'));pf=importlib.util.module_from_spec(sp);sp.loader.exec_module(pf);sm,nz=pf.sm,pf.nz
# target middle line: height from the eye, depth. Straight soft bridge, small tip, lips that touch, chin under the lips
TG=[(3,-16.53),(1.5,-16.30),(.5,-16.10),(-.4,-15.99),(-1.1,-16.02),(-1.8,-16.22),(-2.5,-16.55),(-3.2,-16.98),(-3.8,-17.38),(-4.3,-17.69),(-4.75,-17.84),(-5.2,-17.76),(-5.7,-17.42),(-6.2,-16.92),(-6.7,-16.50),(-7.1,-16.38),(-7.45,-16.35),(-7.9,-16.02),(-8.3,-16.00),(-8.8,-15.97),(-9.3,-15.72),(-9.9,-15.47),(-10.5,-15.42),(-11.2,-15.47),(-11.8,-15.50),(-12.4,-15.36),(-12.9,-14.98),(-13.3,-14.4)]
LP=[(-6.7,-.02),(-7.2,-.05),(-7.9,-.33),(-8.4,-.33),(-8.9,-.30),(-9.4,-.42),(-10.,-.62)]
# how far to the side each height takes part: full width, end width
WD=[(3,.5,1.6),(-1,.5,1.7),(-3,.5,1.8),(-4.5,.6,2.2),(-6,.7,2.4),(-7,1.4,4.2),(-8.5,1.8,4.8),(-10,1.6,5.6),(-12,1.8,6.5),(-14,1.8,6.5)]
def run(a,b,st=2.):
    J,v,nn,T,sr,p=load(a);c=np.array(J['eyes']['l']['c']);ez=c[2];zs=np.arange(3,-13.31,-.1);cur=prof(v,T,p,ez,zs);t=np.array(TG)[::-1];tg=PchipInterpolator(t[:,0],t[:,1])(zs);d=tg-cur;g=np.exp(-.5*(np.arange(-6,7)/st)**2);g/=g.sum();d=np.convolve(np.pad(d,6,mode='edge'),g,'valid');d*=sm((3-zs)/1.5)
    if st==2:      # the lips move as one piece: a straight step from above the upper to below the lower lip keeps their own round form
        L=(zs<LP[0][0])&(zs>LP[-1][0]);q=np.array(LP)[::-1];d[L]=PchipInterpolator(q[:,0],q[:,1])(zs[L])
    else:d*=1-sm((-6.6-zs)/.3)*sm((zs+9.9)/.3)
    f=lambda z:np.interp(z,np.r_[zs[::-1]],d[::-1]);W=np.array(WD)[::-1];ball=np.isin(sr,J['eyes']['l']['i']+J['eyes']['r']['i'])&(p=='head');m=np.where(np.isin(p,('head','teeth'))&~ball)[0]
    x,z=np.abs(v[m,0]),v[m,2]-ez;lo,hi=np.interp(z,W[:,0],W[:,1]),np.interp(z,W[:,0],W[:,2]);r=np.sqrt(((v[m,0]-0)/1)**2);k=sm((hi-x)/(hi-lo))*sm((c[1]+3.5-v[m,1])/5.5);D_=np.zeros(len(v));D_[m]=f(z)*k;w=v.copy();w[:,1]+=D_
    D=700.;g=(D+w[:,1]+10)/(D+v[:,1]+10);cz=ez-.12-185/46.;w[m,0]*=g[m];w[m,2]=cz+(w[m,2]-cz)*g[m]
    t=T[np.isin(p,('head','teeth'))[T].all(1)];_,Q=np.unique(np.round(v,3),axis=0,return_inverse=True);Q=Q.ravel()
    fn=lambda X:np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]])
    def nor(X):
        o=np.zeros((Q.max()+1,3));n_=nz(fn(X))
        for i in range(3):e1,e2=nz(X[t[:,(i+1)%3]]-X[t[:,i]]),nz(X[t[:,(i+2)%3]]-X[t[:,i]]);np.add.at(o,Q[t[:,i]],n_*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
        return nz(o)[Q]
    nn[m]=nz(nn[m]+(nor(w)-nor(v))[m]);J['v']=pf.enc(w.astype(np.float32));J['nn']=pf.enc(nn.astype(np.float32));json.dump(J,open(b,'w'),separators=(',',':'))
    print('back',D_.max().round(2),'forward',-D_.min().round(2),'turned faces',int(((fn(w)*fn(v)).sum(1)<0).sum()),'head triangles',len(t))
if __name__=='__main__':
    a,b=sys.argv[1:3];run(a,b)
    for st in(1.6,1.3,1.3):run(b,b,st)      # what is left after a step is measured again
    J,v,nn,T,sr,p=load(b);t=np.array(TG);e=prof(v,T,p,J['eyes']['l']['c'][2],t[:,0])-t[:,1];print('left over',np.abs(e).mean().round(3),np.abs(e).max().round(2),'at',t[np.abs(e).argmax(),0])
