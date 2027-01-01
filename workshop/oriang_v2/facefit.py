"""how far every part of the face lies from the sheet, in mm, and how the tone differs. Both pictures in one frame (40 dots a cm, x 0 z 130 in the middle). python3 facefit.py [t/fc.png]
place: a small patch of the sheet is searched in the model picture (light evened out first). tone: soft color of both at the same place"""
import sys,numpy as np,cv2
f=sys.argv[1] if len(sys.argv)>1 else 't/fc.png';S=cv2.imread('t/fs.png').astype(np.float32);M=cv2.imread(f).astype(np.float32);K=40
def even(a):g=cv2.cvtColor(a/255,cv2.COLOR_BGR2GRAY);g=cv2.GaussianBlur(g,(0,0),3);m=cv2.GaussianBlur(g,(0,0),45);s=np.sqrt(cv2.GaussianBlur((g-m)**2,(0,0),45));return ((g-m)/(s+.03)).astype(np.float32)
A,B=even(S),even(M);P={}
for g,n in((1,'L'),(-1,'R')):
    P.update({f'{n} eye outer':(8.3*g,132.6),f'{n} eye inner':(2.95*g,131.8),f'{n} lid top in':(4.2*g,133.6),f'{n} lid top mid':(5.5*g,133.95),f'{n} lid top out':(7.1*g,133.6),f'{n} lid low mid':(5.4*g,131.45),f'{n} lid low out':(7.2*g,131.75),f'{n} iris':(5.35*g,132.7),f'{n} lid fold':(5.3*g,134.7),f'{n} brow in':(2.4*g,135.2),f'{n} brow mid':(5.0*g,136.3),f'{n} brow out':(8.0*g,135.9),f'{n} nose wing':(2.45*g,127.9),f'{n} nostril':(1.35*g,127.1),f'{n} jaw high':(9.9*g,127.),f'{n} jaw mid':(8.9*g,123.9),f'{n} jaw low':(6.3*g,121.1)})
P.update({'nose tip':(0,128.6),'nose under':(.2,126.4),'mouth line':(.2,124.1),'lip bow':(.2,125.05),'lip top L':(1.9,125.1),'lip top R':(-1.5,125.1),'lip low':(.2,123.1),'mouth cor L':(4.7,125.),'mouth cor R':(-3.9,124.55),'under lip':(.2,122.4),'chin':(0.,119.3)})
def px(x,z):return (x+15)*K,(145-z)*K
V=cv2.imread(f);out=[]
for n,(x,z) in P.items():
    u,v=map(int,px(x,z));h=int(.85*K) if 'jaw' not in n and n!='chin' else int(1.1*K);R=int(.9*K);t=A[v-h:v+h+1,u-h:u+h+1];w=B[v-h-R:v+h+R+1,u-h-R:u+h+R+1];r=cv2.matchTemplate(w,t,cv2.TM_CCOEFF_NORMED);yy,xx=np.mgrid[-R:R+1,-R:R+1];j=np.unravel_index((r-.10*(xx*xx+yy*yy)/R**2).argmax(),r.shape);dx,dz=(j[1]-R)/K*10,-(j[0]-R)/K*10
    a=S[v-5:v+6,u-5:u+6].mean((0,1))[::-1];b=M[v-5:v+6,u-5:u+6].mean((0,1))[::-1];out.append((n,dx,dz,r[j],r[R,R]));print(f'{n:14} off {dx:+5.1f} {dz:+5.1f} mm  like {r[j]:.2f} (here {r[R,R]:.2f})  sheet {a.astype(int)} model {b.astype(int)}')
    cv2.arrowedLine(V,(u+j[1]-R,v+j[0]-R),(u,v),(0,255,0) if r[j]>.6 else (0,160,255),2,tipLength=.3)
q=[o for o in out if o[3]>.55];print('mean off',round(float(np.mean([np.hypot(o[1],o[2]) for o in q])),2),'mm over',len(q),'| likeness here',round(float(np.mean([o[4] for o in out])),3))
e=lambda a:cv2.Canny(cv2.GaussianBlur(a,(0,0),2.2).astype(np.uint8),14,34);E=M.copy()*.6;E[e(M)>0]=(80,80,255);E[cv2.dilate(e(S),np.ones((2,2)))>0]=(255,255,0);c=slice(270,1080),slice(150,1050)
cv2.imwrite('t/fit.png',np.hstack([S[c],M[c],E[c],V[c]]).astype(np.uint8))
