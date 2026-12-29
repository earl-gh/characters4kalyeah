python3 sculpt.py && (node see.js s1.json s1.png gray 19 132.5 640 0 45 90& node see.js s1.json s1b.png gray 9.5 127.5 640 0 45 90& wait) && python3 -c "
from PIL import Image
a,b=[Image.open(x) for x in('s1.png','s1b.png')];o=Image.new('RGB',(a.width,a.height*2));o.paste(a,(0,0));o.paste(b,(0,a.height));o.save('s.png')"
