# near pictures of the ear, jaw and strap skin: bash marks.sh OUT
z(){ PART="$7" DPR=1 SITE=../new_$2/site timeout 58 node zoom.js sh/$1.png $3 $4 $5 "$6" '[[40,{}]]' >/dev/null 2>&1; }
(z b1 ing 75 28 0 '9,-2,124' head & z b2 ing 125 28 5 '9,2,124' head & z b3 ing 30 28 -5 '5,-8,121' head & wait)
(z b4 jum 75 28 0 '9,-1,127' head & z b5 jum 125 28 5 '9,3,127' head & z b6 jum 30 28 20 '8,-2,120' tank & wait)
(z b7 ing -110 28 5 '-9,2,124' head & z b8 jum -110 28 5 '-9,2,127' head & z b9 jum -30 28 20 '-8,-2,120' tank & wait)
python3 - $1 <<'P'
import sys
from PIL import Image
o=Image.new('RGB',(2100,2100))
for i in range(9):o.paste(Image.open(f'sh/b{i+1}.png').convert('RGB'),(i%3*700,i//3*700))
o.save(sys.argv[1])
P
