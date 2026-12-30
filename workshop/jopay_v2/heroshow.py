"""whole hero for bagshot.js: body with its painted sheet, rope, hair, creature bag. python3 heroshow.py"""
import json,base64,numpy as np,os
from PIL import Image
D=json.load(open('site/jopay.json'));ar=lambda k,t:np.frombuffer(base64.b64decode(D[k]),t);e=lambda a,t='f4':base64.b64encode(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes()).decode()
v,n,uv,T=ar('v','f4').reshape(-1,3),ar('nn','f4').reshape(-1,3),ar('uv','f4').reshape(-1,2).copy(),ar('T','u2').reshape(-1,3).astype(int);col=np.ones((len(v),3));cb=ar('cbc','f4').reshape(-1,3)
A=Image.new('RGB',(4096,4096),(255,)*3);A.paste(Image.open('site/a.png').convert('RGB'),(0,0));A.paste(Image.open('h_a_c.png').convert('RGB').resize((2048,2048)),(2048,0));A.paste(Image.open('bagw/prop_c.png').convert('RGB').resize((2048,2048)),(0,2048));os.makedirs('hero',exist_ok=True);A.save('hero/prop_c.png');Image.new('RGBA',(4,4)).save('hero/fur.png')
keep=[]
for a,c,g in D['grp']:
    t=T[a//3:(a+c)//3];i=np.unique(t);u=uv[i]
    if g=='body':uv[i]=np.c_[u[:,0],1-u[:,1]]*.5
    elif g=='hair':uv[i]=u*.5+[.5,0]
    elif g=='cbag':uv[i]=u*.5+[0,.5];col[D['cb'][0]:D['cb'][1]]=cb
    else:uv[i]=[.75,.75];col[i]=(np.array([176,146,98] if g!='rope' else [198,168,118])/255)**2.2
    if g!='sling':keep.append(t)
json.dump(dict(a=dict(v=e(v),n=e(n),u=e(uv),c=e(col),i=e(np.concatenate(keep),'u4'))),open('hero/show.json','w'))
