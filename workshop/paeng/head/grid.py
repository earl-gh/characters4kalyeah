# sheet and model beside each other, big, with a ruler in cm. python3 grid.py out.png x0 x1 z0 z1 [step]
import sys,numpy as np,sil2
from PIL import Image,ImageDraw
def lit():
    im,pid=sil2.ren();return im
def g(a,x0,x1,z0,z1,S,st):
    K=36.3;c=Image.fromarray(a).crop((int(750+x0*K),int(750-(z1-147)*K),int(750+x1*K),int(750-(z0-147)*K)));f=S/c.width;c=c.resize((S,int(c.height*f)),Image.LANCZOS);d=ImageDraw.Draw(c)
    for x in np.arange(np.ceil(x0/st)*st,x1,st):X=(x-x0)/(x1-x0)*S;d.line([(X,0),(X,c.height)],fill=(0,255,255) if abs(x)<1e-6 else (190,190,190),width=1);d.text((X+2,2),f'{x:g}',fill=(255,255,0))
    for z in np.arange(np.ceil(z0/st)*st,z1,st):Y=(z1-z)/(z1-z0)*c.height;d.line([(0,Y),(S,Y)],fill=(190,190,190),width=1);d.text((2,Y+1),f'{z:g}',fill=(255,255,0))
    return c
if __name__=='__main__':
    x0,x1,z0,z1=map(float,sys.argv[2:6]);st=float(sys.argv[6]) if len(sys.argv)>6 else 1;A=g(sil2.sheet(),x0,x1,z0,z1,1000,st);B=g(lit(),x0,x1,z0,z1,1000,st);o=Image.new('RGB',(2010,A.height));o.paste(A,(0,0));o.paste(B,(1010,0));o.save(sys.argv[1])
