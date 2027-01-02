"""close look at the mouth: painted, gray, wire"""
import json,base64,numpy as np,subprocess,os
from PIL import Image
D=json.load(open('site/oriang.json'));d=lambda k,t:np.frombuffer(base64.b64decode(D[k]),t);p=np.array(D['part']);T=d('T','u2').reshape(-1,3).astype('u4');T=T[(p=='head')[T].all(1)]
json.dump(dict(v=D['v'],nn=D['nn'],uv=D['uv'],T=base64.b64encode(T.tobytes()).decode(),wide=1),open('t/mo.json','w'))
E=dict(os.environ,FOV='3',PX='600',COL='4',SUN='1.1');subprocess.run(['node','still.js','t/mo.json','site/a.png','t/mo.png',*[f'{m}:{a}:0:{x}:{y}:{z}:{s}' for a,x,y,z,s in((35,4.2,-12.4,124.8,5),(35,6,-10,125,18)) for m in 'utgw']],env=E)
