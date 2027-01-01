(node see.js t/z1.png 900 900 2 14 60 0:120:72 180:120:72)& (node see.js t/z2.png 900 900 2 14 60 -50:120:72 60:120:72)& wait; python3 -c "
from PIL import Image
q=2752/2576
S=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')
o=Image.new('RGB',(2700,1800))
for i,b in enumerate(((960,470,1510,1020),(1860,470,2410,1020))):o.paste(S.crop(tuple(int(v*q) for v in b)).resize((900,900),3),(i*900,0))
a=Image.open('t/z1.png').convert('RGB');b=Image.open('t/z2.png').convert('RGB')
o.paste(b.crop((0,0,900,900)),(1800,0));o.paste(a,(0,900));o.paste(b.crop((900,0,1800,900)),(1800,900));o.save('t/zz.png')"
