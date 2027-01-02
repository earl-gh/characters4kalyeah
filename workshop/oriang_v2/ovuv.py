"""do two pieces share a place on a paint sheet? python3 ovuv.py"""
import json,base64,numpy as np
N=json.load(open('site/oriang.json'));d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
print([k for k in N if isinstance(N[k],str)]);uv=d(N['uv'],np.float32).reshape(-1,2);T=d(N['T'],np.uint32 if len(d(N['T'],np.uint8))==(sum(g[1] for g in N['grp']))*4 else np.uint16).reshape(-1,3);part=np.array(N['part'])
for nm,g in(('A',N['grp'][0]),('B',N['grp'][5])):
    R=2048;own=np.full((R,R),-1);t=T[g[0]//3:(g[0]+g[1])//3];names=sorted(set(part[t[:,0]]));hit={}
    for f in t:
        p=(uv[f]%1.0000001)*R;a,b,c=p;x0,y0=np.floor(p.min(0)).astype(int);x1,y1=np.ceil(p.max(0)).astype(int);D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-6:continue
        yy,xx=np.mgrid[max(y0,0):min(y1+1,R),max(x0,0):min(x1+1,R)];X=xx+.5;Y=yy+.5;u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/D;v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D;m=(u>.02)&(v>.02)&(u+v<.98);k=names.index(part[f[0]])
        o=own[yy[m],xx[m]]
        for q in np.unique(o[o>=0]):hit[(names[q],names[k])]=hit.get((names[q],names[k]),0)+int((o==q).sum())
        own[yy[m],xx[m]]=k
    print(nm,'shared dots',{k:v for k,v in hit.items() if v>8})
