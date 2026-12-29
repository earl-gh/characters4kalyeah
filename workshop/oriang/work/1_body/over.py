from PIL import Image
import numpy as np
from scipy.ndimage import sobel,gaussian_filter
# sheet cut-out 860x870: x0=428, z0 at y 414, 20.9 dots a cm. model picture: 870 px = 2*h
s=Image.open('sheetbig.png').convert('RGB');m=Image.open('ov_m.png').convert('RGB');h=870/2/20.9
M=Image.new('RGB',s.size,(154,154,154));M.paste(m,(428-435,0));a=np.asarray(s).astype(float);b=np.asarray(M).astype(float)
g=gaussian_filter(b.mean(2),1);e=np.hypot(sobel(g,0),sobel(g,1));k=np.clip((e-22)/60,0,1)[...,None];o=a*(1-k)+np.array([0,255,120])*k
W=Image.new('RGB',(s.width*3,s.height));W.paste(s,(0,0));W.paste(Image.fromarray(o.astype(np.uint8)),(s.width,0));W.paste(M,(2*s.width,0));W.save('ov.png')
