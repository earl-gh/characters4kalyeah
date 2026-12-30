"""the skin of the upper body: her ORIGINAL surface, where the shirt lies it goes in by the thickness of the shirt. Also a slim straight neck for the head"""
from fitj import *
import teej
_c=np.load('cls.npz');_T=np.r_[teej.SH,OT[_c['fk']][(_c['fp']<=.4)&(OV[OT[_c['fk']]].mean(1)[:,2]>122)]]
u_=np.unique(_T);m_=np.full(len(OV),-1);m_[u_]=np.arange(len(u_));OI=OV[u_].copy();TS_=m_[_T];_s=np.clip(_c['s'][u_]*1.6,0,1)
_e=np.concatenate([TS_[:,[0,1]],TS_[:,[1,2]],TS_[:,[2,0]]]);_G=sp.coo_matrix((np.ones(len(_e)),(_e[:,0],_e[:,1])),(len(u_),)*2).tocsr();_G=((_G+_G.T)>0).astype(float);_G=sp.diags(1/np.maximum(np.asarray(_G.sum(1)).ravel(),1))@_G
_n=np.zeros_like(OI);_k=np.cross(OI[TS_[:,1]]-OI[TS_[:,0]],OI[TS_[:,2]]-OI[TS_[:,0]]);[np.add.at(_n,TS_[:,i],_k) for i in range(3)];_n=nz(_n)
for _ in range(6):_s=.5*_s+.5*(_G@_s);_n=nz(_n+_G@_n)
OI=OI-_n*(1.25*_s+.0)[:,None]
def slimneck(V):
    """her own neck, a little slimmer and straight: width and depth go in evenly below the jaw"""
    c=np.array([0,3.0]);k=sm((144.5-V[:,2])/5)*sm((V[:,1]+7.)/4);r=np.hypot(V[:,0]/1.,(V[:,1]-c[1])/1.);V=V.copy()
    z=V[:,2];tx=np.interp(z,[133,137,141,145],[5.75,5.6,5.6,5.6]);th=np.arctan2(V[:,0]/5.6,-(V[:,1]-c[1])/5.9);cx=np.sin(th)*tx;cy=c[1]-np.cos(th)*tx*1.05;k=k*(r<12)
    V[:,0]+=k*(cx-V[:,0]);V[:,1]+=k*(cy-V[:,1]);return V
