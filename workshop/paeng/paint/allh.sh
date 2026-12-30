cd "$(dirname $0)";set -e -o pipefail
python3 headp.py | tail -2;python3 joinp.py | tail -1; python3 shortp.py | tail -1; python3 headk.py | tail -1; bash allp.sh | tail -1; cp paeng.js site/
