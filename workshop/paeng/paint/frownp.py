"""the pull of the brows while he aims with one eye shut: one wide smooth pull over the whole brow. Works on the finished hero file. Needs fd_pae.json (dumpf.js)"""
import json,sys,numpy as np
from PIL import Image
d=json.load(open('fd_pae.json'));V=np.array(d['V']).reshape(-1,3);uv=np.array(d['uv']).reshape(-1,2);src=np.array(d['src']);part=np.array(d['part']);ex,ey,ez=d['eyes']['l'];sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
im=np.asarray(Image.open('site/a.png').convert('RGB')).astype(float);s=im.shape[0];q=im[np.clip(((1-uv[:,1]%1)*s).astype(int),0,s-1),np.clip((uv[:,0]%1*s).astype(int),0,s-1)].mean(1)
m=(part=='head')&(V[:,1]<-6)&(V[:,2]>ez+2.2)&(V[:,2]<ez+8)&(V[:,0]>1)&(V[:,0]<12)&(q<95);print('brow x',V[m,0].min().round(1),V[m,0].max().round(1),'h',(V[m,2]-ez).min().round(1),(V[m,2]-ez).max().round(1),set(part[:40000]))
G=float(sys.argv[1]) if len(sys.argv)>1 else 1.;b={}
for i,k in enumerate(src):
    if k>=0 and k not in b:b[int(k)]=i
ids=np.array(sorted(b));I=[b[i] for i in ids];P=V[I];pt=part[I];x,y,z=P.T;X=abs(x);S=np.sign(x);h=z-ez;K=ex/4.05
lo=2.4-.6*sm((3.2-X)/2.);lo=np.maximum(lo,1.);Z=sm((h-lo)/2.)*(1-sm((h-6.2)/3.6));ok=(y<ey+3)&(h>-6)&(h<11)&(pt=='head')&~np.isin(I,d['ball'])
inn=np.exp(-(np.maximum(X-3.6,0)/3.6)**2);D=np.zeros_like(P)
D[:,2]-=1.75*inn*Z*(.55+.45*sm(X/2.4));D[:,0]-=S*.75*Z*np.exp(-(np.maximum(X-3.4,0)/3.2)**2)*sm(X/2.8);D[:,1]-=.25*Z*np.exp(-((X-2.4)/1.8)**2)
ck=np.exp(-((x-7.2)/3.4)**2)*np.exp(-((h+5.6)/1.8)**2)*(h<-3.2);D[:,2]+=.45*ck;D[:,1]-=.15*ck
D*=G;D[~ok]=0;k=np.abs(D).max(1)>.01
for f in('paeng.json','site/paeng.json'):
    try:N=json.load(open(f))
    except OSError:continue
    N['frown']=dict(i=ids[k].tolist(),d=np.round(D[k],3).ravel().tolist());json.dump(N,open(f,'w'),separators=(',',':'))
print('points',int(k.sum()),np.abs(D).max(0).round(2))
