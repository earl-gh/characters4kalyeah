# the head from three sides: bash fv.sh
for a in 35 -35 80; do timeout 50 node facecam.js t/fv$a.png $a 0 30 700 & done; wait
python3 -c "
import cv2,numpy as np
cv2.imwrite('t/fv.png',np.hstack([cv2.imread(f't/fv{a}.png') for a in(35,-35,80)]))"
