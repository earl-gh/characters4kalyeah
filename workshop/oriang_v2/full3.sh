rm -f t/pg.log
python3 asmo.py > t/a.log 2>&1
(python3 rasko.py A >t/rA.log 2>&1 && python3 hairshade.py >t/hs.log 2>&1 && python3 painto.py >t/pA.log 2>&1) & (python3 rasko.py B > t/rB.log 2>&1 && python3 paintc.py > t/pB.log 2>&1) & wait
python3 mkheroo.py > t/mk.log 2>&1; python3 pageo.py > t/pg.log 2>&1; echo ALLDONE >> t/pg.log
