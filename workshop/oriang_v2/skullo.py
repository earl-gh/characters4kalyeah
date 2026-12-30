import numpy as np
CHIN,EYE,BROW=119.2,132.72,-15.6
h=(EYE-CHIN)/.485;l=h*18/19.1;w=h*14.2/19.1;TOP=CHIN+h;C=np.array([0,BROW+l/2,TOP-.40*h]);RD=np.array([w/2,l/2,TOP-C[2]])
def skull(d,p=2.25):d=np.asarray(d,float);return (np.abs(d/RD)**p).sum(-1)**(-1/p)
