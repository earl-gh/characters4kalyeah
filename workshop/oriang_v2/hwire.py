"""picture of the hair net: quads drawn on the form. python3 hwire.py -> t/hw.png"""
import numpy as np,subprocess,os
from mj import out
z=np.load('ha_q.npz');out('t/hw.json',z['V'],z['F'],np.tile([.62,.6,.58],(len(z['V']),1)))
subprocess.run(['node','still.js','t/hw.json','ha_c.png','t/hw.png','g:0:5:0:0:135:40','w:0:5:0:0:135:40','w:35:5:0:0:135:40','g:180:5:0:0:133:40','w:180:5:0:0:133:40','w:90:5:0:0:133:40'],env=dict(os.environ,PX='800',COL='3'))
