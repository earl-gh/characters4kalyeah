# close feet of all four, two at a time: bash gof.sh out clip frame q azimuths dist up
cd /tmp/claude-0/s/724529703347/scratchpad/w/k; O=$1;shift;rm -f ../f?.png;for t in ingvk jumvk narvk;do cp jop/foot.js $t/;done
(cd narvk;timeout 55 node foot.js ../../f1.png "$@")& (cd jumvk;timeout 55 node foot.js ../../f2.png "$@")& wait;(cd ingvk;timeout 55 node foot.js ../../f3.png "$@")& (cd jop;timeout 55 node foot.js ../../f4.png "$@")& wait;cd jop;python3 st4.py $O
