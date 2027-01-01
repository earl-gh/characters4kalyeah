# the two corners of the mouth, sheet above, game below
import cv2,numpy as np
M=cv2.imread('t/fc.png');S=cv2.imread('t/fs.png')
cv2.imwrite('t/mc.png',np.hstack([np.vstack([cv2.resize(x[720:900,c-100:c+100],(800,720),interpolation=3) for x in(S,M)]) for c in(790,420)]))
