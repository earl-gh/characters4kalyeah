import sys,json,base64,numpy as np
sys.path.insert(0,'/home/user/characters4kalyeah/workshop/skill/kalyeah-hero-polish/scripts/look');from sidenum import marks,nums,NORM
C='/home/user/characters4kalyeah/characters/'
def ld(p):
    J=json.load(open(p));f=lambda k,t:np.frombuffer(base64.b64decode(J[k]),t);V=f('v',np.float32).reshape(J['n'],-1)[:,:3].astype(float);return J,V,f('T',np.uint16).reshape(-1,3).astype(int),np.array(J['part'])
R={}
for k,p,tr in(('pae','site/paeng.json',None),('ing',C+'C03_Inggo/polish/inggo.json',(6.6,-2.7))):
    J,V,T,pt=ld(p);ez=np.mean([J['eyes'][q]['c'][2] for q in'lr']) if 'c' in J['eyes']['l'] else V[J['eyes']['l']['i']][:,2].mean();ey=J['eyes']['l']['c'][1] if 'c' in J['eyes']['l'] else V[J['eyes']['l']['i']][:,1].mean()
    h=V[np.isin(pt,['head','scalp'])];mid=h[abs(h[:,0])<1];s=1.
    if k=='pae':
        s=float(sys.argv[1]) if len(sys.argv)>1 else 10.6/17.8*1.0;W=(V-[0,ey,ez])*s+[0,0,ez];tr=((-0.0),0)
        e=V[(pt=='head')&(abs(V[:,0])>12)];print('ear box y',e[:,1].min(),e[:,1].max(),'z',e[:,2].min(),e[:,2].max());hy=e[:,1].min()+.30*np.ptp(e[:,1]);hz=e[:,2].min()+.42*np.ptp(e[:,2]);tr=((hy-ey)*s,(hz-ez)*s);print('head w',np.ptp(h[abs(h[:,2]-160)<2][:,0]),'depth',np.ptp(mid[:,1]),'top',h[:,2].max(),'chin',130.9)
    else:W=V-[0,ey,0]
    t=T[np.isin(pt[T],['head','scalp'] if k=='pae' else ['head']).all(1)];M=marks(W,t,ez);R[k]=nums(M,np.array(tr));print(k,tr,{a:tuple(np.round(b,1)) for a,b in M.items()})
for n in NORM:print('%-13s%8.2f +-%4.1f'%(n,*NORM[n]),*['%8.2f'%R[k][n] for k in R])
