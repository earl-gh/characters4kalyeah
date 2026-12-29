"""which cloth lies on which, as a test. Each pair: inner, outer. Says how many points of the inner one stand out of the outer one, and how deep. python3 layers.py"""
from wearq import *
import pickle
PAIR=[('chest','shirt'),('sleeve_l','shirt'),('sleeve_r','shirt'),('arm_l','sleeve_l'),('arm_r','sleeve_r'),('shirt','sash'),('strap','sash'),('shirt','strap'),('skirt2','shirt'),('skirt','skirt2'),('pants','skirt'),('leg','pants'),('skirt2','sash')]
if __name__=='__main__':
    Z=pickle.load(open('parts.pkl','rb'));P=Z['P'];H.update(Z['H']);bad=0
    for a,b,*w in PAIR:
        V,F=P[a][:2];C=P[b];T=tri(C[1]);q,n,ed=near(V,C[0],T);d=((V-q)*n).sum(1);l=np.linalg.norm(V-q,axis=1);c=np.array([0,0,1.])
        ax=V*[.25,.18,1]
        if 'sleeve' in a+b:s=a[-1] if a[-2]=='_' else b[-1];u=H['upperarm_'+s];e=nz(H['lowerarm_'+s]-u);ax=u+((V-u)@e)[:,None]*e
        out=nz(V-ax);face=(n*out).sum(1)>.3      # only against the outside of the outer cloth
        m=(d>.03)&(l<2.5)&face&~ed
        if w:m&=(V[:,1]<0) if w[0]=='front' else (V[:,1]>3)
        i=np.where(m)[0];bad+=len(i);print(f'{a:9s} under {b:9s}',f'{len(i):4d} points out',f'deepest {d[i].max():.2f} cm at {V[i[d[i].argmax()]].round(1).tolist()}' if len(i) else 'clean')
