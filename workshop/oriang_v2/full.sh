# everything after the shapes: hair, join, bake, paint, page
rm -f t/pg.log
(STEP=.26 TRIS=${TRIS:-24000} python3 hairo.py ha && python3 hairnet.py ha 3150 && python3 hairo.py ha paint) > /tmp/claude-0/s/h.log 2>&1 || { echo HAIRFAIL ALLDONE > t/pg.log; exit 1; }
(python3 hshow2.py && python3 hv.py && python3 bk.py) >/dev/null 2>&1 &
python3 asmo.py > t/a.log 2>&1
(python3 rasko.py A >t/rA.log 2>&1 && python3 painto.py >t/pA.log 2>&1) & (python3 rasko.py B > t/rB.log 2>&1 && python3 paintc.py > t/pB.log 2>&1) & wait
python3 mkheroo.py > t/mk.log 2>&1; python3 pageo.py > t/pg.log 2>&1; echo ALLDONE >> t/pg.log
