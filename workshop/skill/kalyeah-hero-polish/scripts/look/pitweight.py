"""The side of the chest belongs to the ribs: below the armpit the pull of the arm fades out within a few cm. python3 pitweight.py jum|ing IN OUT"""
import sys
from wearlib import *
from pitup import SET
from kidtraps import enc
def run(h,a,b,reach=6.5,most=.55):
    J,v,nn,T,sr,p=load(a);N=J['names'];H=np.array(J['H']);n=len(v);wi=np.frombuffer(base64.b64decode(J['wi']),np.uint8).reshape(n,4).copy();ww=np.frombuffer(base64.b64decode(J['ww']),np.float32).reshape(n,4).copy();ax,az=SET[h]['skin']['to'];M=np.zeros((n,len(N)),np.float32);np.add.at(M,(np.arange(n)[:,None],wi),ww);sp=[N.index(f'spine_0{k}') for k in(3,4,5)]
    for s,q in((1,'l'),(-1,'r')):
        A=H[N.index('upperarm_'+q)];arm=[i for i,m in enumerate(N) if m.endswith('_'+q) and m.startswith('upperarm')];d=(v-A)*[s,1,1];dz=az-d[:,2];side=1-sm((d[:,0]-ax-.35-.40*np.maximum(dz,0))/1.1);k=np.isin(p,['chest','tank'])&(dz>-1.5)&(d[:,0]>-9);want=most*(1-sm((dz+1.)/reach));w=M[:,arm].sum(1);new=np.where(k,np.minimum(w,want*side+w*(1-side)),w);f=np.where(w>1e-6,new/np.maximum(w,1e-6),1.);M[:,arm]*=f[:,None];give=w-new;t=sm((d[:,2]+20)/14.);M[:,sp[0]]+=give*(1-t)*.7;M[:,sp[1]]+=give*((1-t)*.3+t*.7);M[:,sp[2]]+=give*t*.3;print(h,q,'points eased',int((give>.02).sum()),'most',give.max().round(2))
    # soft change from one point to the next, over the skin and over the cloth
    from pitup import lap;K=weld(v,(p=='tank').astype(float));bb=np.isin(p,['chest','arm_l','arm_r','tank']);tt=K[T[bb[T].all(1)]];L=lap(tt,K.max()+1);Y=np.zeros((K.max()+1,len(N)));Y[K[bb]]=M[bb];r=np.zeros(len(Y))
    for s,q in((1,'l'),(-1,'r')):A=H[N.index('upperarm_'+q)];d=(v-A)*[s,1,1]-[ax,0,az];r[K[bb]]=np.maximum(r[K[bb]],(1-sm((np.linalg.norm(d,axis=1)-5)/4))[bb])
    for _ in range(8):Y-=.55*r[:,None]*(L@Y)
    M[bb]=np.maximum(Y[K[bb]],0)
    o=np.argsort(-M,1)[:,:4];w=np.take_along_axis(M,o,1);w/=w.sum(1,keepdims=True);ch=bb;wi[ch]=o[ch];ww[ch]=w[ch];J['wi']=base64.b64encode(wi.astype(np.uint8).tobytes()).decode();J['ww']=enc(ww);json.dump(J,open(b,'w'),separators=(',',':'))
if __name__=='__main__':run(*sys.argv[1:4])
