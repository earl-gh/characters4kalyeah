# paint again, look, compare. n rounds: bash loop.sh 2
for i in $(seq $1); do python3 painto.py >t/pA.log 2>&1 || tail -3 t/pA.log; python3 pageo.py >t/pg.log 2>&1; node facecam.js t/fc.png; python3 tonemap.py ${2:-.9}; done
