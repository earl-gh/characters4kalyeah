"""Gray body of Oriang: trunk, shoulders and thighs new, arms and lower legs from her own net (they fit the sheet), head from sculpt.py.
Always written with a plain shirt and shorts. cm, z up, front = -y, floor 0"""
import numpy as np,pickle,trimesh
from sculpt import PI,sm,smin,smooth,neck,O
from skimage.measure import marching_cubes
from mj import out
B=np.load('body.npz',allow_pickle=True);J=pickle.load(open('parts.pkl','rb'))['H'];nm=[str(p) for p in B['parts']]
L2=lambda k:np.array(J[k]);SH,EL,CV,HP,KN=[L2(k) for k in('upperarm_l','lowerarm_l','clavicle_l','thigh_l','calf_l')]
def cap(p,a,b,ra,rb,sq=1.):
    d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);q=p-a-t[...,None]*d;return np.linalg.norm(q,axis=-1)-(ra+(rb-ra)*t)
def slab(p,T,n=2.3):
    z=np.clip(p[...,2],T[0,0],T[-1,0]);w,f,b=[PI(T[:,0],T[:,i])(z) for i in(1,2,3)];c=(f+b)/2;d=(b-f)/2;r=(np.abs(p[...,0]/w)**n+np.abs((p[...,1]-c)/d)**n)**(1/n);return np.maximum((r-1)*np.minimum(w,d)*.95,np.maximum(p[...,2]-T[-1,0],T[0,0]-p[...,2]))
TR=np.array([(68,10.4,-7.2,7.9),(72,11.5,-7.6,8.4),(78,11.7,-7.8,7.6),(84,10.9,-7.9,6.0),(90,10.7,-7.9,6.0),(97,11.3,-8.2,7.0),(103,11.6,-7.9,7.6),(107,9.2,-6.9,7.0),(110,5.4,-5.4,5.6),(112,3.0,-3.4,3.8)])
HA,FT=L2('hand_l'),L2('foot_l');S0,S1=np.array([5.6,.9,109.9]),SH+[-1.0,0,-1.9]
def limb(q):
    a=EL+(HA-EL)*.28;f=np.minimum(cap(q,S1,EL,3.95,3.5),np.minimum(cap(q,EL,a,3.5,3.45),cap(q,a,HA,3.45,2.5)));return f
def leg(q):
    a=KN+(FT-KN)*.33+[0,.7,0];b=KN+(FT-KN)*.86;f=cap(q,HP+[-.2,.2,1],KN,7.0,4.75);f=smin(f,cap(q,KN,a,4.6,4.55),1.2);f=smin(f,cap(q,a,b,4.5,3.1),1.2);return smin(f,np.linalg.norm(q-(KN+[0,-1.5,.2]),axis=-1)-3.2,1.8)
sy=lambda p:np.abs(p)*[1,0,0]+p*[0,1,1]
def body(p):
    q=sy(p);f=slab(q,TR);f=smin(f,cap(q,S0,S1,3.0,3.95),2.8);f=smin(f,limb(q),2.4);f=smin(f,leg(q),2.2);return smin(f,neck(q-O),2.4)
def onto(V,w,fn,it=6):
    for _ in range(it):
        f=fn(V);g=np.stack([fn(V+d)-fn(V-d) for d in np.eye(3)*.05],-1)/.1;V=V-(w*f)[:,None]*g/np.maximum((g**2).sum(1),.3)[:,None]
    return V
# plain shirt: loose straight tube, wide sleeves. plain shorts
TS=np.array([(54,20.3,-11.2,11.0),(62,18.9,-11.1,10.9),(70,16.6,-10.9,10.5),(77,15.0,-10.5,10.0),(84,14.0,-10.1,9.0),(94,13.1,-9.6,8.6),(102,12.3,-9.0,8.7),(107,10.9,-7.8,8.3),(110,9.4,-6.8,7.7),(115.5,7.0,-5.8,7.0)])
U=(EL-SH)/np.linalg.norm(EL-SH);ND=np.array([0,-.42,1.]);ND/=np.linalg.norm(ND)
def shirt(p):
    q=sy(p);t=slab(q,TS,2.5);f=smin(t,cap(q,S0,S1,3.9,4.6),4.6);arm=cap(q,S1,S1+U*18,4.65,6.7);f=smin(f,arm,2.6);end=(q-SH)@U-15.
    f=np.maximum(f,np.minimum(end,t));s=np.maximum(f,-(f+.5));s=np.maximum(s,57.5-p[...,2])
    zr=np.interp(p[...,1],[-3,4],[7.4,2.2]);hole=(((q[...,0]/(6.9+.34*np.maximum(p[...,2]-110,0)))**2+((np.minimum(p[...,2],115.2)-115.2)/zr)**2)**.5-1)*5;return np.maximum(s,-hole)
