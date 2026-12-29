"""Jumong: the shoulder slopes down from the neck, the back flows on from the nape. One field moves skin, shirt and towel together. python3 shoulderback.py IN.json OUT.json"""
import sys,json,base64,numpy as np
from midl import load
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12);enc=lambda a:base64.b64encode(np.ascontiguousarray(a,np.float32).tobytes()).decode()
from scipy.interpolate import PchipInterpolator as PI
def run(a,b):
    J,v,nn,T,sr,p=load(a);w=v.copy();x,y,z=np.abs(v[:,0]),v[:,1],v[:,2]
    part=np.isin(p,['chest','tank','towel','towelskin','side','gone','head','arm_l','arm_r'])
    # 1 the slope from the neck to the end of the shoulder
    h=PI([4.5,7,8.5,9.5,10.5,12,13.5,15.5,40],[0,.55,1.15,1.35,1.25,.85,.45,0,0])(np.minimum(x,40));dz=h*(1-sm((np.abs(y-1.5)-3.)/6.5))*sm((z-111)/9)
    dz*=np.where(p=='head',1-sm((z-124.8)/3.5),1)
    # 2 the back: depth of the skin on the middle line and 5 cm beside it
    Z=[96,100,104,106,108,110,112,114,116,118,120,122,124];d0=PI(Z,[0,1.2,2.5,2.4,2.1,1.6,1.1,.6,.1,-.3,-.75,-.3,0]);d5=PI(Z,[0,1.1,2.2,1.7,1.3,1.0,.6,.2,-.1,-.3,-.8,-.5,0])
    q=np.clip(z,96,124);k=sm(np.minimum(x,5)/5);dy=(d0(q)*(1-k)+d5(q)*k)*(1-sm((x-5)/8.5))*sm((y-.5)/3.5)*((z>96)&(z<124))
    dy*=np.isin(p,['chest','side'])
    # the collar of the shirt and the towel on it come to the skin
    c=PI([100,108,112,114,116,118,121,127],[0,0,-.15,-.35,-.6,-.75,-.6,-.6])(np.clip(z,100,127))*(1-sm((x-5)/6))*sm((y-2)/4)*np.isin(p,['tank','towel','towelskin','gone'])
    w[part,2]+=dz[part];w[part,1]+=(dy+c)[part]
    t=T[part[T].all(1)];_,W=np.unique(np.round(v,3),axis=0,return_inverse=True);W=W.ravel()
    lay=np.where(np.isin(p,['tank']),1,np.where(p=='towel',2,np.where(p=='towelskin',3,0)));W=W*4+lay;_,W=np.unique(W,return_inverse=True)
    def nor(X):
        o=np.zeros((W.max()+1,3));n_=nz(np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]))
        for i in range(3):e1,e2=nz(X[t[:,(i+1)%3]]-X[t[:,i]]),nz(X[t[:,(i+2)%3]]-X[t[:,i]]);np.add.at(o,W[t[:,i]],n_*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
        return nz(o)[W]
    m=part&(np.abs(w-v).max(1)>1e-4)|(p=='chest');A,B=nor(v),nor(w);nn[m]=nz(nn[m]+(B-A)[m])
    J['v']=enc(w);J['nn']=enc(nn);json.dump(J,open(b,'w'),separators=(',',':'));f=lambda X:np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);print('up',dz[part].max().round(2),'back',dy.max().round(2),dy.min().round(2),'turned',int(((f(w)*f(v)).sum(1)<0).sum()))
if __name__=='__main__':run(*sys.argv[1:3])
