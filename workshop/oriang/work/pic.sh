# pic.sh out half cz px mode "az az" file... : stacked pictures, one row per file (env CX)
o=$1;h=$2;z=$3;w=$4;m=$5;a=$6;shift 6;i=0;L=""
for f in "$@";do node see.js $f _p$i.png $m $h $z $w $a & L="$L _p$i.png";i=$((i+1));done;wait
python3 -c "
import sys;from PIL import Image
I=[Image.open(f) for f in sys.argv[2:]];o=Image.new('RGB',(max(i.width for i in I),sum(i.height for i in I)));y=0
for i in I:o.paste(i,(0,y));y+=i.height
o.save(sys.argv[1])" $o $L
