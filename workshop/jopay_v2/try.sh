# one range of K.ank on the three others, old against new, all moves: bash try.sh "a,b,c,d,e,f,g" clips
A=$1;shift;python3 setank.py $A ../ingvk/site/inggo.json ../jumvk/site/jumong.json ../narvk/site/narda.json
echo "== $A"; echo narda;timeout 55 node kdiff.js ../old_narda ../narvk/site narda.json $@ & timeout 55 node kdiff.js ../old_jumong ../jumvk/site jumong.json $@ >/tmp/ju & timeout 55 node kdiff.js ../old_inggo ../ingvk/site inggo.json $@ >/tmp/in & wait; echo jumong;cat /tmp/ju;echo inggo;cat /tmp/in
