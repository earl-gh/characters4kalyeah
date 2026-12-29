g(){ DPR=1 KK=${6:-14} DZ=${7:-42} DY=0 HIDE=${8:-sling,pouch,hair,ribbon} NF=$4 MV="$5" SITE=../new_$2/site timeout 60 node scam2.js sh/$1.png $3; }
for a in 20 100 180;do for h in nrd jum ing;do g w${a}_$h $h $a 60 '{}' 13 52 sling,pouch,hair,ribbon,cloth & done;wait;done >/dev/null 2>&1
python3 ms.py 3 w20_{nrd,jum,ing} w100_{nrd,jum,ing} w180_{nrd,jum,ing}
