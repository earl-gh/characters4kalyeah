# sheet and model on top of each other: ovl.py out.png meshes.json[,..]   K dots a cm, middle, chin
import subprocess,sys;from PIL import Image,ImageChops
import numpy as np
K,MX,CZ,CY=18.15,543.,130.9,871.
def sheet(h=46.,cz=150.,n=1100):
    S=Image.open('/home/user/characters4kalyeah/sheets/C6 Paeng.jpg').convert('RGB');cy=CY-(cz-CZ)*K;w=h*K/2;return S.crop((round(MX-w),round(cy-w),round(MX+w),round(cy+w))).resize((n,n),Image.LANCZOS)
if __name__=='__main__':
    o,m=sys.argv[1:3];mode=sys.argv[3] if len(sys.argv)>3 else 'c';subprocess.run(['node','view.js','_o.png','1100','1',m,f'0,0,0,0,150,46,{mode},3'],check=True)
    a=sheet();b=Image.open('_o.png').convert('RGB');c=Image.new('RGB',(3300,1100));c.paste(a,(0,0));c.paste(Image.blend(a,b,.5),(1100,0));c.paste(b,(2200,0));c.resize((2400,800),Image.LANCZOS).save(o)
