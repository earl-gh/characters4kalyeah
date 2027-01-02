# sheet and model at the same size, next to each other, and three side views
(timeout 40 node see.js t/gf.png 1200 1200 1 14 60 15:80:108 >/dev/null 2>&1)& (timeout 40 node see.js t/gs.png 900 900 3 14 60 50:80:108 88:108:110 -35:80:109 >/dev/null 2>&1)& wait
python3 -c "
from PIL import Image
S=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB');k=19.8;a=S.crop((int(542-16.3*k),int(537-10.9*k),int(542+16.3*k),int(537+21.7*k))).resize((1200,1200),3);o=Image.new('RGB',(2400,2000));o.paste(a,(0,0));o.paste(Image.open('t/gf.png').convert('RGB'),(1200,0));o.paste(Image.open('t/gs.png').convert('RGB').resize((2400,800),3),(0,1200));o.save('../../oriang_shading.png')"
python3 shade.py t/gf.png 676 402 36.6
