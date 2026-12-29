"""arm of all four heroes in one ruler, ring by ring from shoulder to wrist, then hand and fingers. python3 armprof.py
all sizes are parts of the arm length (shoulder joint to wrist joint)"""
import json,base64,numpy as np
R='/home/user/characters4kalyeah/characters/';fs=dict(narda=R+'C01_Narda/polish/narda.json',jumong=R+'C02_Jumong/polish/jumong.json',inggo=R+'C03_Inggo/polish/inggo.json',jopay='site/jopay.json')
nz=lambda v:v/np.linalg.norm(v);res={}
for nm,f in fs.items():
    D=json.load(open(f));b=lambda k,t,q:np.frombuffer(base64.b64decode(D[k]),t).reshape(-1,q);v=b('v','f4',3);T=b('T','u2',3).astype(int);p=np.array(D['part']);H=np.array(D['H']);n=D['names'];J=lambda x:H[n.index(x)]
    for q in 'lr':
        U,E,W=J('upperarm_'+q),J('lowerarm_'+q),J('hand_'+q);L=np.linalg.norm(E-U)+np.linalg.norm(W-E);t=T[(p[T]=='arm_'+q).all(1)] if T.max()<len(p) else T[(T<len(p)).all(1)];t=t[(p[t]=='arm_'+q).all(1)];o=[]
        for a,c,k in((U,E,(.3,.45,.6,.75,.9,1.)),(E,W,(.1,.2,.35,.5,.65,.8,.9,1.,1.08))):
            u=nz(c-a);e2=nz(np.cross(u,[0,1,0]));e3=np.cross(u,e2)
            for s in k:
                h=(v-a)@u-s*np.linalg.norm(c-a);P=[]
                for i,j in((0,1),(1,2),(2,0)):
                    x,y=t[:,i],t[:,j];m=h[x]*h[y]<0;w=(h[x]/(h[x]-h[y]+1e-12))[m];P.append(v[x[m]]*(1-w[:,None])+v[y[m]]*w[:,None])
                P=np.concatenate(P)-a;P=P[np.linalg.norm(P-u*(s*np.linalg.norm(c-a)),axis=1)<.24*L];o.append((np.ptp(P@e2)/L,np.ptp(P@e3)/L) if len(P)>3 else (np.nan,)*2)
        fin=[]
        for g in('thumb','index','middle','ring','pinky'):
            c=[J(x) for x in sorted(z for z in n if z.startswith(g+'_0') and z.endswith('_'+q))];tip=v[(p=='arm_'+q)];d=nz(c[-1]-c[-2]);k=np.linalg.norm(tip-c[-1]-d*np.clip((tip-c[-1])@d,0,None)[:,None],axis=1)<.05*L;e=((tip[k]-c[-1])@d).max() if k.any() else np.nan;fin.append((sum(np.linalg.norm(x-y) for x,y in zip(c,c[1:]))+e)/L)
        ang=np.degrees(np.arccos(np.clip(nz(E-U)@nz(W-E),-1,1)));d=nz(E-U)
        res[nm,q]=(L,np.linalg.norm(W-E)/np.linalg.norm(E-U),ang,o,fin,np.linalg.norm(J('middle_01_'+q)-W)/L,U)
K=[('U%.2f'%s) for s in(.3,.45,.6,.75,.9,1.)]+[('F%.2f'%s) for s in(.1,.2,.35,.5,.65,.8,.9,1.,1.08)];N=list(fs)
print('left arm            ',*('%14s'%n for n in N));g=lambda s,F:print('%-20s'%s,*('%14s'%F(res[n,'l']) for n in N))
g('arm length',lambda r:'%.1f'%r[0]);g('forearm/upper arm',lambda r:'%.2f'%r[1]);g('bend at rest',lambda r:'%.0f'%r[2])
for i,k in enumerate(K):g(k+' wide/deep',lambda r:'%.3f %.3f'%r[3][i])
g('wrist to knuckle',lambda r:'%.3f'%r[5])
for i,k in enumerate(('thumb','index','middle','ring','little')):g(k,lambda r:'%.3f'%r[4][i])
g('right-left biggest',lambda r:'')
for n in N:print(n,'largest difference right to left',np.nanmax(np.abs(np.array(res[n,'l'][3])-np.array(res[n,'r'][3]))).round(4),'fingers',np.abs(np.array(res[n,'l'][4])-np.array(res[n,'r'][4])).max().round(4))
