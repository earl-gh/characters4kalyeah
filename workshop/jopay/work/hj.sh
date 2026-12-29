# hair in about a minute: sculpt, paint, picture. bash hj.sh OUT [step] [size]
export THREE=$PWD/site/three.min.js; STEP=${2:-.3} python3 -W ignore hairsj.py $1 && SIZE=${3:-1024} python3 -W ignore hairsj.py $1 paint && node wear/hairshow.js $1 $1.png
