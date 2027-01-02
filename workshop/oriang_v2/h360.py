"""bare heads all round, and sections: Oriang against the accepted heroes. python3 h360.py [pictures]"""
import json,base64,numpy as np,subprocess,sys,os
from mj import out
from clotho import ray
R='/home/user/characters4kalyeah/characters/';d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def hero(f):
    D=json.load(open(f));v=d(D['v'],'f4').reshape(-1,3);T=d(D['T'],'u4' if len(base64.b64decode(D['T']))%12==0 and D.get('wide',0) else 'u4')
    return D,v,T
H={}
for n,f in(('jopay',R+'C04_Jopay/polish/jopay.json'),('inggo',R+'C03_Inggo/polish/inggo.json')):
    try:
        D=json.load(open(f));print(n,[k for k in D][:40]);v=d(D['v'],'f4').reshape(-1,3);p=np.array(D['part']);print(sorted(set(p.tolist())));H[n]=(D,v,p)
    except Exception as e:print(n,repr(e))
z=np.load('headj.npz',allow_pickle=True);O_=(z['V'],z['F'])
def tri(F):F=np.asarray(F);return np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]] if F.shape[1]==4 else F
E={}
E['oriang']=(z['V'],tri(z['F']))
for n,(D,v,p) in H.items():
    b_=base64.b64decode(D['T']);T=np.frombuffer(b_,'u2' if D['n']<65536 else 'u4').reshape(-1,3).astype(int)
    k=p[T[:,0]]=='head';E[n]=(v,T[k])
def prof(v,t,z0,z1,n=60):
    q=np.linspace(z0,z1,n);fr=t[v[t][:,:,1].max(1)<0];return q,-60+ray(v,fr,np.c_[np.full(n,.03),np.full(n,-60.),q],np.tile([0,1.,0],(n,1)),'near')
def sec(v,t,zz,az):
    u=np.stack([np.sin(az),-np.cos(az),0*az],1);return ray(v,t,np.tile([0,-3.,zz],(len(az),1)),u,'far')
EYE={'oriang':132.72}
for n,(v,t) in E.items():
    if n!='oriang':
        b=H[n][0]['eyes'];print(n,'eyes',json.dumps(b)[:200])
if 'pic' in sys.argv:
    P=[]
    for n,(v,t) in E.items():
        k=np.unique(t);c=v[k];zc=(c[:,2].min()+c[:,2].max())/2;print(n,c.min(0).round(1),c.max(0).round(1));out(f't/e_{n}.json',v,np.c_[t,-np.ones(len(t),int)])
        P.append(subprocess.Popen(['node','still.js',f't/e_{n}.json','ha_c.png',f't/e_{n}.png']+[f'g:{a}:{e}:0:0:{zc+1}:34' for a,e in((0,0),(35,0),(65,0),(90,0),(45,-25),(135,0))],env=dict(os.environ,FOV='3',PX='420',COL='6')))
    [q.wait() for q in P]
    from PIL import Image
    o=Image.new('RGB',(2520,420*len(E)));[o.paste(Image.open(f't/e_{n}.png').convert('RGB'),(0,420*i)) for i,n in enumerate(E)];o.save('t/e.png')
