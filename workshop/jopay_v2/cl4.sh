rm -f c?.txt; for k in 1 2 4 11; do timeout 200 node clipk.js $k ${1:-10} > c$k.txt & done; wait; grep -h "^[0-9]\|arm>bag\|sling>bag\|hair>\|strap\|tee>bag" c1.txt c2.txt c4.txt c11.txt
