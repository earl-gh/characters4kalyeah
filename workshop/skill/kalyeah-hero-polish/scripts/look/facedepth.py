"""The face mask sits too far in front of the ear. Slide it back along the depth only: the front view keeps the lines of the sheet.
Everything on the head takes the same field, so nothing clips. python3 facedepth.py HERO IN.json OUT.json CM"""
import sys,json,base64,numpy as np
from midl import load
from wearlib import *
NO={'chest','tank','shirt','towel','towelskin','arm_l','arm_r','cord','stone','leg','leg_cap','shorts','skirt','sole_l','sole_r','prop','rope','pocket','hips','bracelets','wrist','gone'}
EAR={'nar':4.9,'jum':5.8,'ing':5.6}
def lin(t,s=.22):       # straight slope with round ends
    t=np.clip(t,0,1);k=1/(1-s);return np.where(t<s,k*t*t/2/s,np.where(t>1-s,1-k*(1-t)**2/2/s,k*(t-s/2)))
sm=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip(t,0,1))
def field(k,q,D):      # q: points against the eye (x,y,z); depth step, back is plus
    y,z=q[:,1],q[:,2];e=np.exp(-((z+.3)/2.6)**2);y1=-3.6+4.3*e          # the eye with its lids moves as one piece, the cheek and the jaw shorten from farther front
    y2=EAR[k]+.7+0*z;lo=sm((z+19.5)/5.5)                                    # fades out down the neck
    return D*(1-lin((y-y1)/(y2-y1)))*lo
def run(k,a,b,D):
    J,v,nn,T,sr,p=load(a);T=T.reshape(-1,3);c=np.array(J['eyes']['l']['c'],float);O=np.array([0,c[1],c[2]]);mv=~np.isin(p,list(NO))&(v[:,2]>c[2]-21)
    ball=np.isin(sr,J['eyes']['l']['i']+J['eyes']['r']['i'])&(p=='head');d=np.zeros(len(v));q=v-O;d[mv]=field(k,q[mv],D);d[ball]=D
    if 'ribc' in J:       # a loose ribbon keeps its form: one step for all of it, the one of its root
        rs=field(k,np.array(J['ribc'],float)[:1]-O,D)[0];d[p=='ribbon']=rs
    w=v.copy();w[:,1]+=d;h=.02;f=lambda s:field(k,q[mv]+s,D);dy=(f([0,h,0])-f([0,-h,0]))/2/h;dz=(f([0,0,h])-f([0,0,-h]))/2/h;m=nn[mv].copy();m[:,1]/=1+dy;m[:,2]-=m[:,1]*dz;m/=np.linalg.norm(m,axis=1)[:,None]+1e-9;n2=nn.copy();r=(~ball&(p!='ribbon'))[mv];n2[np.where(mv)[0][r]]=m[r]
    enc=lambda x:base64.b64encode(np.asarray(x,np.float32).tobytes()).decode();J['v']=enc(w);J['nn']=enc(n2)
    for s in'lr':J['eyes'][s]['c'][1]+=D
    dec=lambda s:np.frombuffer(base64.b64decode(s),np.float32).reshape(-1,3).copy().astype(float)
    if 'gog' in J:g=dec(J['gog']['p']);print('gog box',g.min(0).round(1),g.max(0).round(1));N=dec(J['gog']['n']);g2=g-O if abs(g[:,2]).max()>60 else None
    if 'gog' in J and g2 is not None:g[:,1]+=field(k,g2,D);J['gog']['p']=enc(g)
    if 'ribc' in J:
        R=np.array(J['ribc'],float);print('ribc',R.shape);R[:,1]+=rs;J['ribc']=R.tolist()
    if 'hull' in J:H=np.array(J['hull']['p'],float);print('hull z',H[:,2].min().round(1),H[:,2].max().round(1))
    t=T[mv[T].all(1)];cr=lambda X:np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);print(k,'turned',int(((cr(w)*cr(v)).sum(1)<0).sum()),'steepest',dy.min().round(2),'parts',sorted(set(p[mv])))
    json.dump(J,open(b,'w'),separators=(',',':'))
if __name__=='__main__':run(sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]))
