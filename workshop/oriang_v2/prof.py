"""side profile numbers: forehead, nose base, chin"""
import numpy as np;h=np.load('headj.npz',allow_pickle=True);W=h['V'];F=h['F'];from geo import *
y=lambda z:-60+ray(W,tris(F[(F>=0).all(1)]),[[.02,-60.,z]],[[0,1.,0]],'near')[0]
an=lambda a,b,c:np.degrees(np.arccos(nz(a-b)@nz(c-b)));p=lambda z:np.array([y(z),z]);print('forehead-nosebase-chin',an(p(136.5),p(126.2),p(120.6)).round(1),'(169)','over nose',an(p(136.5),p(128.7),p(120.6)).round(1),'(147)','root',an(p(136.5),p(132.0),p(128.7)).round(1),'(148)',{z:round(p(z)[0],1) for z in(138,136.5,134,132,130,128.7,127.5,126.2,125,124,123,122,121,120)})
