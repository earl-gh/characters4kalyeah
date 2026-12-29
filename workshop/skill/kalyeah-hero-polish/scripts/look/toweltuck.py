"""The towel is tucked into the back of the collar, folded over the back neckline and hangs out on his back. The straps stay free. The part that is seen keeps its length.
python3 toweltuck.py SITEdir IN OUT"""
import sys,subprocess
from wearlib import *
from kidtraps import enc
from scipy.interpolate import griddata
def run(site,fin,fout,half=11.6,low=12.6,fan=12.,seen=25.3):
    J,v,nn,T,sr,p=load(fin);src=np.frombuffer(base64.b64decode(J['src']),np.int32);o,w,h=J['tow']['o'],J['tow']['w'],J['tow']['h'];m=p=='tank';K=weld(v,m.astype(float));X=np.zeros((K.max()+1,3));X[K]=v
    # the real top of the back collar as one line, from the middle to where the strap begins. Not the open edge of the mesh: that is the end of the turned-in lip, 1.2 cm lower
    back=v[m&(v[:,1]>.4)&(v[:,2]>112)];top=[]
    for a in np.linspace(0,1,9):                 # by direction seen from the middle of the neck, so the steep sides are read as well as the flat back
        an=a*np.radians(84);d=np.array([np.sin(an),np.cos(an)]);c0=np.array([0,0.]);q=np.c_[abs(back[:,0]),back[:,1]]-c0;l=np.linalg.norm(q,axis=1);near=(q@d/l>np.cos(np.radians(9)))&(l<10.5);n_=back[near];l=l[near]
        t_=n_[:,2]>n_[:,2].max()-.35;top.append([abs(n_[t_,0]).mean() if a else 0,n_[t_,1].mean(),n_[t_,2].mean()])
    R=np.array(top)
    for _ in range(2):R[1:-1]=.5*R[1:-1]+.25*(R[:-2]+R[2:])
    R=np.r_[R[:0:-1]*[-1,1,1],R];al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))];al-=al[len(al)//2];print('back neckline length',(al[-1]-al[0]).round(1),R[len(R)//2:].round(1).tolist())
    out=m&(nn[:,1]>.15)&(v[:,1]>2);P=v[out];Y=lambda x,z:griddata(P[:,[0,2]],P[:,1],np.c_[np.clip(x,-10.5,10.5),np.maximum(z,70)],'linear',fill_value=np.nan)
    u=np.linspace(-1,1,w);G=np.zeros((h,w,3));wave=.5+.5*np.cos(np.pi*3.5*u+.5)+.18*np.sin(9*u+1)
    # tucked along the whole back neckline: as much cloth goes in as hangs out, spread evenly along the curve
    a=half*u;x,ry,rz=[np.interp(a,al,R[:,e]) for e in range(3)]
    for _ in range(2):x,ry,rz=gauss(x),gauss(ry),gauss(rz)
    n=np.c_[-np.gradient(ry),np.gradient(x)];n/=np.linalg.norm(n,axis=1)[:,None]     # away from the neck, level
    ed=sm((abs(u)-.8)/.2)                    # 1 at the side edges: the corners go down first
    G[6]=np.c_[x+n[:,0]*.1,ry+n[:,1]*(.05+.12*wave),rz+.62+.1*wave-.3*ed]         # over the top
    for r in range(6):                       # inside, between shirt and back
        k=5-r;z=rz-.3-k*.92-.3*ed;y=Y(x,z);y=np.where(np.isnan(y),ry,y);sl=1-n[:,1];G[r]=np.c_[x-n[:,0]*.6,np.minimum(gauss(y)-.6,ry-.68*n[:,1]+k*(.42+.4*sl)),z]
    st=(seen+.95*(G[6][:,2]-G[6][w//2,2]))/(h-7);   # the sides start higher on the neckline and hang that much longer, so the lower edge is level
    for r in range(7,h):
        s=(r-6)*st;f_=sm((s+.8)/fan);xx=x*(1-f_)+low*u*f_;q=G[r-1];z=q[:,2]-st
        for _ in range(4):
            y=Y(xx,z);y=np.where(np.isnan(y),ry,y);y=gauss(y)+.75+.95*wave*(1-sm(s/17))
            if r>9:y=np.maximum(y,q[:,1]-.25)
            z=q[:,2]-np.sqrt(np.maximum(st**2-(xx-q[:,0])**2-(y-q[:,1])**2,.35*st**2))
        G[r]=np.c_[xx,y,z]
    for _ in range(3):G[8:-1]=.5*G[8:-1]+.25*(G[7:-2]+G[9:])
    print('seen length middle',np.linalg.norm(np.diff(G[6:,13],axis=0),axis=1).sum().round(1),'side',np.linalg.norm(np.diff(G[6:,0],axis=0),axis=1).sum().round(1),'lowest',G[-1][[0,13,26],2].round(1))
    json.dump(G.reshape(-1,3).tolist(),open('gd/net.json','w'))
    B=np.frombuffer(base64.b64decode(J['towb']['b']),np.float32).reshape(-1,4).copy();f=J['towb']['f'];subprocess.run(['node','lieon.js',site,fin,'gd/net.json','gd/lie.json'],check=True);L=json.load(open('gd/lie.json'))
    i0,n=J['towb']['o'],J['towb']['n'];v[i0:i0+n]=np.reshape(L['p'],(-1,3));nn[i0:i0+n]=np.reshape(L['n'],(-1,3))
    d1=np.gradient(G,axis=1);d0=np.gradient(G,axis=0);N=nz(np.cross(d1,d0));N*=np.sign(N[16,13,1]);wi=np.frombuffer(base64.b64decode(J['wi']),np.uint8).reshape(-1,4).copy();ww=np.frombuffer(base64.b64decode(J['ww']),np.float32).reshape(-1,4).copy();names=len(J['names']);M=np.zeros((len(v),names));np.add.at(M,(np.arange(len(v))[:,None],wi),ww);ti=np.where(m)[0];tr=cKDTree(v[ti])
    for i in np.where(p=='towel')[0]:
        k=src[i]-o;r,c=divmod(k,w);v[i]=G[r,c];nn[i]=N[r,c]
        # inside and over the edge it moves with the collar right there
        at=G[r,c] if r>8 else np.array([G[6,c,0],ry[c],rz[c]]);dd,ii=tr.query(at,6);g=1/(dd+.4)**2;q=(M[ti[ii]]*g[:,None]).sum(0)/g.sum();e=np.argsort(-q)[:4];wi[i]=e;ww[i]=q[e]/q[e].sum()
    # hidden skin under the tucked part gives way, nothing above the towel moves
    k=np.isin(p,['head','chest'])&(v[:,1]>2)&(abs(v[:,0])<10.5);zr=np.interp(v[:,0],x,rz);k=k*sm((zr+.2-v[:,2])/1.2)*(1-sm((zr-v[:,2]-6)/3))*(1-sm((abs(v[:,0])-9)/1.4));v[:,1]-=.6*k;print('skin points eased',int((k>.05).sum()))
    J['v']=enc(v);J['nn']=enc(nn);J['wi']=base64.b64encode(wi.tobytes()).decode();J['ww']=enc(ww);json.dump(J,open(fout,'w'),separators=(',',':'))
def gauss(y):
    y=np.asarray(y,float)
    for _ in range(3):y=np.r_[y[0],.5*y[1:-1]+.25*(y[:-2]+y[2:]),y[-1]]
    return y
if __name__=='__main__':run(*sys.argv[1:4])
