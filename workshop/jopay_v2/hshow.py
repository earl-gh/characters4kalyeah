"""hair draft and head in one picture: hshow.py OUT.pkl-start picture"""
import sys,pickle,numpy as np;from mj import out;O=sys.argv[1]
v,f=pickle.load(open(O+'_lo.pkl' if len(sys.argv)<4 else O+'_hi.pkl','rb'));h=np.load('headj.npz');n=len(v);F=h['F'].copy();F[F>=0]+=n
out('hd.json',np.r_[v,h['V']],np.r_[np.c_[f,-np.ones(len(f),int)],F],np.r_[np.tile([.30,.29,.29],(n,1)),np.tile([.8,.55,.35],(len(h['V']),1))])
