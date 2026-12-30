for a in 0 90 -40; do timeout 90 env KK=27 SITE=site node hcam.js hv$a.png $a soft & done; wait; python3 -c "
from PIL import Image
import sil2
s=Image.fromarray(sil2.sheet());o=Image.new('RGB',(2100,1500))
k=27/36.3;s=s.resize((int(1500*k),)*2);iy=int((750-1.6*36.3)*k)
def c(i,cx,cy):return i.crop((cx-525,cy-375,cx+525,cy+375))
o.paste(c(s,s.width//2,iy+90),(0,0))
for i,a in enumerate((0,90,-40)):o.paste(c(Image.open(f'hv{a}.png'),720,355+90),((i+1)%2*1050,(i+1)//2*750))
o.save('gg.png')"
