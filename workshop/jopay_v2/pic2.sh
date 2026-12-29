# pic2.sh out "cams" mesh... : rows of pictures, one mesh each. env PX FOV
o=$1;c=$2;shift 2;n=0;L=""
for m in "$@";do n=$((n+1));IFS=, read mj tx <<< "$m";(FOV=${FOV:-3} PX=${PX:-620} COL=9 node still.js $mj ${tx:--} /tmp/claude-0/s/724529703347/scratchpad/p_$n.png $c) & L="$L /tmp/claude-0/s/724529703347/scratchpad/p_$n.png";done;wait
python3 -c "
import sys;from PIL import Image
I=[Image.open(f).convert('RGB') for f in sys.argv[2:]];c=Image.new('RGB',(I[0].width,sum(i.height for i in I)));y=0
for i in I:c.paste(i,(0,y));y+=i.height
c.save(sys.argv[1])" $o $L
