"""Cut picture through arm and trunk: rest and moves. skin black, cloth blue, joint red, green ring 1.45 times half the arm. python3 pitsec.py tag out.png"""
import json,sys,numpy as np
from midl import load
from PIL import Image,ImageDraw
nz=lambda a:a/np.linalg.norm(a);K=13
def cut(x,t,o,n):
    d=(x-o)@n;a=d[t];L=[]
    for i,j in((0,1),(1,2),(2,0)):pass
    s=a>0;m=s.any(1)&~s.all(1);tt=t[m];aa=a[m];out=[]
    for tr,h in zip(tt,aa):
        q=[]
        for i,j in((0,1),(1,2),(2,0)):
            if (h[i]>0)!=(h[j]>0):w=h[i]/(h[i]-h[j]);q.append(x[tr[i]]*(1-w)+x[tr[j]]*w)
        out.append(q)
    return np.array(out)
def draw(x,t,p,S,E,C,wd,rad,tag):
    up=C[:,2];u=nz(E-S);dn=-up;im=Image.new('RGB',(520,520),'white');dr=ImageDraw.Draw(im);f=nz(np.cross(u,dn)) if np.linalg.norm(np.cross(u,dn))>.05 else C[:,1];e1=nz(dn);e2=nz(np.cross(f,e1));e2*=np.sign(e2@u) or 1;pr=lambda P:(170+(P-S)@e2*K,190+(P-S)@e1*K)
    for ps,c in((('chest','arm_l','arm_r'),(0,0,0)),(('shirt','tank'),(60,110,230))):
        g=t[np.isin(p,ps)[t].all(1)]
        if not len(g):continue
        for a,b in cut(x,g,S+0*f,f):dr.line([pr(a),pr(b)],fill=c,width=2)
    r=rad*K;dr.ellipse([170-r,190-r,170+r,190+r],outline=(0,170,70));dr.ellipse([166,186,174,194],fill='red');dr.line([pr(S),pr(E)],fill='red');dr.text((5,5),tag,fill='red');return im
if __name__=='__main__':
    tag=sys.argv[1];O=[];
    for h,f in(('nrd','narda'),('jum','jumong'),('ing','inggo')):
        J,v,nn,T,sr,p=load(sys.argv[3].format(h=h) if len(sys.argv)>3 else f'../new_{h}/site/{f}.json');H=np.array(J['H']);N=J['names'];A,L=H[N.index('upperarm_l')],H[N.index('lowerarm_l')];ar={'nrd':3.35*1.45,'jum':3.75*1.45,'ing':3.7*1.45}[h];O.append(draw(v,T,p,A,L,np.eye(3),0,ar,h+' rest'));D=json.load(open(f'pit/{h}_{tag}.json'))
        for k in('stand','run','aim'):e=D[k];O.append(draw(np.array(e['p']).reshape(-1,3),T,p,np.array(e['Sl' if k!='run' else 'Sr']),np.array(e['El' if k!='run' else 'Er']),np.array(e['C']).reshape(3,3),0,ar,h+' '+k))
    W=Image.new('RGB',(2080,1560))
    for i,o in enumerate(O):W.paste(o,(i%4*520,i//4*520))
    W.save(sys.argv[2])
