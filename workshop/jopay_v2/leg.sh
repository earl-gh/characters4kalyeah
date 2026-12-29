# after a change of the body in fitj.py: body, clothes, then everything of all.sh
set -e
python3 clothj.py | tail -3; bash all.sh | tail -3; python3 legprof.py
