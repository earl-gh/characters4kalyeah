(node see.js t/z1.png 800 800 2 1 100,125 -40:120:98 150:120:100)& (node see.js t/z2.png 800 800 2 5 150,175 -60:120:92 120:120:92)& (node see.js t/z3.png 800 800 2 4 195 -30:120:88 160:120:88 -90:120:88 90:120:88)& wait; python3 -c "
from PIL import Image
o=Image.new('RGB',(3200,2400))
for i in(1,2,3):
  a=Image.open(f't/z{i}.png').convert('RGB')
  for j in range(4):o.paste(a.crop(((j%2)*800,(j//2)*800,(j%2)*800+800,(j//2)*800+800)),(j*800,(i-1)*800))
o.save('t/zz.png')"
