python3 pageo.py; (timeout 60 bash five.sh ${1:-0} >/dev/null 2>&1); node facecam.js t/fc0.png 0 0 30 900 & node facecam.js t/fc1.png 40 0 30 900 & node facecam.js t/fc2.png 90 0 34 900 & wait
python3 -c "
import cv2,numpy as np;cv2.imwrite('t/fcs.png',np.hstack([cv2.imread('t/fc%d.png'%k) for k in range(3)]))"
