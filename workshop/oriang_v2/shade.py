"""shading of the face: sheet | paint alone | game view, and numbers at the same places. python3 shade.py GAME.png ex ey s   (middle between the eyes in the picture, dots a cm)"""
import sys,numpy as np;from PIL import Image
import colorsys
S=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB');G=Image.open(sys.argv[1]).convert('RGB');ex,ey,s=map(float,sys.argv[2:5]);K=19.8
P=[('forehead mid',0,138.2),('brow gap',0,135.6),('nose root',0,132.5),('nose ball',0,128.7),('nose side',1.9,128.3),('nose side -',-1.9,128.3),('cheek up',5.2,129.8),('cheek up -',-5.2,129.8),('cheek mid',6.6,127.6),('cheek mid -',-6.6,127.6),('cheek rim',9.2,128),('cheek rim -',-9.2,128),('lid fold',5.3,134.7),('above lip',1.5,126),('upper lip',1,124.7),('lower lip',0,123.5),('under lip',0,122.3),('chin',0,120.8),('jaw',5.5,122.6),('jaw -',-5.5,122.6),('neck',0,117.6)]
f=lambda I,x,y,r:np.asarray(I)[int(y)-r:int(y)+r+1,int(x)-r:int(x)+r+1].reshape(-1,3).mean(0)
h=lambda c:'%3d %3d %3d  L%3d s%.2f'%(*c,c.mean(),colorsys.rgb_to_hsv(*(c/255))[1])
for n,x,z in P:a=f(S,542.5+x*K,537+(132.75-z)*K,4);b=f(G,ex+x*s,ey+(132.75-z)*s,4);print(f'{n:13}',h(a),'|',h(b),'| ratio',(a/b).round(2))
