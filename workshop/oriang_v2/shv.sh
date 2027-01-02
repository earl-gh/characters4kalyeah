# the shoulders in rest, in a jump and in a run
(node see.js t/n1.png 800 800 2 14 60 0:170:90 180:170:90)& (node see.js t/n2.png 800 800 2 14 60 -45:170:90 90:170:90)& (node see.js t/n3.png 800 800 2 8 120 0:200:85 180:200:85)& (node see.js t/n4.png 800 800 2 1 113 0:180:85 180:180:85)& wait
python3 -c "
import cv2,numpy as np;cv2.imwrite('t/a.png',np.vstack([np.hstack([cv2.imread('t/n1.png'),cv2.imread('t/n2.png')]),np.hstack([cv2.imread('t/n3.png'),cv2.imread('t/n4.png')])]))"
