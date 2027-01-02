# painted colour of every hero by part, straight from the texture: how light, how strong, how uneven. python3 style.py
import json,base64,sys,numpy as np,cv2
C='/home/user/characters4kalyeah/characters/';L=[(C+'C01_Narda/polish/','narda'),(C+'C02_Jumong/polish/','jumong'),(C+'C03_Inggo/polish/','inggo'),(C+'C04_Jopay/polish/','jopay'),('site/','oriang')]
for d,j in L:
    N=json.load(open(d+j+'.json'));d_=lambda k,t:np.frombuffer(base64.b64decode(N[k]),t);V=d_('v','<f4').reshape(-1,3);pt=np.array(N['part'])
    uk=[k for k in N if k.lower() in('uv','u')];U=d_(uk[0],'<f4').reshape(-1,2)
    if j==sys.argv[-1]:print([k for k in N],V.shape,U.shape)
    im=cv2.imread(d+'a.png')[...,::-1];h,w=im.shape[:2]
    if U.shape[0]!=V.shape[0]:print('uv',U.shape,V.shape)
    rg=cv2.imread(d+'r.png');z=V[:,2];hd=pt=='head';top,lo=z[hd].max(),z[hd].min()
    def st(m,n):
        u=U[m];best=None
        for fl in(0,1):
            x=np.clip((u[:,0]*w).astype(int),0,w-1);y=np.clip(((1-u[:,1] if fl else u[:,1])*h).astype(int),0,h-1);c=im[y,x].astype(float);s=c.std(0).mean()
            if best is None or s<best[0]:best=(s,c,rg[np.clip(y*rg.shape[0]//h,0,rg.shape[0]-1),np.clip(x*rg.shape[1]//w,0,rg.shape[1]-1),1],fl)
        c=best[1];l=c@[.299,.587,.114];print(f'  {n:10s} n{m.sum():6d} median {np.median(c,0).round()} light p10 {np.percentile(l,10):.0f} p50 {np.percentile(l,50):.0f} p90 {np.percentile(l,90):.0f} spread {np.percentile(l,90)/np.percentile(l,10):.2f} rough {np.median(best[2])/255:.2f} flip{best[3]}')
    print(j)
    for n in sorted(set(pt)):
        m=pt==n
        if m.sum()>60 and(n in('head','tank','chest','leg','skirt','skB','sash','pants','shirt','arm_l','hips')):st(m,n)
    f=hd&(V[:,1]<V[hd,1].min()+5)&(np.abs(V[:,0])<(top-lo)*.2);st(f,'face front');g=hd&(np.abs(V[:,0])>(top-lo)*.27)&(V[:,1]<0);st(g,'face side') if g.sum()>20 else None
