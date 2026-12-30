import numpy as np,json,base64
from PIL import Image
e=lambda a,t='f4':base64.b64encode(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes()).decode()
a=np.load('bagout/bag.npz');b=np.load('bagout/wool.npz');im=np.array(Image.open('bagout/prop_c.png').convert('RGB'));im[:5,:5]=255;Image.fromarray(im).save('bagw/prop_c.png');im=Image.new('RGBA',(4,4),(255,)*4).save('bagw/fur.png');o=len(a['v']);c=np.concatenate
json.dump(dict(a=dict(v=e(c([a['v'],b['v']])),n=e(c([a['n'],b['n']])),u=e(c([a['u'],np.tile([.0008,.0008],(len(b['v']),1))])),c=e(c([a['col'],b['col']])),i=e(c([a['i'],b['i']+o]),'u4'))),open('bagw/show.json','w'))
