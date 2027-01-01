(timeout 50 node see.js t/gf.png 1200 1200 1 14 60 15:80:108 >/dev/null 2>&1)& (timeout 50 node see.js t/h1.png 1000 1000 2 14 60 15:75:118 -90:80:114 >/dev/null 2>&1)& (timeout 50 node see.js t/h2.png 1000 1000 2 14 60 -25:75:114 60:75:114 >/dev/null 2>&1)& wait
python3 -c "
from PIL import Image
S=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB');o=Image.new('RGB',(2400,1600));k=19.8
o.paste(S.crop((int(542-16.3*k),int(537-20*k),int(542+16.3*k),int(537+12.6*k))).resize((800,800),3),(0,0));o.paste(Image.open('t/gf.png').convert('RGB').resize((800,800),3),(0,800))
for i,(f,q) in enumerate((('h1',0),('h1',1),('h2',0),('h2',1))):o.paste(Image.open(f't/{f}.png').convert('RGB').crop((q*1000,0,q*1000+1000,1000)).resize((800,800),3),(800+(i//2)*800,(i%2)*800))
o.save('t/wig.png')"
python3 shade.py t/gf.png 676 402 36.6 | grep "lip\|nose\|neck" 
