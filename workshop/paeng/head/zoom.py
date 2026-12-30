import sys
from grid import *
S=sil2.sheet()
for n,x0,x1,z0,z1 in(('eR',-10.8,-2.6,146.,151.),('eL',2.6,10.8,146.,151.),('br',-12,-2,150.4,154.6),('bl',2,12,151,155.4),('no',-4.4,4.4,141.5,146),('mo',-7,7,134.4,141.4)):
    g(S,x0,x1,z0,z1,1000,.5).save(f'z_{n}.png')
o=[Image.open(f'z_{n}.png') for n in('eR','eL','br','bl','no','mo')]
for k,(a,b) in enumerate(((0,1),(2,3),(4,5))):
    A,B=o[a],o[b];q=Image.new('RGB',(2010,max(A.height,B.height)));q.paste(A,(0,0));q.paste(B,(1010,0));q.save(f'zz{k}.png')
