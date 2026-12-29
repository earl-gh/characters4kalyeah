# six pictures of the face: with hair 0 45, without 0 45 90 -90, beside the sheet. bash look.sh out.png
o=$1;t=$(mktemp -d);for a in 0 45;do SITE=site node hcam.js $t/h$a.png $a & done;for a in 0 45;do SITE=site node bare.js $t/b$a.png $a & done;wait;for a in 90 -20;do SITE=site node bare.js $t/b$a.png $a & done;wait
python3 -c "
from PIL import Image
n=['ref_big.png']+['$t/'+x for x in('h0.png','h45.png','b0.png','b45.png','b90.png')];o=Image.new('RGB',(2160,1080))
for i,x in enumerate(n):o.paste(Image.open(x).convert('RGB').resize((720,540),3),(i%3*720,i//3*540))
o.save('$o')"
