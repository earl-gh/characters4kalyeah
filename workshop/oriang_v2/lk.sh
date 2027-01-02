(node see.js t/z1.png 800 800 2 5 120 180:130:60 130:130:60)& (node see.js t/z2.png 800 800 2 4 70 0:140:58 -70:130:58)& (node see.js t/z3.png 800 800 2 10 190 180:130:60 90:130:60)& (node see.js t/z4.png 800 800 2 12 180 30:130:60 -60:130:60)& wait; python3 -c "
from PIL import Image
o=Image.new('RGB',(3200,1600))
for i in range(1,5):o.paste(Image.open(f't/z{i}.png').convert('RGB'),((i-1)%2*1600,(i-1)//2*800))
o.save('t/z9.png')"
