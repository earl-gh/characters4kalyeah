# class and page, then a picture. bash allo.sh out.png [clip frames views...]
python3 mkheroo.py && python3 pageo.py && o=$1 && shift && node see.js $o ${W:-620} ${H:-900} ${C:-4} "$@"
