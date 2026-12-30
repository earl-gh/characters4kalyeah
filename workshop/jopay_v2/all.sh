# everything after a change of a part: join, rays, paint, class, page
set -e
python3 gearj.py | tail -3; python3 asmj.py | tail -2; python3 rask.py; python3 mkpaint.py; python3 paintk.py; python3 mkhero.py; python3 pagek.py
