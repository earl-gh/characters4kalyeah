"""thickness of the rolled edges of the shirt, and air between shirt and skin or shorts, cm. python3 thick.py"""
import pickle,numpy as np
from scipy.spatial import cKDTree
Q=pickle.load(open('parts.pkl','rb'));V=Q['P']['tank'][0];NT=Q['NT'];o=NT
for l in('collar','cuff_l','cuff_r','hem'):
    k=len(Q['RG'][l]);a=np.linalg.norm(V[o:o+k]-V[Q['RG'][l]],axis=1);b=V[o+k:o+2*k];up=np.linalg.norm(b-V[o:o+k],axis=1);d=cKDTree(V[:NT]).query(b)[0];print(l,'edge %.2f, inner layer goes in %.2f'%(a.mean(),up.mean()));o+=2*k
