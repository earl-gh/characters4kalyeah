# after a change of shape: join, rays, paint, class, page
set -e
cd "$(dirname $0)"
python3 asmp.py | tail -2; python3 rasp.py | tail -1; python3 paintp.py | tail -3; python3 mkhero.py; python3 pagep.py
