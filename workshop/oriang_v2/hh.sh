# quick hair: STEP, build + paint + picture
export TRIS=${TRIS:-14000}; (STEP=${STEP:-.38} python3 hairo.py ha && SIZE=${SIZE:-1024} python3 hairo.py ha paint && python3 hshow2.py) 2>&1 | tail -4
