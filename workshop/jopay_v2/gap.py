"""air between shirt and skin at rest, by height, front back side; sleeve; and thickness at the hems. python3 gap.py [parts.pkl]"""
import pickle,sys,numpy as np
from scipy.spatial import cKDTree
Q=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'parts.pkl','rb'));P=Q['P'];V=P['tank'][0];U=P['upper'][0];print('tank',len(V),'upper',len(U),'z',V[:,2].min().round(1),V[:,2].max().round(1),{k:(len(v[0]),v[0][:,2].min().round(0),v[0][:,2].max().round(0)) for k,v in P.items()},'H',{k:np.round(Q['H'][k],1).tolist() for k in('pelvis','spine_01','spine_03','spine_05','upperarm_l','lowerarm_l','neck_01') if k in Q['H']})
B=np.concatenate([U,P['leg'][0],P['shorts'][0]]);lab=np.r_[np.zeros(len(U)),np.ones(len(P['leg'][0])),np.full(len(P['shorts'][0]),2)]
for z in np.arange(82,137,4):
    s=V[(np.abs(V[:,2]-z)<1.2)&(np.abs(V[:,0])<19)];b=B[(np.abs(B[:,2]-z)<1.5)&(np.abs(B[:,0])<19)]
    if len(s)<4 or len(b)<4:continue
    e=lambda a:(a[:,0].max(),a[np.abs(a[:,0])<4][:,1].min() if (np.abs(a[:,0])<4).any() else np.nan,a[np.abs(a[:,0])<4][:,1].max() if (np.abs(a[:,0])<4).any() else np.nan)
    x,f,k=e(s);X,F,K=e(b);print('z %3d shirt half width %5.1f front %6.1f back %5.1f | body %5.1f %6.1f %5.1f | air side %4.1f front %4.1f back %4.1f'%(z,x,f,k,X,F,K,x-X,F-f,k-K))
u=Q['H']['upperarm_l'];d=Q['H']['lowerarm_l']-u;L=np.linalg.norm(d);d/=L;A=P['arm_l'][0]
for t in(.15,.25,.35,.45,.55,.65):
    r=lambda W:np.linalg.norm((W-u)-np.outer((W-u)@d,d),axis=1);s=V[(np.abs((V-u)@d-t*L)<1.)&(V[:,0]>17)&(r(V)<16)];a=A[(np.abs((A-u)@d-t*L)<1.)];a=a if len(a) else np.array([u])
    if len(s):print('sleeve %.2f radius shirt %.1f to %.1f mean %.1f | arm %.1f'%(t,r(s).min(),r(s).max(),r(s).mean(),r(a).mean()))
