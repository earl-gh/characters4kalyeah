# after a change of the body in fitj.py: body with the old tee, the shirt hung on it, body and clothes again, then everything of all.sh
set -e
rm -f drape.npz; python3 clothj.py | tail -1; cp pre.pkl pre0.pkl; python3 drapej.py | tail -4; python3 clothj.py | tail -3; bash all.sh | tail -3; python3 limbs.py
