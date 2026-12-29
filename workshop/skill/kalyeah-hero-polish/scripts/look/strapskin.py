"""Skin under the edge of an armhole steps back a little, so it does not come through the trim when the arm swings. python3 strapskin.py IN OUT"""
import sys
from wearlib import *
from kidtraps import enc
J,v,nn,T,sr,p=load(sys.argv[1]);K=weld(v,(p=='tank').astype(float));X=np.zeros((K.max()+1,3));X[K]=v;L=[X[l] for l in loops(T[(p=='tank')[T].all(1)],v,K)];w=v.copy();a=np.isin(p,['chest','arm_l','arm_r','head'])
for l in L:
    if abs(l[:,0].mean())<8 or l[:,2].min()<90:continue
    s=np.sign(l[:,0].mean());c=l.mean(0);d,i=cKDTree(l).query(v);out=np.linalg.norm((v-c)*[0,1,1],axis=1)-np.linalg.norm((l[i]-c)*[0,1,1],axis=1);k=a*(v[:,0]*s>4)*(1-sm((d-1.6)/2.2))*sm((out+.7)/1.);k*=1-sm((v[:,2]-117)/3);w-=nn*(.42*k)[:,None];print('eased',int((k>.05).sum()))
J['v']=enc(w);json.dump(J,open(sys.argv[2],'w'),separators=(',',':'))
