"""last step of the head: the face is laid on the lines of the sheet, seen from the front. In: V, F, lab. Moves x and z only, soft and even"""
import numpy as np
from geo_ import *
from scipy.interpolate import PchipInterpolator as PC, RBFInterpolator
# half width of the head and of the ears on the sheet (middle of left and right), and what the model had, height by height
ZO=np.array([128.5,131.3,132.5,134.0,135.5,137.0,138.5,140.0,141.5,143,150,153.5,156.5,159.5,162.5,165.5,167,172]);DO=np.array([0,.25,.42,.62,.55,.56,.36,.18,.10,.0,-.1,-.24,-.23,-.22,-.15,-.15,-.06,0])
def match(V,lab):
    V=V.copy();x,y,z=V.T.copy();ax=np.abs(x);s=np.sign(x);skin=lab=='skin'
    # ears nearer to the head: the outer rim comes in by half a centimetre, the root stays
    ear=skin&(ax>12.6)&(y>-3.5)&(z>139.4)&(z<153.4)
    er=PC([139,140.5,141.5,143,144.5,146,149,150.5,152,154],[0,.16,.30,-.24,-.50,-.58,-.52,-.42,-.15,0])(np.clip(z,139,154));kx=sm((ax-13.4)/3.6)*ear
    # head: every slice as wide as the sheet; the neck under the jaw follows a little
    hw=np.interp(z,[131,132.5,134,137,140,143,156,163,167,171],[7,6.8,7,10.2,12.2,12.9,15.3,14.1,11.1,3.]);a=sm((ax/hw-.40)/.55)*np.where(z<142,sm((7-y)/5),1);d=PC(ZO,DO)(np.clip(z,128.5,172))*a*(1-kx)
    V[:,2]-=.28*np.exp(-((ax-14.6)/.8)**2)*sm((z-149.6)/1.)*(skin&(ax>13)&(y>-3.5)&(z<152.5))      # the notch between ear and head
    inner=~skin&(lab!='mskin');V[:,0]=x+s*np.where(inner,0,d+er*kx)+np.where(inner,0,np.maximum(a*np.interp(z,[131,134,140,146,152,160,166,170],[0,.18,.15,.08,.02,.06,.20,.12]),.085*kx))      # the painted head sits a little to his left
    # nose, nostrils, chin
    P0=[(0,144.6),(0,142.25),(1.9,143.55),(2.9,142.95),(3.75,143.6),(3.3,145.),(1.5,142.6),(0,147),(4.6,143.4),(4.3,142.0),(0,141.45),(2.2,141.4),(6.5,141),(6.5,145),(0,150),(3.3,148),(0,131.25),(2.5,131.45),(0,134.8),(4,135.2),(5,133),(8,140),(9,150),(0,160),(12,140),(9,135)]
    P1=[(0,144.55),(0,142.05),(1.85,142.95),(2.9,142.45),(3.70,143.35),(3.3,144.9),(1.45,142.25),(0,147),(4.6,143.3),(4.3,141.9),(0,141.35),(2.2,141.3),(6.5,141),(6.5,145),(0,150),(3.3,148),(0,130.95),(2.5,131.15),(0,134.8),(4,135.2),(5,132.9),(8,140),(9,150),(0,160),(12,140),(9,135)]
    t=lambda P:np.array(P+[(-a,b) for a,b in P if a>0],float);f=RBFInterpolator(t(P0),t(P1)-t(P0),kernel='thin_plate_spline',smoothing=.01)
    m=np.isin(lab,['skin','mskin'])&(y<-4);dm=f(np.c_[x[m],z[m]])*(sm((-y[m]-4)/5)*sm((151-z[m])/3))[:,None]
    edge=np.zeros(len(V));edge[m]=1;edge[lab=='mskin']=np.clip((z[lab=='mskin']-140.9)/.5,0,1)+np.clip((135.1-z[lab=='mskin'])/.5,0,1);edge=np.clip(edge,0,1)
    V[m,0]+=dm[:,0]*edge[m];V[m,2]+=dm[:,1]*edge[m];return V
