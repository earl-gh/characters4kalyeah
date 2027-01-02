# bash aloop.sh rounds strength: paint, look from all sides, correct
for k in $(seq $1); do python3 painto.py >/dev/null; python3 pageo.py >/dev/null; bash ring.sh; python3 around.py $2; done
