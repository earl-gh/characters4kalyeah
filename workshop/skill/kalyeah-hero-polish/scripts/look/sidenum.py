"""Side view of a bare head against children of 12 (Leung 2014: mean, SD). python3 sidenum.py  -> table; import: marks(v,T,ez,trag), nums(M)"""
import sys,numpy as np
NORM={'N-Trg-Sn':(28.8,2.3),'Sn-Trg-Me':(36.8,2.8),'G-Sn-Pg':(168.8,5),'G-Prn-Pg':(147.8,5),'G-N-Prn':(144.2,4.8),'nose/TV':(26.5,3.7),'Cm-Sn-Ls':(99,11),'Li-Sm-Pg':(133.7,12),'G-Pg/TV':(3.7,2.5),'Trg-Sn/N-Me':(.86,.05)}
def cut(v,T):
    P=v[T];P=P[(P[:,:,0].min(1)<=1e-3)&(P[:,:,0].max(1)>=-1e-3)];s=[]
    for t in P:
        q=[]
        for i,j in((0,1),(1,2),(2,0)):
            A,B=t[i],t[j]
            if (A[0]<=0)!=(B[0]<=0):w=A[0]/(A[0]-B[0]);q.append((A+w*(B-A))[1:])
        if len(q)==2:s.append(q)
    return np.array(s)
def line(v,T,ez,zs):
    s=cut(v,T);o=[]
    for z in zs+ez:
        a,b=s[:,0],s[:,1];k=((a[:,1]<=z)!=(b[:,1]<=z));y=a[k,0]+(z-a[k,1])/(b[k,1]-a[k,1])*(b[k,0]-a[k,0]);o.append(y.min() if len(y) else np.nan)
    return np.array(o)
def marks(v,T,ez):
    zs=np.arange(6,-15.5,-.05);y=line(v,T,ez,zs);ok=~np.isnan(y);y=np.interp(-zs,-zs[ok],y[ok]);g=lambda a,b:(zs<=a)&(zs>=b);pt=lambda i:np.array([y[i],zs[i]])
    lo=lambda a,b,f:(lambda m:m[f(y[m])])(np.where(g(a,b))[0])
    P=lo(-1.5,-6.5,np.argmin);N=lo(1.8,-1.5,np.argmax);G=lo(4.5,1.5,np.argmin)
    # nose base: farthest from the chord nose tip to upper lip
    def far(i,j,sg=1):
        k=np.arange(i,j+1);d=pt(j)-pt(i);n=np.array([-d[1],d[0]])/np.linalg.norm(d);h=(np.c_[y[k],zs[k]]-pt(i))@n;h=h*np.sign(n[0]);return k[np.argmax(h)]
    z0=zs[P];L=lo(z0-1.8,z0-4.6,np.argmin);S=far(P,L);Pg=lo(z0-5.8,-15,np.argmin);c=np.diff(y[Pg:]);st=np.where(c>.12)[0];Me=Pg+(st[0] if len(st) else len(c)-1)
    m=np.where((zs<zs[L]-.3)&(zs>zs[Pg]+.6))[0];Sm=far(L,Pg);Li=L+np.argmin(y[L+8:Sm]-0) +8 if Sm>L+10 else L
    return {k:pt(i) for k,i in dict(G=G,N=N,Prn=P,Sn=S,Ls=L,Li=Li,Sm=Sm,Pg=Pg,Me=Me).items()}
def ang(a,b,c):u,w=a-b,c-b;return np.degrees(np.arccos((u@w)/np.linalg.norm(u)/np.linalg.norm(w)))
def nums(M,tr):
    d=lambda a,b:np.linalg.norm(a-b);tv=lambda a,b:np.degrees(np.arctan2(b[0]-a[0],a[1]-b[1]));cm=M['Prn']+(M['Sn']-M['Prn'])*.6
    return {'N-Trg-Sn':ang(M['N'],tr,M['Sn']),'Sn-Trg-Me':ang(M['Sn'],tr,M['Me']),'G-Sn-Pg':ang(M['G'],M['Sn'],M['Pg']),'G-Prn-Pg':ang(M['G'],M['Prn'],M['Pg']),'G-N-Prn':ang(M['G'],M['N'],M['Prn']),'nose/TV':-tv(M['N'],M['Prn']),'Cm-Sn-Ls':ang(cm,M['Sn'],M['Ls']),'Li-Sm-Pg':ang(M['Li'],M['Sm'],M['Pg']),'G-Pg/TV':tv(M['G'],M['Pg']),'Trg-Sn/N-Me':d(tr,M['Sn'])/d(M['N'],M['Me'])}
if __name__=='__main__':
    from sidegeo import H,load
    TR={'nar':(6.2,-1.6),'jum':(7.2,-3.2),'ing':(6.6,-2.7)};R={}
    for k,f in H.items():
        J,v,nn,T,sr,p=load(f);T=T.reshape(-1,3);c=np.array(J['eyes']['l']['c']);v=v-[0,c[1],0];T=T[(p=='head')[T].all(1)];M=marks(v,T,c[2]);R[k]=nums(M,np.array(TR[k]));print(k,{a:tuple(np.round(b,1)) for a,b in M.items()})
    print('%-13s%14s'%('','child 12'),*['%8s'%k for k in R]);[print('%-13s%8.2f +-%4.1f'%(n,*NORM[n]),*['%8.2f'%R[k][n] for k in R]) for n in NORM]
