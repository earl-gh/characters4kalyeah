import numpy as np;from PIL import Image,ImageDraw
B=np.load('body.npz');S=900;im=Image.new('RGB',(2*S,S),'white');d=ImageDraw.Draw(im);rg=np.random.default_rng(1);C=[tuple(int(x) for x in rg.integers(60,220,3)) for _ in range(20)]
for f,u,p,c in zip(B['F'],B['UV'],B['FP'],B['cap']):
    u=u[f>=0];d.polygon([(x*S+c*S,(1-y)*S) for x,y in u],outline=C[p])
im.save('uv.png')
def ar(m):
    F,U,V=B['F'][m],B['UV'][m],B['V'];x=lambda a,b,c:np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])).sum()/2;v=V[np.maximum(F,0)];y=lambda a,b,c:np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()/2
    q=F[:,3]>=0;return x(U[:,0],U[:,1],U[:,2])+x(U[q,0],U[q,2],U[q,3]),y(v[:,0],v[:,1],v[:,2])+y(v[q,0],v[q,2],v[q,3])
for i,p in enumerate(B['parts']):
    for c in(0,1):
        m=(B['FP']==i)&(B['cap']==c)
        if m.any():a,b=ar(m);print(p,c,'share',round(a,3),'cm2',round(b),'dots/cm',round((a/b)**.5*2048,1))
