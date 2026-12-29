set -e
python3 sculpt.py;python3 prof_now.py|head -5;python3 bodyg.py 2>/dev/null
node see.js g1.json g1.png gray 78 76 800 0 45 90 180
node see.js g1.json f_s1.png gray 18 131.5 800 0 45 90
node see.js g1.json b_g1.png gray 86 83 800 0 90
python3 sheet2.py
