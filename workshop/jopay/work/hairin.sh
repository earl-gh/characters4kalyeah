# a new sculpt into the model, nothing else. bash hairin.sh OUT
set -e;for x in g.npz c.png n.png r.png;do cp $1_$x hair/$x;done;cp $1_S.pkl hair/S.pkl;python3 -W ignore asmp.py | tail -1;python3 mkjs.py;python3 pagep.py
