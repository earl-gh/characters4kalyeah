# pitgo.sh jum|ing name Class : lift, weights, dump, pictures
h=$1;f=$2;c=$3;python3 pitup.py $h pit/${h}_before.json pit/${h}_new.json | grep -v "\[\["; if [ $h = nrd ]; then cp pit/nrd_new.json ../new_nrd/site/narda.json; else python3 pitweight.py $h pit/${h}_new.json ../new_$h/site/$f.json; fi
node dump3.js ../new_$h/site $f.json $c pit/${h}_a1.json
