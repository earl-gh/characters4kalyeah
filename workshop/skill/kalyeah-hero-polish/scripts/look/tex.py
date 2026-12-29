import types,json,base64,numpy as np
from PIL import Image,ImageDraw
import scipy.ndimage as nd
from midl import load
fs=open('../face/facepaint.py').read();ns=dict(np=np,Image=Image,ImageDraw=ImageDraw,nd=nd);exec(fs[fs.index("def raster("):fs.index("def field(")],ns)
def ras(f,parts,R=2048):
    J,v,nn,T,sr,p=load(f);h=types.SimpleNamespace(uv=np.frombuffer(base64.b64decode(J['uv']),np.float32).reshape(-1,2),T=T,part=p.astype(str));I,TV,w=ns['raster'](h,parts,R);return I,(v[TV]*w[...,None]).sum(1),J,v,p
