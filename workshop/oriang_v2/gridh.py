"""part of the sheet portrait and of the model at one scale with a cm grid. python3 gridh.py x0 x1 z0 z1 out [model.png]"""
import sys
from PIL import Image,ImageDraw
x0,x1,z0,z1=map(float,sys.argv[1:5]);K=19.8;S=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB');P=1200/(x1-x0);H=int((z1-z0)*P)
def g(im,k,cx,f):
    a=im.transform((1200,H),0,(k/P,0,cx+x0*k,0,k/P,f(z1)),3);d=ImageDraw.Draw(a);x=int(x0)
    while x<=x1:
        X=(x-x0)*P;d.line((X,0,X,H),fill=(255,255,255) if x%5 else (255,60,60),width=1);d.text((X+2,2),str(x),fill=(255,255,0));x+=1
    z=int(z0)
    while z<=z1:
        Z=(z1-z)*P;d.line((0,Z,1200,Z),fill=(255,255,255) if z%5 else (255,60,60),width=1);d.text((2,Z+1),str(z),fill=(255,255,0));z+=1
    return a
A=[g(S,K,542.5,lambda z:537+(132.75-z)*K)]
if len(sys.argv)>6:k=1280/42;A.append(g(Image.open(sys.argv[6]).convert('RGB'),k,640,lambda z:640-(z-132)*k))
o=Image.new('RGB',(1200*len(A),H));[o.paste(a,(i*1200,0)) for i,a in enumerate(A)];o.save(sys.argv[5])
