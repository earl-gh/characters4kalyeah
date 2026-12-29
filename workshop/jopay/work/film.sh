# the film of the four heroes in four parts, then one file. bash film.sh OUTDIR [w h]
O=$1;W=${2:-1600};H=${3:-900};mkdir -p $O;rm -f $O/c0*.mp4
for k in 0 1 2 3;do SITE=site_quad nice -n 10 node film4.js $O $W $H $k 4 > $O/log$k 2>&1 & done;wait
for k in 0 1 2 3;do echo "file c0$k.mp4";done > $O/l.txt;ffmpeg -y -loglevel error -f concat -safe 0 -i $O/l.txt -c copy $O/film.mp4;ls -la $O;tail -n1 $O/log?
