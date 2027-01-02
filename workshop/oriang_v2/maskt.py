"""is the face a mask? light (L), warmth (a: red, b: yellow) of the skin in small patches, sheet and game, from the front, and round the head in the side views. python3 maskt.py"""
import cv2,numpy as np
S=cv2.imread('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg');lab=lambda I:cv2.cvtColor(I.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
LS=lab(S);p=lambda L,x,y,r:np.median(L[int(y-r):int(y+r+1),int(x-r):int(x+r+1)].reshape(-1,3),0)
ps=lambda x,z:p(LS,542.5+x*19.8,537+(132.75-z)*19.8,4)
G={a:lab(cv2.imread(f't/m{a}.png')) for a in(0,35,65,90)}
pg=lambda a,u,z:p(G[a],500+u*25,500+(130-z)*25,5)
print('FRONT             sheet L a b        game L a b        game-sheet')
for n,x,z in(('forehead',.5,136),('cheek R',-5,128.5),('cheek L',5.2,128.5),('cheek low R',-6,125.5),('cheek low L',6,125.5),('rim R',-8.8,127),('rim L',8.8,127),('jaw R',-5.8,122.3),('jaw L',5.8,122.3),('chin',0,120.8),('ear R',-11.9,130.5),('ear L',11.9,130.5),('lobe R',-10.9,127.5),('lobe L',10.9,127.5),('neck mid up',0,117.9),('neck mid',0,116.5),('neck R',-3,116.5),('neck L',3.2,116.5),('neck low',-1,114.6)):
    s,g=ps(x,z),pg(0,x,z);print(f'{n:13}',s.round(),g.round(),(g-s).round())
