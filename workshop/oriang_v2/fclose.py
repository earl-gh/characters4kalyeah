# sheet and game side by side, close up: python3 fclose.py
import cv2,numpy as np
S,M=cv2.imread('t/fs.png'),cv2.imread('t/fc.png');a=(slice(300,640),slice(180,1020));b=(slice(560,1060),slice(300,900))
A=np.vstack([S[a],M[a]]);B=np.hstack([S[b],M[b]]);A=cv2.resize(A,(1200,int(A.shape[0]*1200/A.shape[1])));cv2.imwrite('t/close.png',np.vstack([A,B]))
