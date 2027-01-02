# the five heroes' heads and bodies in one light, each at the same size in the picture; the finished four are drawn once and kept. bash five.sh [az]
C=/home/user/characters4kalyeah/characters; a=${1:-0}; i=0; for q in "C01_Narda 114 83" "C02_Jumong 121 90" "C03_Inggo 121 92" "C04_Jopay 142 103" "X 117 85";do set -- $q; i=$((i+1)); s=site; [ $1 = X ] || s=$(realpath --relative-to=. $C/$1/polish); [ $i -lt 5 ] && [ -s t/g$i.$a.png ] && continue; (SITE=$s node see.js t/g$i.$a.png 520 560 2 14 60 $a:$3:$2 $a:$(($3*16/10)):$(($2-32)))& done; wait
python3 -c "
import cv2,numpy as np;I=[cv2.imread('t/g%d.$a.png'%k) for k in range(1,6)];cv2.imwrite('t/five$a.png',np.vstack([np.hstack([x[:,:520] for x in I]),np.hstack([x[:,520:] for x in I])]))"
