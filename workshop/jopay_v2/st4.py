import sys
from PIL import Image
I=[Image.open(f'../../f{i}.png').convert('RGB') for i in(1,2,3,4)];o=Image.new('RGB',(I[0].width,sum(i.height for i in I)));y=0
for i in I:o.paste(i,(0,y));y+=i.height
o.save(sys.argv[1])
