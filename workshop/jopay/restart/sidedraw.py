"""The side view of Jopay as a target: heights from the traced front, depth from children of 12. python3 sidedraw.py OUT ; import: PROFILE (depth, height; eye at 0), EAR"""
import sys,json,numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import splprep,splev
from sidenum import nums,NORM
EAR=np.array([6.6,-3.4])
Z=dict(G=3.0,N=-1.0,Prn=-6.3,Sn=-8.1,Ls=-9.0,Li=-10.5,Sm=-11.6,Pg=-13.4,Me=-15.3);K=list(Z)
y0=dict(G=-5.6,N=-4.7,Prn=-7.6,Sn=-5.7,Ls=-6.1,Li=-5.7,Sm=-4.9,Pg=-5.0,Me=-3.0);U=['N-Trg-Sn','Sn-Trg-Me','G-Sn-Pg','G-Prn-Pg','G-N-Prn','Cm-Sn-Ls','Li-Sm-Pg','G-Pg/TV','Trg-Sn/N-Me']
M=lambda x:{k:np.array([x[i],Z[k]]) for i,k in enumerate(K)}
def f(x):
    n=nums(M(x),EAR);r=[(n[u]-(.9 if u=='Trg-Sn/N-Me' else NORM[u][0]))/NORM[u][1] for u in U];return np.r_[r,(x-[y0[k] for k in K])*.55]
s=least_squares(f,[y0[k] for k in K]).x;MK=M(s);NUM=nums(MK,EAR)
def sp(P,n=80,sm=0.):
    P=np.array(P,float);t,_=splprep(P.T,s=sm,k=min(3,len(P)-1));return np.array(splev(np.linspace(0,1,n),t)).T
