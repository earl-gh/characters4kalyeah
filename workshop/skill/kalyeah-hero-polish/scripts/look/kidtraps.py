"""A child has a small neck muscle: slim neck, small soft corner, gentle fall to the shoulder. Skin, shirt and towel move together. python3 kidtraps.py jum|ing IN.json OUT.json"""
import sys,json,base64,numpy as np
from midl import load
from scipy.interpolate import PchipInterpolator as PI
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12);enc=lambda a:base64.b64encode(np.ascontiguousarray(a,np.float32).tobytes()).decode()
# all: skin and cloth, cm down by distance from the middle; skin: more for the skin alone; neck: cm in, middle height, half height
C=dict(jum=dict(all=([0,4.6,6,7,8,9,10,11,12,13,14,15,16,40],[0,0,-.5,-.6,-.55,-.5,-.65,-.85,-.75,-.7,-.4,-.2,0,0]),skin=([0,4.6,5.6,6.6,7,8,9,10,40],[0,0,-.6,-.75,-.7,-.55,-.25,0,0]),cloth=([0,6,7,8,8.8,9.6,10.6,40],[0,-.3,-.5,-.55,-.4,-.15,0,0]),neck=(1.1,125.4,3.),ztop=125.4),
 ing=dict(all=([0,4.6,6,7,8,9,10,11,12,13,14,16,40],[0,0,-.4,-.5,-.55,-.6,-.6,-.6,-.5,-.35,-.2,0,0]),skin=([0,4.6,5.6,6.6,7,8,9,10,11,40],[0,0,-.6,-.8,-.75,-.6,-.3,-.1,0,0]),cloth=([0,6,7,8,8.8,9.6,10.6,40],[0,-.35,-.6,-.65,-.5,-.2,0,0]),neck=(1.2,124.2,3.2),ztop=124.6))
def run(h,a,b):
    c=C[h];J,v,nn,T,sr,p=load(a);w=v.copy();x,y,z=np.abs(v[:,0]),v[:,1],v[:,2]
    skin=np.isin(p,['chest','head','side','gone','arm_l','arm_r']);part=skin|np.isin(p,['tank','towel','towelskin'])
    Y=1-sm((np.abs(y-1.5)-3.5)/6.5);top=np.where(p=='head',1-sm((z-c['ztop'])/3.6),1);X=np.minimum(x,40)
    dz=(PI(*c['all'])(X)+PI(*c['skin'])(X)*skin+PI(*c['cloth'])(X)*(p=='tank'))*Y*sm((z-109)/10)*top
    n,m,r=c['neck'];dx=-n*sm((x-3.)/3.2)*(1-sm((x-8)/4))*np.clip(1-((z-m)/r)**2,0,1)**2*sm((y+4.)/2.5)*skin
    w[part,2]+=dz[part];w[:,0]+=np.sign(v[:,0])*dx
    t=T[part[T].all(1)];_,W=np.unique(np.round(v,3),axis=0,return_inverse=True);W=W.ravel()*4+np.where(p=='tank',1,np.where(p=='towel',2,np.where(p=='towelskin',3,0)));_,W=np.unique(W,return_inverse=True)
    def nor(X):
        o=np.zeros((W.max()+1,3));n_=nz(np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]))
        for i in range(3):e1,e2=nz(X[t[:,(i+1)%3]]-X[t[:,i]]),nz(X[t[:,(i+2)%3]]-X[t[:,i]]);np.add.at(o,W[t[:,i]],n_*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
        return nz(o)[W]
    A,B=nor(v),nor(w);k=part&(np.abs(B-A).max(1)>1e-4);nn[k]=nz(nn[k]+(B-A)[k]);J['v']=enc(w);J['nn']=enc(nn);json.dump(J,open(b,'w'),separators=(',',':'))
    f=lambda X:np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);print(h,'down',dz[part].min().round(2),'in',dx.min().round(2),'turned faces',int(((f(w)*f(v)).sum(1)<0).sum()))
if __name__=='__main__':run(*sys.argv[1:4])
