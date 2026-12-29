"""Lifts the armpit to its place: under the shoulder joint, not outside of it. The bottom line of the armpit moves up along the underside of the arm and inward, everything round it follows softly, so the arm keeps its thickness.
python3 pitup.py jum|ing|nrd IN.json OUT.json"""
import sys
from wearlib import *
from kidtraps import enc
from scipy.sparse import diags,csr_matrix
from scipy.sparse.linalg import spsolve
SET=dict(jum=dict(skin=dict(parts=('chest','arm_l','arm_r'),at=(2.7,-9.6),to=(-.4,-6.0),r=5.,down=17.,far=15.),cloth=dict(parts=('tank',),up=3.0,inn=1.2,w=14.)),
         ing=dict(skin=dict(parts=('chest','arm_l','arm_r'),at=(.2,-7.3),to=(-1.5,-5.6),r=4.,down=14.,far=13.),cloth=dict(parts=('tank',),up=1.5,inn=.4,w=10.)),
         nrd=dict(skin=dict(parts=('shirt',),at=(1.2,-14.),to=(-1.6,-10.2),r=4.5,down=17.,far=15.,cl=1)))
def lap(t,n):
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);W=csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n));W.data[:]=1;d=np.asarray(W.sum(1)).ravel();d[d==0]=1;return diags(np.ones(n))-diags(1/d)@W
def run(h,a,b):
    J,v,nn,T,sr,p=load(a);N=J['names'];H=np.array(J['H']);A=H[N.index('upperarm_l')];Q=SET[h];S=Q['skin'];b_=np.isin(p,S['parts']);t=T[b_[T].all(1)];I=weld(v);n=I.max()+1;X=np.zeros((n,3));X[I]=v;tw=I[t];tw=tw[(tw[:,0]!=tw[:,1])&(tw[:,1]!=tw[:,2])&(tw[:,2]!=tw[:,0])]
    G=np.cross(X[tw[:,1]]-X[tw[:,0]],X[tw[:,2]]-X[tw[:,0]]);M=np.zeros((n,3))
    for k in range(3):np.add.at(M,tw[:,k],G)
    M=nz(M);L=lap(tw,n);cv=-((L@X)*M).sum(1);W=v.copy();D=np.zeros((n,3))
    for s in(1,-1):
        d=(X-A*[s,1,1])*[s,1,1];on=np.zeros(n,bool);on[np.unique(tw)]=1;dist=np.hypot(d[:,0]-S['at'][0],d[:,2]-S['at'][1]);k=on&(dist<S['r'])&(abs(d[:,1])<4.2)&(cv>.10);y=d[:,1];mv=np.array([S['to'][0]-S['at'][0],0,S['to'][1]-S['at'][1]]);g=1-sm((abs(y)-1.5)/4.5)
        print(h,s,'bottom line of the armpit:',k.sum(),'points');
        if s==1:print(d[k][np.argsort(d[k][:,1])].round(1).tolist())
        # the line lands where it should: every point goes to the wanted place, softer to front and back
        tg=np.zeros((n,3));tg[k]=(np.array([S['to'][0],0,S['to'][1]])-d[k]*[1,0,1])*[1,0,1]*g[k][:,None]*.75+mv*g[k][:,None]*.25
        roi=on&(np.linalg.norm((d-[S['at'][0],0,S['at'][1]])*[1,1,1. ],axis=1)<S['far'])&(d[:,2]<.5)&(d[:,2]>S['at'][1]-S['down']);un=np.where(roi&~k)[0];fx=np.where(~roi|k)[0];B=(L.T@L).tocsr();
        for c in(0,2):D[un,c]+=0;x=np.zeros(n);x[k]=tg[k,c];x[un]=spsolve(B[un][:,un].tocsc(),-(B[un][:,fx]@x[fx]));D[:,c]+=x*(s if c==0 else 1)
    W[b_]+=D[I[b_]]
    if 'cloth' in Q:
        C=Q['cloth'];m=np.isin(p,C['parts']);tt=T[m[T].all(1)];P=v[m]
        for l in loops(tt,v,I):
            c=X[l];s=np.sign(c[:,0].mean())
            if abs(c[:,0].mean())<8 or c[:,2].min()<90:continue
            # the whole lower half of the hole goes along, so it stays round
            z0,z1=c[:,2].min(),c[:,2].max();q=np.clip((z1-c[:,2])/(z1-z0),0,1);u=sm(q/.95);mv=np.c_[-s*C['inn']*u,0*u,C['up']*u];e=np.linalg.norm(P[:,None]-c[None],axis=2);w=np.exp(-(e/2.2)**2+(e.min(1,keepdims=True)/2.2)**2);w/=w.sum(1,keepdims=True);near=e.min(1);f=1-sm(near/C['w'])*1.;f=np.where(P[:,0]*s<4,f*sm((P[:,0]*s-1)/3),f);W[m]+=(w@mv)*f[:,None];print('armhole',s,'bottom',z0.round(1),'->',(z0+C['up']).round(1))
    al=b_|(np.isin(p,Q['cloth']['parts']) if 'cloth' in Q else False);ta=T[al[T].all(1)];K=weld(v,np.isin(p,['tank','shirt']).astype(float))
    def nor(Y):
        o=np.zeros((K.max()+1,3));q=Y[ta];g=nz(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))
        for i in range(3):e1,e2=nz(q[:,(i+1)%3]-q[:,i]),nz(q[:,(i+2)%3]-q[:,i]);np.add.at(o,K[ta[:,i]],g*np.arccos(np.clip((e1*e2).sum(1),-1,1))[:,None])
        return nz(o)[K]
    a1,b1=nor(v),nor(W);k=abs(b1-a1).max(1)>1e-4;nn[k]=nz(nn[k]+(b1-a1)[k]);g=lambda Y:np.cross(Y[ta[:,1]]-Y[ta[:,0]],Y[ta[:,2]]-Y[ta[:,0]]);f=((g(W)*g(v)).sum(1)<0);print('largest move',np.linalg.norm(W-v,axis=1).max().round(1),'turned faces',int(f.sum()))
    J['v']=enc(W);J['nn']=enc(nn);json.dump(J,open(b,'w'),separators=(',',':'))
if __name__=='__main__':run(*sys.argv[1:4])
