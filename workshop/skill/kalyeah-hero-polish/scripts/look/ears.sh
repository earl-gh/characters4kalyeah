# very near at the ears: bash ears.sh OUT
z(){ PART=head DPR=1 SITE=../new_$2/site timeout 58 node zoom.js sh/$1.png $3 70 5 "$4" '[[40,{}]]' >/dev/null 2>&1; }
(z c1 ing 125 '9.5,1,132' & z c2 ing 90 '9.5,1,131' & z c3 ing -115 '-9.5,1,132' & wait)
(z c4 jum 75 '9,-2,133.5' & z c5 jum 125 '9,-1,133.5' & z c6 jum -100 '-9,-2,133.5' & wait)
python3 - $1 <<'P'
import sys
from PIL import Image
o=Image.new('RGB',(2100,1400))
for i in range(6):o.paste(Image.open(f'sh/c{i+1}.png').convert('RGB'),(i%3*700,i//3*700))
o.save(sys.argv[1])
P
