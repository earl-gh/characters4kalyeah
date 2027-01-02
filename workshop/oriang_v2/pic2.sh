# two moments next to each other: bash pic2.sh "clip frame view view" "clip frame view view" ...
n=0;for a in "$@";do n=$((n+1));set -f;(set -- $a;node see.js t/z$n.png 800 800 2 $1 $2 $3 $4)&done;wait;python3 -c "
from PIL import Image
n=$n;o=Image.new('RGB',(3200,800*((n+1)//2)))
for k in range(n):o.paste(Image.open(f't/z{k+1}.png').convert('RGB'),(k%2*1600,k//2*800))
o.save('t/z9.png')"
