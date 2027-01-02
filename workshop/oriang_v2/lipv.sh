# nose to chin close up, painted and as bare form: bash lipv.sh
FOV=3 PX=620 COL=4 node still.js hp.json head_c.png t/lp1.png t:0:0:0:-14:125.5:10 t:35:0:0:-13:125.5:10 t:65:0:0:-13:125.5:10 t:90:0:0:-12:125.5:10 &
FOV=3 PX=620 COL=4 node still.js hp.json head_c.png t/lp2.png g:0:25:0:-14:125.5:10 g:35:25:0:-13:125.5:10 g:65:25:0:-13:125.5:10 g:90:25:0:-12:125.5:10 & wait
python3 -c "
from PIL import Image
a=Image.open('t/lp1.png').convert('RGB');b=Image.open('t/lp2.png').convert('RGB').point(lambda v:int(v*.8));o=Image.new('RGB',(a.width,a.height*2));o.paste(a,(0,0));o.paste(b,(0,a.height));o.save('t/lp.png')"
