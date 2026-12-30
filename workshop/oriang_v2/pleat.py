"""the gathered sash: long folds that run along it, round on top, a sharp valley between. Close on the shoulder, wide over the hip. Used by the shape and by the paint. u 0..1 round, v 0..1 across"""
import numpy as np
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));N=4.0
def t_(u,v):
    a=2*np.pi*u;return N*(v+.045*np.sin(a+.6)*np.sin(np.pi*v)+.030*np.sin(2*a+1.+3*v)*np.sin(np.pi*v))
def ridge(u,v):      # 0 in the valley, 1 on top; the folds lean downward
    t=t_(u,v)%1.;t=np.where(t<.62,t/.62*.5,.5+(t-.62)/.38*.5);return np.sin(np.pi*t)**.75
def depth(u,v):return .55+.45*np.sin(2*np.pi*u+np.floor(t_(u,v))*1.9)**2      # a fold runs flat and gets deep again
