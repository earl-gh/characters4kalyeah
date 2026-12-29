"""draws the side view of Oriang: heights from the traced sheet, depth from children of 12 (profile-study.md). cm, front is left, 0 = eye centre"""
import sys,numpy as np;sys.argv=['x']
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator,splprep,splev
from sidenum import cut,ang
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as pl,matplotlib.collections as mc
Z=dict(G=3.6,N=.2,Prn=-4.5,Sn=-6.4,Pg=-11.6,Me=-13.7)
def P(p):return {k:np.array([y,Z[k]]) for k,y in zip(('G','N','Prn','Sn','Pg','Me'),p[:6])},np.array(p[6:8])
tv=lambda a,b:np.degrees(np.arctan2(b[0]-a[0],a[1]-b[1]))
def f(p):
    M,t=P(p);return [M['G'][0]+2.2,ang(M['N'],t,M['Sn'])-28.8,ang(M['Sn'],t,M['Me'])-36.8,ang(M['G'],M['Sn'],M['Pg'])-167,ang(M['G'],M['Prn'],M['Pg'])-148,ang(M['G'],M['N'],M['Prn'])-146,tv(M['G'],M['Pg'])-3.7,(t[1]+4.4)*2,(M['Me'][0]-M['Pg'][0]-1.7)*3]
r=least_squares(f,[-2.2,-1.6,-4,-2.3,-1.3,.3,8.5,-4.]);M,t=P(r.x);print({k:v.round(2).tolist() for k,v in M.items()},'ear hole',t.round(2),'misses',np.round(r.fun,1))
y=lambda k:M[k][0];sn,pg=y('Sn'),y('Pg')
# outline from the crown over the face to the throat: lips touch the line nose tip to chin
pts=np.array([(17.8,-20.5),(16.2,-16.5),(15.5,-11.5),(16.4,-7.0),(18.7,-3.2),(20.6,1.8),(20.2,7.4),(17.2,12.6),(12.3,15.7),(6.8,16.2),(2.0,14.1),(-1.0,10.6),(-2.2,7),(y('G'),3.6),(y('N')-.25,1.6),(y('N'),.2),(y('N')-.75,-1.5),(y('Prn')+.55,-3.6),(y('Prn'),-4.55),(y('Prn')+.55,-5.45),(sn,-6.3),(sn-.10,-7.2),(sn-.45,-7.95),(sn-.35,-8.45),(sn+.10,-8.75),(sn-.15,-9.15),(sn-.05,-9.7),(sn+.45,-10.2),(pg-.02,-10.8),(pg-.12,-11.5),(pg+.12,-12.5),(pg+.8,-13.45),(y('Me')+.5,-13.9),(3.2,-13.75),(5.2,-13.2),(6.6,-13.7),(7.1,-15.6),(7.0,-18),(6.5,-20.5)])
tck,u=splprep(pts.T,s=.05,k=3);L=np.array(splev(np.linspace(0,1,1400),tck)).T;Bk=L[:1]
np.savez('profile.npz',face=L,back=Bk,ear=t,**M)
B=np.load('../old_version/body.npz');k=[str(x) for x in B['parts']].index('head');F=B['F'][B['FP']==k];T=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];v=B['V']-np.array([0,-12.45,133.1])
fig,a=pl.subplots(figsize=(9,10),facecolor='#f4efe7');a.set_facecolor('#f4efe7')
from matplotlib.patches import Polygon,Ellipse
a.add_patch(Polygon(L,closed=True,fc='#c98a5a',ec='none'));a.plot(*L.T,color='#3a2015',lw=4)
s=cut(v,T);s=s[(s[:,:,0]<5).all(1)&(s[:,:,1]<9).all(1)&(s[:,:,1]>-15).all(1)];s=s[~((s[:,:,0]>-1.6).any(1)&(s[:,:,1]>-12.2).all(1))];a.add_collection(mc.LineCollection(s,colors='#d21f3c',lw=3.4,ls='--'))
# ear, eye, brow, mouth, jaw, hair outline
e=t+[1.5,1.0];th=np.linspace(0,2*np.pi,60);E=np.c_[2.5*np.cos(th),4.0*np.sin(th)+.3*np.cos(th)];E[:,0]*=1-.22*(1/(1+np.exp(E[:,1]*1.1)));R=np.radians(10);E=E@np.array([[np.cos(R),-np.sin(R)],[np.sin(R),np.cos(R)]]);a.add_patch(Polygon(E+e,fc='#bd7b4c',ec='#3a2015',lw=3));E2=E*.62;a.plot(*(E2[2:32]+e+[.1,.25]).T,color='#3a2015',lw=2);a.plot(*t,'o',color='#3a2015',ms=8)
ex=np.linspace(0,1,30);up=np.c_[-.95+2.8*ex,.95*(1-ex)**.55*(1-.25*(1-ex)**6)];lo=np.c_[-.95+2.8*ex,-.85*(1-ex)**.8];a.add_patch(Polygon(np.r_[up,lo[::-1]],fc='#fff8ee',ec='none'));a.add_patch(Ellipse((-.62,.02),.72,1.55,fc='#6b3d1c'));a.add_patch(Ellipse((-.74,.02),.34,.75,fc='#1d0f08'));a.plot(*up.T,color='#3a2015',lw=5);a.plot(*lo.T,color='#3a2015',lw=2);a.plot(-1.0+3.0*ex,1.35+.35*np.sin(np.pi*ex),color='#3a2015',lw=1.5,alpha=.6);q=np.linspace(0,1,30);a.plot(-1.5+4.4*q,2.75+1.1*np.sin(np.pi*q*.8)-.5*q,color='#3a2015',lw=8,solid_capstyle='round')
a.plot([sn+.15,sn+1.2,sn+2.6],[-8.75,-8.8,-8.45],color='#3a2015',lw=2.5);J=np.array([(4.2,-13.3),(6.6,-11.4),(8.3,-8.2),(t[0]+.5,-5.6)]);tj,_=splprep(J.T,s=0);a.plot(*splev(np.linspace(0,1,60),tj),color='#3a2015',lw=1.6,alpha=.55)
a.plot([y('G'),pg],[3.6,-11.6],color='#1c6e52',lw=2,ls=':')
a.set_xlim(-7,22);a.set_ylim(-20,17.5);a.set_aspect('equal');a.axis('off');pl.tight_layout(pad=0);pl.savefig('side.png',dpi=110)