g=lambda k,dy=0,dz=0:MK[k]+[dy,dz]
face=np.r_[sp([(-1.2,15.6),(-4.4,12.6),(-6.1,8.6),(-6.65,5.2),g('G',.05),g('N',.05,.5),g('N',-.1,-.6),g('Prn',1.35,2.3),g('Prn',.42,.95),g('Prn',.02,.2)],80),sp([g('Prn',.0,.1),g('Prn',.1,-.45),g('Prn',.62,-1.05),g('Sn',-.25,.12),g('Sn')],26),sp([g('Sn',.02,-.12),g('Sn',-.2,-.45),g('Ls',.02,.1),g('Ls',.02,-.25),g('Ls',.5,-.62)],24),sp([g('Ls',.5,-.72),g('Li',.02,.38),g('Li',.02,-.1),g('Li',.42,-.62),g('Sm'),g('Pg',.1,.8),g('Pg',.02,.0),g('Pg',.5,-.95),(-3.1,-15.05),(-1.0,-15.35),(1.4,-15.1),(3.3,-14.75),(4.7,-15.5),(5.2,-17.6),(5.0,-20.2),(4.2,-22.4),(2.6,-24)],140)]
back=sp([(12.6,-24),(12.6,-21),(12.2,-17),(12.3,-12.5),(14.3,-8),(17.2,-3.5),(18.7,2),(18.2,8),(15.6,13),(11,16.2),(6,17.7),(2.0,17.0),(-1.2,15.6)],120)
PROFILE=np.r_[face,back]
if __name__=='__main__':
    print({k:np.round(v,1).tolist() for k,v in MK.items()});[print('%-13s child %6.1f   drawn %6.2f'%(n,NORM[n][0],NUM[n])) for n in NORM]
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as pl
    from matplotlib.patches import Polygon
    from side0 import D
    from sidenum import cut
    fig,ax=pl.subplots(1,2,figsize=(13,8));fig.patch.set_facecolor('#dcdad5')
    v,T,ez=D['now'];q=np.array(cut(v,T))-[0,ez]
    for a in ax:
        a.set_xlim(-12,24);a.set_ylim(-23.8,21.6);a.set_aspect('equal');a.axis('off')
    import matplotlib.collections as mc
    t=T[v[T][:,:,0].min(1)>-.5];Q=v[t];n=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;o=np.argsort(Q[:,:,0].mean(1));sh=np.clip(.45+.5*(abs(n[:,0])*.6-n[:,1]*.5+n[:,2]*.4),0,1);ax[0].add_collection(mc.PolyCollection(Q[o][:,:,[1,2]]-[0,ez],facecolors=pl.cm.gray(sh[o]),edgecolors='none'));ax[0].add_collection(mc.LineCollection(q,colors='#b03030',lw=2))
    a=ax[1];HB=sp([(-3.0,16.5),(3,20.3),(10,20.8),(16.5,17.6),(20.6,11),(21.8,2),(21.2,-7),(20.4,-14),(18.8,-19.5)],90);a.add_patch(Polygon(np.r_[HB,[(17.2,-17.2),(16.2,-21),(14.4,-17.6),(12.8,-20.6),(11.4,-17)],[(9,-8),(6,8)]],closed=True,fc='#2b2726',ec='none'))
    a.add_patch(Polygon(PROFILE,closed=True,fc='#a87a50',ec='#5a3a22',lw=2.2))
    # soft jaw line, ear, eye, brow, mouth
    J=sp([(-1.2,-15.0),(2.0,-13.6),(5.0,-10.8),(6.5,-7.2)],50);a.plot(*J.T,color='#8a5f3b',lw=2.4)
    E=sp([(5.9,-.4),(6.6,1.3),(8.4,1.9),(10.1,.9),(10.4,-1.2),(9.4,-3.6),(8.0,-5.6),(6.8,-6.2),(6.2,-5.0),(6.3,-3.2),(5.9,-.4)],90);a.add_patch(Polygon(E,fc='#b58658',ec='#5a3a22',lw=1.8));a.plot(*sp([(6.9,.0),(8.4,.7),(9.2,-.6),(8.5,-2.7),(7.5,-4.2)],40).T,color='#7a5232',lw=1.8);a.add_patch(Polygon(sp([(6.7,-2.6),(7.5,-3.0),(7.3,-4.1),(6.6,-3.8),(6.7,-2.6)],20),fc='#5a3a22',ec='none'))
    ey=MK['N'][0]+1.55;a.add_patch(Polygon(np.r_[sp([(ey-.15,-.95),(ey-.25,.1),(ey+.5,1.05),(ey+2.6,.55)],30),sp([(ey+2.6,.55),(ey+1.4,-.75),(ey-.15,-.95)],20,0) if 0 else np.array([(ey+1.4,-.7),(ey-.15,-.95)])],fc='#f3ece2',ec='none'));a.add_patch(Polygon(sp([(ey-.18,-.75),(ey-.25,.1),(ey+.1,.85),(ey+.7,.3),(ey+.55,-.6),(ey-.18,-.75)],30),fc='#3a2214',ec='none'));a.plot(*sp([(ey-.35,.1),(ey+.4,1.15),(ey+1.6,1.05),(ey+3.0,.75)],30).T,color='#1d1512',lw=4)
    a.plot(*sp([(MK['G'][0]+.55,2.9),(MK['G'][0]+2.2,4.1),(MK['G'][0]+4.4,4.2),(MK['G'][0]+6.0,3.3)],30).T,color='#33231a',lw=5,solid_capstyle='round')
    m=MK['Ls']+[.35,-.67];a.plot(*sp([m,m+[1.2,-.05],m+[2.4,.22],m+[3.2,.75]],20).T,color='#5e2f22',lw=2.4);a.plot(*sp([MK['Prn']+[1.5,-.9],MK['Prn']+[2.4,-.5],MK['Prn']+[2.7,.4],MK['Prn']+[2.3,1.1]],20).T,color='#7a5232',lw=1.8)
    F=np.r_[sp([(3,20.3),(-3.0,16.9),(-6.8,12.5),(-8.2,8),(-7.8,4.4)],40),sp([(-7.8,4.4),(-5.5,5.7),(-2.5,5.3),(-.4,3.0)],20),sp([(-.4,3.0),(1.2,-3),(1.3,-10),(.0,-17.5)],30),sp([(.0,-17.5),(3.2,-13.4),(4.4,-9.5)],20),[(6.2,-14.2),(7.2,-10.5),(9.2,-16.4),(10.4,-12),(12.4,-18.6),(13.6,-14),(15.4,-20.6),(16.6,-15.5),(18.8,-19.5)],HB[::-1]];a.add_patch(Polygon(F,closed=True,fc='#35302e',ec='#1c1918',lw=1.5,zorder=5))
    for q in([(3,19.6),(-2.5,12.5),(-5,6.6)],[(5,19.6),(3.4,8),(3.4,-3),(2.4,-12)],[(6.5,19.8),(7.4,8),(6.6,-6)],[(9,20),(12.6,9),(12.8,-4),(12.2,-15)],[(12,19.4),(17.4,9),(17.2,-6),(16.2,-18)]):a.plot(*sp(list(q)+([] if len(q)>3 else [tuple(np.array(q[-1])+[-.05,-.4])]),40).T,color='#5b5451',lw=1.6,zorder=6)
    pl.subplots_adjust(0,0,1,1,0,0);pl.savefig(sys.argv[1],dpi=80,facecolor=fig.get_facecolor())
