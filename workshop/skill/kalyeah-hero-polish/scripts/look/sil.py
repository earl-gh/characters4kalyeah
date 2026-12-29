import json,numpy as np,sys
from PIL import Image
from midl import load
from bk import samp
im=np.asarray(Image.open('__WORK__/ref/sheet.jpg').convert('RGB')).astype(float)
def sheet():
    # front figure, 2752 wide picture
    X0,X1=1020,1840;a=im[380:1440,X0:X1];bg=np.median(a[:, :8],1)[:,None];m=np.abs(a-bg).sum(2)>70
    return m,X0,380
m,X0,Y0=sheet();sole=835*1.72;chin=240*1.72;cx=832*1.72
J,v,nn,T,sr,p=load(sys.argv[1] if len(sys.argv)>1 else '../new_ing/site/inggo.json')
hz=v[(p=='head')&(abs(v[:,0])<1)&(v[:,1]<-5)];cz=hz[hz[:,1]<-7][:,2].min();print('model chin',cz.round(1));k=(sole-chin)/cz;print('dots a cm',round(k,2))
P=np.concatenate([samp(v,T,p,q,9) for q in('chest','arm_l','tank')]);x=P[:,0];N=J['names'];D=json.load(open('tr/s_ing.json'));w=np.array(D['p']).reshape(-1,3)[:len(v)];W=(w-np.array(D['o']))@np.array(D['R']).reshape(3,3)+np.array(D['h']);Q=np.concatenate([samp(W,T,p,q,9) for q in('chest','arm_l','tank')])
print('   z  sheet: outer L R (inner edge of arm) | rest outer, inner | moving outer')
for z in range(122,92,-2):
    r=m[int(round(sole-z*k))-Y0];xs=np.where(r)[0]+X0;xs=xs[abs(xs-cx)<330]
    # runs
    f=lambda s:0
    d=(xs-cx)/k;R=d[d>0];L=-d[d<0]
    def runs(a):
        a=np.sort(a);g=np.where(np.diff(a)>.6)[0];return [(a[i].round(1),a[j].round(1)) for i,j in zip(np.r_[0,g+1],np.r_[g,len(a)-1]) if a[j]-a[i]>1]
    A=P[(abs(P[:,2]-z)<.4)&(P[:,0]>0)];B=Q[(abs(Q[:,2]-z)<.4)&(Q[:,0]>0)];arm=samp(v,T,p,'arm_l',9);c=arm[abs(arm[:,2]-z)<.4]
    print(z,'L',runs(L),'R',runs(R),'| rest',A[:,0].max().round(1),'arm',(c[:,0].min().round(1),c[:,0].max().round(1)) if len(c) else '','| moving',B[:,0].max().round(1) if len(B) else '')
