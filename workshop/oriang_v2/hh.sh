# new hair on the head alone, for looking: bash hh.sh
(STEP=.26 TRIS=24000 python3 hairo.py ha && python3 hairnet.py ha ${1:-3900} && python3 hairo.py ha paint && python3 headpaint.py && python3 hshow2.py && python3 hv.py) > t/hh.log 2>&1; echo HDONE >> t/hh.log
