"""head and hair of all four heroes in one ruler: the skull (head and scalp skin) and the hair around it. python3 headsil.py
all numbers are parts of the face height (chin to brow line is not marked, so eye height to chin is the unit)"""
import json,base64,numpy as np
from PIL import Image,ImageDraw
R='/home/user/characters4kalyeah/characters/';fs=dict(narda=R+'C01_Narda/polish/narda.json',jumong=R+'C02_Jumong/polish/jumong.json',inggo=R+'C03_Inggo/polish/inggo.json',jopay='site/jopay.json')
W=520;o=Image.new('RGB',(W*4,W*3),'white');d=ImageDraw.Draw(o)
for c,(nm,f) in enumerate(fs.items()):
    D=json.load(open(f));g=lambda k,t,q:np.frombuffer(base64.b64decode(D[k]),t).reshape(-1,q);v=g('v','f4',3);T=g('T','u2',3).astype(int);p=np.array(D['part']);p=np.r_[p,['fine']*(len(v)-len(p))]
    e=np.array(D['eyes']['l']['c']);sk=np.isin(p,['head','scalp'])&(v[:,2]>e[2]-14);hr=p=='hair';hz=D['H'][D['names'].index('head')]
    F=v[(p=='head')&(np.abs(v[:,0])<1.2)&(v[:,2]<e[2]-3)&(v[:,2]>e[2]-22)];fr=F[:,1].min();q=F[F[:,1]<fr+9];chin=q[:,2].min();u=e[2]-chin;S=v[sk];H=v[hr]
    cy=(S[S[:,2]>e[2]][:,1].min()+S[S[:,2]>e[2]][:,1].max())/2
    top=lambda A,x,y,r=1.6:(lambda m:A[m][:,2].max() if m.any() else np.nan)(np.hypot(A[:,0]-x,A[:,1]-y)<r)
    up=lambda A:A[:,2]>e[2]
    print('%-7s unit %.1f | above eyes: skull %.2f hair %.2f | width skull %.2f hair %.2f | depth skull %.2f hair %.2f | hair over crown %.2f, back of crown %.2f, side %.2f, back %.2f'%(nm,u,(S[:,2].max()-e[2])/u,(H[:,2].max()-e[2])/u,np.ptp(S[up(S)][:,0])/u,np.ptp(H[up(H)][:,0])/u,np.ptp(S[up(S)][:,1])/u,np.ptp(H[up(H)][:,1])/u,(top(H,0,cy)-top(S,0,cy,2.5))/u,(top(H,0,cy+5)-top(S,0,cy+5,2.5))/u,(H[up(H)][:,0].max()-S[up(S)][:,0].max())/u,(H[up(H)][:,1].max()-S[up(S)][:,1].max())/u))
    k=W/(4.6*u)
    for r,(ax,s) in enumerate(((0,1),(1,1),(None,0))):
        X=v[:,0] if ax==0 else v[:,1]-cy;Y=v[:,2]-e[2]
        if ax is None:X,Y=v[:,0],-(v[:,1]-cy)
        P=np.c_[W/2+X*k,W*(.52 if ax is not None else .5)-Y*k]+[c*W,r*W]
        for pr,cl in((hr,(150,170,215)),(sk,(235,170,120))):
            t=T[pr[T].all(1)&((v[T][:,:,2]>chin-2*u*.6).all(1))]
            for a in P[t]:d.polygon([tuple(x) for x in a],fill=cl)
    d.text((c*W+8,8),nm,fill='black')
o.save('../../sil.png')
