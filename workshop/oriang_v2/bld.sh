# whole join, bake and paint, waits up to 110 s. bash bld.sh [wait]
[ "$1" = wait ] || { rm -f t/pg.log; (setsid bash full3.sh >/dev/null 2>&1 &); sleep 2; }
for i in $(seq 105); do grep -qs ALLDONE t/pg.log && break; sleep 1; done; grep -l Traceback t/a.log t/rA.log t/rB.log t/pA.log t/pB.log t/mk.log t/pg.log; cat t/pg.log
