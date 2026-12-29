"""net dressed in the plain shirt and shorts of the locked shape: skin rows show, clothes plain"""
import numpy as np
from mj import out
N=np.load('net.npz');G=np.load('gray_locked.npz');V,F=N['V'],N['F1'];nm=[str(p) for p in N['parts']]
c=G['K'].round(2);cl=np.abs(c[:,0]-.62)>.02;t=G['T'];t=t[cl[t].all(1)];u,i=np.unique(t,return_inverse=True)
from bodyg_locked import sy,SH,U
q=(sy(V)-SH)@U;hid=np.zeros(len(V),bool);P=N['VP'];hid|=np.isin(P,[nm.index('arm_l'),nm.index('arm_r')])&(q<8);hid|=(P==nm.index('leg'))&(V[:,2]>52)
f=F[~np.isin(N['FP'],[nm.index('hips'),nm.index('teeth')])];ok=~np.array([hid[g[g>=0]].all() for g in f]);f=f[ok]
W=np.r_[V,G['V'][u]];out('n2.json',W,np.r_[f,np.c_[i.reshape(-1,3)+len(V),-np.ones(len(t),int)]],np.r_[np.tile([.62,.58,.54],(len(V),1)),np.tile([.42,.43,.46],(len(u),1))])
