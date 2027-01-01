"""numbers of the head: profile and round sections, all scaled to chin 0, eyes 1. python3 hnum.py"""
import sys;sys.argv=['h360.py']
exec(open('h360.py').read().split("if 'pic'")[0])
S={}
for n,(v,t) in E.items():
    ix=np.array(json.loads(json.dumps(H[n][0]['eyes']['l']['i'])) if n!='oriang' else np.where(z['tag']=='balll')[0]);
    if n!='oriang':ix=ix
    e=v[ix];ez=(e[:,2].max()+e[:,2].min())/2
    # lowest line of the chin: underside in front
    fr=t[v[t][:,:,1].max(1)<-4];ys=np.linspace(v[np.unique(t)][:,1].min()+1.5,v[np.unique(t)][:,1].min()+5,12);zc=-1e9;zc=(lambda h:np.nanmin(h))(60+ray(v,fr,np.c_[np.full(12,.03),ys,np.full(12,60.)],np.tile([0,0,1.],(12,1)),'near'));
    S[n]=(v,t,zc,ez-zc);print(n,'chin',zc.round(2),'eye',ez.round(2))
q=np.array([.02,.06,.1,.15,.2,.25,.3,.35,.4,.45,.5,.55,.6,.65,.7,.75,.8,.9,1,1.1,1.2,1.3,1.4,1.5,1.6,1.7])
print('profile: how far behind the upright through the brow (in eye heights x100)');R={}
for n,(v,t,zc,h) in S.items():
    fr=t[v[t][:,:,1].max(1)<0];zz=zc+q*h;y=-60+ray(v,fr,np.c_[np.full(len(q),.03),np.full(len(q),-60.),zz],np.tile([0,1.,0],(len(q),1)),'near');R[n]=(y-np.interp(1.2,q,y))/h*100
print('  h  '+'  '.join(f'{n:>7}' for n in S));[print(f'{a:4.2f} '+'  '.join(f'{R[n][i]:7.1f}' for n in S)) for i,a in enumerate(q)]
print('front depth at a width (share of eye height), behind the middle line; rows height, columns x .1 .. .7')
for a in(.1,.2,.3,.45,.6,.8,1.,1.25):
    print('height',a)
    for n,(v,t,zc,h) in S.items():
        fr=t[v[t][:,:,1].max(1)<1.5];X=np.array([.15,.25,.35,.45,.55,.65,.7])*h;y=np.nanmean([-60+ray(v,fr,np.c_[s*X,np.full(7,-60.),np.full(7,zc+a*h)],np.tile([0,1.,0],(7,1)),'near') for s in(1,-1)],0);y0=-60+ray(v,fr,np.array([[.03,-60.,zc+a*h]]),np.array([[0,1.,0]]),'near')[0];print('  %8s'%n,((y-y0)/h*100).round(0))
print('throat: height of the underside behind the chin, by distance behind the chin front')
for n,(v,t,zc,h) in S.items():
    f=v[np.unique(t)];y0=-60+ray(v,t,np.array([[.03,-60.,zc+.1*h]]),np.array([[0,1.,0]]),'near')[0];ys=y0+np.array([.1,.2,.3,.4,.5,.6,.7,.8])*h
    for x in(.03,.3*h,.5*h):print('  %8s x%.1f'%(n,x/h),((60+0*ys+ray(v,t,np.c_[np.full(8,x),ys,np.full(8,zc-.55*h)],np.tile([0,0,1.],(8,1)),'near')-60+zc-.55*h-zc)/h*100).round(0))
