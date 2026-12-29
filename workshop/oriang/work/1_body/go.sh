bash pic.sh;Z=$(python3 -c "print(133.1+(414-435)/20.9)"); node see.js s1.json ov_m.png gray $(python3 -c "print(870/2/20.9)") $Z 870 0; python3 over.py; python3 -c "
from PIL import Image
a=Image.open('s.png').convert('RGB');b=Image.open('ov.png').crop((860,0,1720,870)).resize((640,647));o=Image.new('RGB',(a.width+640,1280));o.paste(a,(0,0));o.paste(b,(a.width,0));o.paste(Image.open('o.png').convert('RGB').resize((640,640*Image.open('o.png').height//Image.open('o.png').width)),(a.width,660));o.save('s2.png')"
