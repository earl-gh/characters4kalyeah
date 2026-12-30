"""where the shirt of Jopay folds and why. Used twice: as shape in drapej.py and as fine relief in paintk.py. Heights are those of the finished model.
torso: s = way round (front middle 0, side 26.7, back middle 53.4), z = height. sleeve: s = way round the arm (top 0, below 16), t = way from the shoulder"""
import numpy as np
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));PER=2*np.pi*17
TORSO=[ # from s,z  to s,z  width height bow
 # the arm hangs down, the cloth is pushed together in the armpit and runs out over chest and back
 (19.,114.,8.5,109.5,1.25,.42,.8),(20.5,112.,10.5,101.,1.35,.50,1.2),(22.5,110.,16.,94.,1.4,.40,.9),
 (-19.5,113.5,-10.,107.,1.35,.46,-1.),(-21.,111.5,-12.5,97.5,1.4,.48,-1.3),(-23.5,109.,-19.,93.5,1.3,.36,-.6),
 (35.,114.,45.5,110.,1.3,.44,-.9),(33.5,112.,43.,101.,1.4,.50,-1.3),(31.5,110.,36.,94.,1.35,.38,-.8),
 (-34.5,113.,-44.,106.5,1.35,.46,1.),(-33.,111.,-40.,97.,1.4,.48,1.2),
 # hangs free under the arm
 (26.5,108.,25.5,91.5,1.3,.36,.5),(-27.5,107.,-28.,91.,1.3,.38,-.5),
 # the collar hangs off the left shoulder: the cloth sags between the two shoulders
 (15.5,121.5,1.,114.5,1.3,.36,-2.2),(-13.,122.,-3.,114.,1.2,.30,1.2),(47.,124.,-49.,120.,1.5,.34,-1.6),
 # over the rope the shirt sits up a little and bags
 (-13.,93.2,2.,91.6,1.1,.34,-.9),(6.,94.,18.,92.2,1.1,.32,-.8),(33.,92.6,47.,94.,1.15,.36,-.9),(-47.,92.,-33.,93.6,1.1,.34,-.8)]
SLEEVE={ # l and r. from the armpit out over the sleeve to the cuff
 'l':[(-13.5,2.6,-5.,9.6,.95,.40,.7),(-15.5,5.,-10.5,11.,.85,.32,.4),(12.5,2.8,4.5,9.,.95,.40,-.7),(15.,5.4,9.5,11.,.85,.30,-.4),(-3.5,1.2,3.5,2.6,.9,.20,.4)],
 'r':[(-12.5,2.4,-4.,8.8,.95,.38,.6),(-15.,5.6,-9.5,11.,.85,.32,.5),(13.5,3.2,5.5,10.,.95,.42,-.8),(3.5,1.4,-3.,3.,.9,.20,.4)]}
def fold(q,f,per):
    s0,z0,s1,z1,w,h,bow=f;a=np.array([s0,z0]);d=np.array([s1,z1])-a;q=q-a;d[0]=(d[0]+per/2)%per-per/2;L=np.linalg.norm(d);d=d/L;q=q.copy();q[:,0]=(q[:,0]-d[0]*L/2+per/2)%per-per/2+d[0]*L/2
    t=q@d/L;s=q@np.array([-d[1],d[0]])-bow*4*t*(1-t);w=.80*w*(.75+.7*np.clip(t,0,1))
    k=np.exp(-(np.where(s>0,s/w,s/(1.45*w)))**2)-.55*np.exp(-((s-1.9*w)/(.85*w))**2)      # one side steeper, a hollow beside it
    return 1.55*h*k*sm(t/.16+.25)*sm((1.12-t)/.6)
def relief(V,H,CY,wide=0.):
    """height of the folds in cm at points of the finished shirt"""
    x,y,z=V.T;s=np.arctan2(x,-(y-CY))*17;o=np.zeros(len(V));M=np.zeros(len(V))
    for q,g in(('l',1),('r',-1)):
        U=np.asarray(H['upperarm_'+q],float);d=np.asarray(H['lowerarm_'+q],float)-U;d/=np.linalg.norm(d);e=V-U;t=e@d;up=np.array([0,0,1.])-d*d[2];up/=np.linalg.norm(up);fw=np.array([0,-1.,0])-d*(-d[1]);fw-=up*(fw@up);fw/=np.linalg.norm(fw);R=e-np.outer(t,d);ph=np.arctan2(R@fw,R@up);m=sm((t-.3)/2.4)*sm((x*g-17.5)/3);c=np.zeros(len(V));M=np.maximum(M,m)
        for f in SLEEVE[q]:c+=fold(np.c_[ph*5.1,t],f,2*np.pi*5.1)
        o+=c*m
    c=np.zeros(len(V))
    for f in TORSO:c+=fold(np.c_[s,z],f,PER)
    return o+c*(1-M)
