"""side view of the face in numbers, all finished heroes against Oriang: where nose base, lips and chin stand against forehead, nose tip, cheek and eye. python3 ceph.py"""
import json,base64,glob,numpy as np
from clotho import ray
d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
R='/home/user/characters4kalyeah/characters/';S={}
tri=lambda F:np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]
for n in('C01_Narda','C02_Jumong','C03_Inggo','C04_Jopay'):
    for f in glob.glob(R+n+'/polish/*.json'):
        try:
            D=json.load(open(f))
            if 'part' not in D or 'T' not in D or 'eyes' not in D:continue
            v=d(D['v'],'f4').reshape(-1,3);T=d(D['T'],'u2' if D['n']<65536 else 'u4').reshape(-1,3).astype(int);p=np.array(D['part']);t=T[p[T[:,0]]=='head'];e=v[np.array(D['eyes']['l']['i'])];S[n[4:]]=(v,t,(e[:,2].min()+e[:,2].max())/2,e);break
        except Exception as x:print(n,repr(x)[:90])
for n,f in(('first','t/b4/headj.npz'),('now','headj.npz')):
    z=np.load(f,allow_pickle=True);V=z['V'];e=V[z['tag']=='balll'];S[n]=(V,tri(z['F']),(e[:,2].min()+e[:,2].max())/2,e)
def curve(v,t,x,zz):
    fr=t[v[t][:,:,1].max(1)<4];return -60+ray(v,fr,np.c_[np.full(len(zz),x),np.full(len(zz),-60.),zz],np.tile([0,1.,0],(len(zz),1)),'near')
def marks(n):
    v,t,ez,e=S[n];zz=np.linspace(ez-22,ez+16,760);y=curve(v,t,.03,zz);nt=np.nanargmin(np.where((zz<ez)&(zz>ez-9),y,np.nan));
    w=v[np.unique(t)];k=(np.abs(w[:,0])<1.6)&(w[:,1]<y[nt]+6.0)&(w[:,2]<zz[nt]-4);me=w[k,2].min()      # the chin: lowest skin in the front, the neck stands further back
    ok=np.isfinite(y);y=np.interp(zz,zz[ok],y[ok])
    return v,t,ez,zz,y,nt,me,e
if __name__=='__main__':
    print('all in 1/100 of the height eye to chin. minus: in front')
    print('hero     brow>  tip  base  Ulip  Llip  dent  chin |angle brow-base-chin | lips to line tip-chin | base behind nose tip | cheek(x.35)-base | eye front-base | base height')
    for n in S:
        v,t,ez,zz,y,nt,me,e=marks(n);h=ez-me;q=(zz-me)/h;f=lambda a,b,w:(lambda m:m[np.nanargmin(w*y[m])])(np.where((q>a)&(q<b)&np.isfinite(y))[0])
        br=f(1.15,1.3,1);tipq=q[nt];bs=f(.40,tipq-.08,-1);ul=f(.34,q[bs]-.02,1);ll=f(.22,.345,1);de=f(.14,.27,-1);ch=f(.04,.17,1)
        P=lambda i:np.array([y[i],zz[i]]);A=P(br)-P(bs);B=P(ch)-P(bs);ang=np.degrees(np.arccos(A@B/np.linalg.norm(A)/np.linalg.norm(B)));cr=A[0]*B[1]-A[1]*B[0];ang=ang if cr<0 else 360-ang
        el=lambda i:y[i]-np.interp(zz[i],[zz[ch],zz[nt]],[y[ch],y[nt]]);o=y[br];c=np.mean([curve(v,t,s*.35*h,np.array([zz[bs]]))[0] for s in(1,-1)])
        u=lambda a:round(float(a/h*100),1);print(f'{n:7}',f'h{h:5.1f}',*[f'{u(y[i]-o):5}' for i in(nt,bs,ul,ll,de,ch)],'|',round(ang,1),'|',u(el(ul)),u(el(ll)),'|',u(y[bs]-y[nt]),'|',u(c-y[bs]),'|',u(e[:,1].min()-y[bs]),'|',round(float(q[bs]),2))
