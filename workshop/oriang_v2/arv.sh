# armpits and sleeve hems close up
(node see.js t/n1.png 1000 800 1 8 120 0:45:78:-20)& (node see.js t/n2.png 1000 800 1 8 120 0:45:78:18)& (node see.js t/n3.png 1000 800 1 1 60 0:110:80)& (node see.js t/n4.png 1000 800 1 12 200 0:80:78:10)& wait
python3 -c "
import cv2,numpy as np;I=[cv2.imread('t/n%d.png'%k) for k in(1,2,3,4)];cv2.imwrite('t/a.png',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]))"
