"""The folds of the armpit ride on the collar bone and shoulder blade, not on the ribs: a part of the pull of the spine goes to the clavicle, most at the armpit, none 15 cm below. The armhole of the shirt goes along.
python3 pitgirdle.py IN OUT [skin share] [cloth share]"""
import sys
from wearlib import *
from kidtraps import enc
def run(a,b,ks=.8,kc=.6):
    J,v,nn,T,sr,p=load(a);N=J['names'];H=np.array(J['H']);n=len(v);wi=np.frombuffer(base64.b64decode(J['wi']),np.uint8).reshape(n,4).copy();ww=np.frombuffer(base64.b64decode(J['ww']),np.float32).reshape(n,4).copy();M=np.zeros((n,len(N)));np.add.at(M,(np.arange(n)[:,None],wi),ww);M0=M.copy();sp=[N.index(f'spine_0{k}') for k in(1,2,3,4,5)]
    for s,q in((1,'l'),(-1,'r')):
        A=H[N.index('upperarm_'+q)];d=(v-A)*[s,1,1];x,z=d[:,0],-d[:,2]
        f=np.where(np.isin(p,['chest','arm_'+q]),ks*sm((x+9)/7)*(1-sm((z-6)/9)),0)+np.where(p=='tank',kc*sm((x+9)/7)*(1-sm((z-11)/12)),0)
        f*=sm((z+3)/4)              # the top of the shoulder is right already
        g=M[:,sp].sum(1)*f;M[:,sp]*=(1-f)[:,None];M[:,N.index('clavicle_'+q)]+=g;print(q,'points',int((g>.03).sum()),'most',g.max().round(2))
    k=abs(M-M0).max(1)>1e-5;o=np.argsort(-M,1)[:,:4];w=np.take_along_axis(M,o,1);w/=w.sum(1,keepdims=True);wi[k]=o[k];ww[k]=w[k];J['wi']=base64.b64encode(wi.tobytes()).decode();J['ww']=enc(ww);json.dump(J,open(b,'w'),separators=(',',':'))
if __name__=='__main__':run(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:5]))
