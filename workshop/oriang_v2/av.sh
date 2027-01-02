# paint, then her head from four sides, the sheet beside it, and the bangs close up: t/a.png
python3 painto.py >/dev/null; python3 pageo.py>/dev/null
for a in 0 35 65 90; do timeout 60 node facecam.js t/m$a.png $a 0 40 1000 & done; wait
(node facecam.js t/fc.png)& (node round360.js 50:0 0:0)& wait
python3 - <<'P'
import cv2,numpy as np
I=[cv2.imread(f't/m{a}.png') for a in(0,35,65,90)]+[cv2.resize(cv2.imread(f't/r360_50_0_c.png'),(1000,1000))]
cv2.imwrite('t/a.png',np.vstack([np.hstack([cv2.imread('t/mS.png')]+I[:2]),np.hstack(I[2:5])]))
S=cv2.imread('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg');M=cv2.imread('t/fc.png')
s=S[int(537-10*19.8):int(537+1*19.8),int(542-10*19.8):int(542+10*19.8)];m=M[90:530,200:1000]
cv2.imwrite('t/bg.png',np.vstack([cv2.resize(s,(1400,770)),cv2.resize(m,(1400,770))]))
P
