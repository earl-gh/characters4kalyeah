# head in ten views. bash see.sh out.png
S=$(mktemp -d); for i in 0 45;do SITE=site node hcam.js $S/q$i.png $i & done; node eye.js $S/e3.png 640 640 4 idle@.5:0:3:head:110 idle@.5:60:15:head:110 run@.6:70:25:head:110 shoot@.8:50:15:head:110 reload@.6:60:15:head:110 back@.6:110:20:head:110 jump@.4:60:20:head:110 shoot@.8:-60:10:head:110; wait; python3 -c "
from PIL import Image
o=Image.new('RGB',(1440,540))
for i,a in enumerate((0,45)):o.paste(Image.open('$S/q%d.png'%a).convert('RGB').resize((720,540)),(i*720,0))
b=Image.open('$S/e3.png').convert('RGB');b=b.resize((1440,720));f=Image.new('RGB',(1440,1260));f.paste(o,(0,0));f.paste(b,(0,540));f.save('$1')"
