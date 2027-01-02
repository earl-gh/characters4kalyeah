# under both arms: standing, arms up, shooting
(node see.js t/n1.png 900 800 2 14 60 150:60:84:16 120:60:84:10)& (node see.js t/n2.png 900 800 2 14 60 -150:60:84:-16 -110:60:84:-8)& (node see.js t/n3.png 900 800 2 8 120 0:55:78:-20 0:55:78:18)& (node see.js t/n4.png 900 800 2 12 200 0:80:78:10 20:80:78:-14)& wait; python3 -c "
import cv2,numpy as np;cv2.imwrite('t/b.png',cv2.resize(np.vstack([cv2.imread('t/n%d.png'%k) for k in(1,2,3,4)]),None,fx=.7,fy=.7,interpolation=3))"
