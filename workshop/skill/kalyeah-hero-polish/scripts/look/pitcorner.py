"""Where the corner of armpit lies at every move, from the joint: out along the arm side, down along the trunk. python3 pitcorner.py HERO DUMP"""
import sys
from pitsec import *
h,dump=sys.argv[1:3];f=dict(jum='jumong',ing='inggo')[h];J,v,nn,T,sr,p=load(f'../new_{h}/site/{f}.json');D=json.load(open(dump))
for k,e in D.items():
    x=np.array(e['p']).reshape(-1,3);C=np.array(e['C']).reshape(3,3)
    for q in'lr':
        S,E=np.array(e['S'+q]),np.array(e['E'+q]);dn=-C[:,2];u=nz(E-S);f_=nz(np.cross(u,dn));e1=nz(dn);e2=nz(np.cross(f_,e1));e2*=np.sign(e2@u);O=[]
        for ps in(('chest','arm_'+q),('tank',)):
            g=cut(x,T[np.isin(p,ps)[T].all(1)],S,f_).reshape(-1,3)-S;X,Z=g@e2,g@e1;lift=np.degrees(np.arccos(u@dn));bis=np.radians(lift/2)
            # corner: the point nearest to the joint inside the angle of arm and trunk
            a=np.degrees(np.arctan2(X,Z));m=(a>-8)&(a<min(lift-15,75))&(Z>1)&(np.hypot(X,Z)<22);i=np.argmin(np.hypot(X,Z)[m]) if m.any() else None;O.append('none' if i is None else 'out %4.1f down %4.1f'%(X[m][i],Z[m][i]))
        print(h,k.ljust(5),q,'lift %3.0f'%lift,'skin',O[0],'| shirt',O[1])
