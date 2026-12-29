# original with its colors, for looking: writes ov.json
from fit import *
from mj import out
px=np.load('comp.npz')['px'];V=OV[OT].reshape(-1,3);F=np.c_[np.arange(len(V)).reshape(-1,3),-np.ones(len(OT),int)];out('ov.json',V,F,np.repeat((px/255)**2.2,3,0))
