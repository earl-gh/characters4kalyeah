"""collision of the body: spheres, capsules and cones between two spheres, each on one bone. Fitted to the locked skin. Writes collide.json"""
import numpy as np,json
N=np.load('net.npz');D=np.load('w1.npz');V=N['V'];W=D['W'];nm=[str(x) for x in D['names']];H=D['H'];ix={k:i for i,k in enumerate(nm)};pn=[str(p) for p in N['parts']];VP=N['VP'];use=np.isin(np.arange(len(V)),N['F1'])
j=lambda k:H[ix[k]].astype(float);C=[]
def fit(name,bone,a,b,wb,trim=.0):
    """radius at both ends: the middle distance of the skin that this bone moves, to the line"""
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);u=d/L;w=W[:,[ix[k] for k in wb]].sum(1);m=use&(w>.5)&(VP!=pn.index('teeth'));p=V[m]-a;t=p@u/L;r=np.linalg.norm(p-np.outer(p@u,u),axis=1);k=(t>-.05)&(t<1.05);A=np.c_[1-t[k],t[k]];(r0,r1),*_=np.linalg.lstsq(A,r[k],rcond=None);C.append(dict(name=name,bone=bone,a=a.round(2).tolist(),b=b.round(2).tolist(),ra=round(float(r0),2),rb=round(float(r1),2),err=round(float(np.percentile(np.abs(r[k]-A@[r0,r1]),90)),2)))
for q in 'lr':
    s=1 if q=='l' else -1;t=lambda *k:[x+'_'+q for x in k]
    fit('upperarm_'+q,'upperarm_'+q,j('upperarm_'+q)*.85+j('lowerarm_'+q)*.15,j('lowerarm_'+q),t('upperarm','upperarm_twist_01','upperarm_twist_02'))
    fit('lowerarm_'+q,'lowerarm_'+q,j('lowerarm_'+q),j('hand_'+q),t('lowerarm','lowerarm_twist_01','lowerarm_twist_02'))
    fit('hand_'+q,'hand_'+q,j('hand_'+q),(j('middle_01_'+q)+j('ring_01_'+q))/2,t('hand','index_metacarpal','middle_metacarpal','ring_metacarpal','pinky_metacarpal'))
    fit('thigh_'+q,'thigh_'+q,j('thigh_'+q)*.8+j('calf_'+q)*.2,j('calf_'+q),t('thigh','thigh_twist_01','thigh_twist_02'))
    fit('calf_'+q,'calf_'+q,j('calf_'+q),j('foot_'+q),t('calf','calf_twist_01','calf_twist_02'))
    fit('foot_'+q,'foot_'+q,j('foot_'+q)*[1,1,.45],j('ball_'+q)+[0,-2,.4],t('foot','ball'))
def add(name,bone,a,b,ra,rb):C.append(dict(name=name,bone=bone,a=a,b=b,ra=ra,rb=rb))
add('head_skull','head',[0,-3.4,137.4],[0,-3.4,137.4],10.6,10.6);add('head_back','head',[0,-.5,136.6],[0,-.5,136.6],8.9,8.9);add('head_jaw','head',[0,-6.4,127.],[0,-6.4,127.],7.2,7.2)
add('neck','neck_01',[0,.1,112.5],[0,-1.2,120.5],4.9,4.7)
for s in(1,-1):
    k='_l' if s>0 else '_r';add('chest'+k,'spine_05',[4.0*s,-.2,103.5],[4.2*s,-.6,95.5],7.5,7.2);add('belly'+k,'spine_02',[3.6*s,-.9,92],[3.8*s,-.7,84.5],6.9,7.0);add('pelvis'+k,'pelvis',[4.2*s,.1,80],[4.2*s,.3,73],7.6,7.7);add('shoulder'+k,'clavicle'+k,[5.6*s,.9,109.0],[13.2*s,.9,107.2],3.2,3.8)
json.dump(C,open('collide.json','w'),indent=0)
# how well they fill the body, without a picture: skin points outside or inside the shapes
def sd(p,c):
    a,b=np.array(c['a'],float),np.array(c['b'],float);d=b-a;t=np.clip((p-a)@d/max(d@d,1e-9),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1)-(c['ra']+(c['rb']-c['ra'])*t)
f=~np.isin(VP,[pn.index('teeth')])&use;fing=W[:,[i for i,k in enumerate(nm) if k.split('_')[0] in('index','middle','ring','pinky','thumb') and 'meta' not in k]].sum(1)>.3;x=np.abs(V[:,0]);ear=(x>10.4)&(V[:,2]>120);nose=(V[:,1]<-14)&(V[:,2]>120);m=f&~fing&~ear&~nose;S=np.min([sd(V[m],c) for c in C],0);print(len(C),'shapes. skin to shape: middle %.2f cm, 5%% %.2f, 95%% %.2f'%(np.median(S),*np.percentile(S,[5,95])))
z=V[m];i=np.argsort(-S)[:5];print('farthest',[(z[k].round().tolist(),S[k].round(1)) for k in i]);i=np.argsort(S)[:5];print('deepest',[(z[k].round().tolist(),S[k].round(1)) for k in i])
