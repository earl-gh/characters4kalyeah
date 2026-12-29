"""body over the sheet: front (left) and back (right). lines: original blue, new green.  bov.py mesh.json out.png [zlo zhi]"""
import sys,json,base64,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion
from fitj import OV,OT,COMP
d=json.load(open(sys.argv[1]));dec=lambda s,t:np.frombuffer(base64.b64decode(s),t).reshape(-1,3)
NV,NT=dec(d['v'],'f4'),dec(d['T'],'u4');K=7.29;Q=2
S=Image.open('/home/user/characters4kalyeah/sheets/C4 Jopay.jpg').convert('RGB')
def view(x0,sg,box):
    I=S.crop(box).resize(((box[2]-box[0])*Q,(box[3]-box[1])*Q),3);W,H=I.size;A=np.array(I)
    def sil(V,T):
        M=Image.new('L',(W,H));D=ImageDraw.Draw(M);P=np.c_[(x0+sg*V[:,0]*K-box[0])*Q,(1444-V[:,2]*K-box[1])*Q]
        for t in T:D.polygon([tuple(P[i]) for i in t],fill=255)
        m=np.array(M)>0;return m&~binary_erosion(m,iterations=2)
    k=OT[np.isin(COMP,[0,2,3,4,5,6,13,14,15,16])];k=k[~((OV[k][...,0]>4).all(1)&(OV[k][...,1]<-15).any(1)&(COMP[np.isin(COMP,[0,2,3,4,5,6,13,14,15,16])]==0))]
    A[sil(OV,k)]=(40,90,255);A[sil(NV,NT)]=(0,255,60);return A
a=view(1430,1,(1000,400,1860,1460));b=view(2310,-1,(1880,400,2740,1460));Image.fromarray(np.concatenate([a,b],1)).resize((1720,1060)).save(sys.argv[2])