def shorts(p):
    q=sy(p);T=np.array([(57.5,1.5,-7.6,8.2),(60,4.5,-8.2,8.7),(64,10.5,-8.5,9.0),(68,12.9,-8.6,9.1),(80,13.0,-8.6,9.1)]);a=(KN-HP)/np.linalg.norm(KN-HP);f=smin(slab(q,T),cap(q,HP+a*6+[-.3,1.2,0],KN+[.2,.6,0],8.4,8.3),4.5);return np.maximum(np.maximum(np.maximum(f,-(f+.5)),(q-HP)@a-26.5),p[...,2]-60.5)
def mesh(fn,lo,hi,h,n):
    ax=[np.arange(a,b,h) for a,b in zip(lo,hi)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);f=np.concatenate([fn(G[i:i+24]) for i in range(0,len(G),24)]);f=np.concatenate([f[:0:-1],f]).astype(np.float32);v,t,_,_=marching_cubes(f,0,spacing=(h,)*3);return smooth(v+[-ax[0][-1],lo[1],lo[2]],t,n),t
def net(k,cut):
    F=B['F'][B['FP']==nm.index(k)];T=np.r_[F[:,:3],F[F[:,3]>=0][:,[0,2,3]]];M=trimesh.Trimesh(B['V'],T,process=False);M.remove_unreferenced_vertices();M.merge_vertices(merge_tex=True,merge_norm=True);M=M.subdivide_loop(2);V,T=np.array(M.vertices),np.array(M.faces);k_=cut(V)[T].all(1);return V,T[k_]
if __name__=='__main__':
    P=[]
    S=np.load('sculpt.npz');P.append((S['V']+O,S['T'],'skin'))
    v,t=mesh(body,(0,-11,64),(26,12,117.),.3,6);np.savez('trunk.npz',V=v,T=t)      # private: kept for the net, never drawn alone
    v=onto(v,sm((v[:,2]-111.5)/2.5)*(np.abs(v[:,0])<8),lambda p:neck(p-O));np.savez('trunk.npz',V=v,T=t)
    k=(v[:,2]>100)&(v[:,2]<115.5)&(np.abs(v[:,0])<8.2);P.append((v,t[k[t].all(1)],'skin'))
    sm2=lambda V,T,w,n:V+(smooth(V,T,n,.5,True)-V)*w[:,None]
    for a in('arm_l','arm_r'):
        V,T=net(a,lambda V:((sy(V)-SH)@U)>9);d=(HA-EL);k=(sy(V)-EL)@d/(d@d);w=1-sm((k-.45)/.5);V=onto(V,w,lambda p:limb(sy(p)));P.append((sm2(V,T,np.where(k<1.04,1,0)*1.,14),T,'skin'))
    V,T=net('leg',lambda V:V[:,2]<56);w=sm((V[:,2]-10)/11);V=onto(V,w,lambda p:leg(sy(p)));P.append((sm2(V,T,sm((V[:,2]-7)/5),14),T,'skin'))
    P.append((*mesh(shirt,(0,-13,55),(34,13,117),.27,10),'shirt'));P.append((*mesh(shorts,(0,-11,42),(24,12,79),.27,10),'shorts'))
    C={'skin':[.62,.58,.54],'shirt':[.50,.50,.52],'shorts':[.36,.37,.40]};V=[];T=[];K=[];n=0
    for v,t,c in P:V.append(v);T.append(t+n);n+=len(v);K.append(np.tile(C[c],(len(v),1)))
    V,T,K=map(np.concatenate,(V,T,K));np.savez('gray.npz',V=V,T=T,K=K);out('g1.json',V,np.c_[T,-np.ones(len(T),int)],K);print(len(V),len(T))
