# pic.sh out mesh[,tex] view... env PX COL FOV SUN
o=$1;IFS=, read m t <<< "$2";shift 2;FOV=${FOV:-4} PX=${PX:-900} COL=${COL:-3} node still.js $m ${t:--} $o $@
