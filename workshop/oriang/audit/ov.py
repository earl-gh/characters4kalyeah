# sheet and original at one ruler, 48 dots per cm, iris on line 345
from PIL import Image,ImageDraw
import numpy as np
S=Image.open('__REPO__/sheets/C5 Oriang.jpg').convert('RGB');M=Image.open('facef.png').convert('RGB')
a=np.asarray(S.crop((380,480,720,610)).convert('L')).astype(float)
s=(647-439)/10.52;f=48/s;u,v=543,541
A=S.transform((1344,1344),Image.AFFINE,(1/f,0,u-652/f,0,1/f,v-347/f),Image.BICUBIC);A.save('s48.png')
o=Image.new('RGB',(1344*3//2,672))
for i,x in enumerate((A,M,Image.blend(A,M,.5))):o.paste(x.resize((672,672)),(672*i,0))
o.save('ov.png');print('dots a cm of the sheet',s)
