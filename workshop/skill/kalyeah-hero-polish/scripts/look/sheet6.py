import sys
from PIL import Image
o=Image.new('RGB',(2100,2100))
for i,k in enumerate(sys.argv[1:7]):o.paste(Image.open(f'sh/{k}.png').convert('RGB').resize((700,1050)),(i%3*700,i//3*1050))
o.save('chk.png')
