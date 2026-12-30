# the shirt from six sides. bash shirt.sh clip frame
rm -f ../../e?.png;(timeout 110 node see.js ../../e1.png 640 700 3 $1 $2 0:200:104 90:200:104 180:200:104 & timeout 110 node see.js ../../e2.png 640 700 3 $1 $2 -50:150:104 -90:180:104 145:150:104 & wait); python3 - <<'P'
from PIL import Image
o=Image.new('RGB',(1920,1400))
for i in(1,2):o.paste(Image.open(f'../../e{i}.png').convert('RGB'),(0,700*(i-1)))
o.save('../../e.png')
P
