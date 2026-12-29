"""left arm and hand of all four heroes, same scale by arm length, soft light, no paint. python3 armpic.py OUT"""
import json,base64,numpy as np,cv2,sys
R='/home/user/characters4kalyeah/characters/';fs=dict(narda=R+'C01_Narda/polish/narda.json',jumong=R+'C02_Jumong/polish/jumong.json',inggo=R+'C03_Inggo/polish/inggo.json',jopay='site/jopay.json')
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9);q=sys.argv[2] if len(sys.argv)>2 else 'l'
def draw(v,t,n,X,Y,Z,c,s,w,h):
    P=np.stack([(v-c)@X*s+w/2,h/2-(v-c)@Y*s],-1);d=(v-c)@Z;N=nz(n);li=.30+.70*np.clip(N@nz(.5*X*-1+.6*Y+.8*Z),0,1);im=np.full((h,w,3),255,np.uint8);zb=np.full((h,w),-1e9)
    for a in t:
        p=P[a];x0,y0=np.floor(p.min(0)).astype(int).clip(0);x1,y1=np.ceil(p.max(0)).astype(int)+1;x1=min(x1,w);y1=min(y1,h)
        if x1<=x0 or y1<=y0:continue
        A,B,C=p;D=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
        if abs(D)<1e-9:continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);u=((gx-A[0])*(C[1]-A[1])-(C[0]-A[0])*(gy-A[1]))/D;r=((B[0]-A[0])*(gy-A[1])-(gx-A[0])*(B[1]-A[1]))/D;m=(u>=-.001)&(r>=-.001)&(u+r<=1.001);z=d[a[0]]*(1-u-r)+d[a[1]]*u+d[a[2]]*r;Zb=zb[y0:y1,x0:x1];m&=z>Zb
        l=(li[a[0]]*(1-u-r)+li[a[1]]*u+li[a[2]]*r)[...,None];Zb[m]=z[m];im[y0:y1,x0:x1][m]=(np.array([215,165,130.])*l).clip(0,255)[m]
    return im
rows=[]
for nm,f in fs.items():
    D=json.load(open(f));b=lambda k,t,c:np.frombuffer(base64.b64decode(D[k]),t).reshape(-1,c);v=b('v','f4',3).astype(float);T=b('T','u2',3).astype(int);p=np.array(D['part']);H=np.array(D['H']);n=D['names'];J=lambda x:H[n.index(x)];t=T[(T<len(p)).all(1)];t=t[(p[t]=='arm_'+q).all(1)]
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);nn=np.zeros_like(v);[np.add.at(nn,t[:,i],fn) for i in range(3)];k_=np.unique(v[t].reshape(-1,3).round(3),axis=0,return_inverse=True)[1].ravel();S=np.zeros((k_.max()+1,3));np.add.at(S,k_,nn[t].reshape(-1,3));nn[t.reshape(-1)]=S[k_]
    U,E,W,M=J('upperarm_'+q),J('lowerarm_'+q),J('hand_'+q),J('middle_01_'+q);L=np.linalg.norm(E-U)+np.linalg.norm(W-E);X=nz(W-U);r=[]
    Yh=nz(J('index_01_'+q)-J('pinky_01_'+q));Z=nz(np.cross(X,[0,0,1.]))*(1);Y=nz(np.cross(Z,X));s=480/(1.45*L);r.append(draw(v,t,nn,X,Y,Z if Z[1]<0 else -Z,U+X*L*.68,s,480,230));r.append(draw(v,t,nn,X,np.cross(X,Z),Y,U+X*L*.68,s,480,230))
    Xh=nz(M-W);Y2=nz(Yh-Xh*(Yh@Xh));Z2=np.cross(Xh,Y2);s=300/(.62*L)
    for g in(1,-1):r.append(draw(v,t,nn,Xh,Y2,Z2*g,W+Xh*L*.2,s,330,230))
    im=np.concatenate(r,1).copy();cv2.putText(im,nm,(5,20),0,.6,(0,0,0),1);rows.append(im);c=[np.round([np.linalg.norm(J(f'{g}_0{i}_{q}')-J(f'{g}_0{i+1}_{q}')) for i in(1,2)],2).tolist() for g in('thumb','index','middle','ring','pinky')];print(nm,'bones of the fingers / hand',c,(np.linalg.norm(M-W)).round(2))
cv2.imwrite(sys.argv[1],np.concatenate(rows)[...,::-1])
