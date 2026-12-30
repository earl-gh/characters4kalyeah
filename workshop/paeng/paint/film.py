"""The film light and its toning bend colours. want(c): the paint that looks like c in the film, for a surface that looks at the camera"""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
M1=np.array([[.59719,.35458,.04823],[.07600,.90834,.01566],[.02840,.13383,.83777]]);M2=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]])
lin=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def shown(c,L):
    x=lin(np.asarray(c,float)/255)*np.asarray(L)*1.05/.6@M1.T;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081);return srgb(np.clip(x@M2.T,0,1))*255
def light(paint,seen):      # brightness of the light, from one known pair
    L=np.linspace(.3,3,541);return L[np.argmin([np.abs(shown(paint,l)-seen).sum() for l in L])]
TB={}
def want(c,L):
    c=np.asarray(c,float)
    if len(c)<5000:return want_(c,L)
    if L not in TB:g=np.linspace(0,255,52);TB[L]=RegularGridInterpolator((g,g,g),want_(np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3),L).reshape(52,52,52,3))
    return TB[L](np.clip(c,0,255))
def want_(c,L):
    c=np.asarray(c,float);x=lin(np.clip(c,1,249)/255);t=np.log(x);
    for _ in range(40):
        r=shown(srgb(np.exp(t))*255,L);t+=.7*(np.log(lin(np.clip(c,1,249)/255))-np.log(lin(np.clip(r,.5,255)/255)));t=np.clip(t,-9,0)
    return srgb(np.exp(t))*255
