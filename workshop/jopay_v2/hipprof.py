"""waist, hip, thigh, knee of all four heroes in one ruler: 0 = knee joint, 1 = hip joint. Clothed outline and leg. python3 hipprof.py
all sizes are parts of the thigh length (hip joint to knee joint)"""
import json,base64,numpy as np
R='/home/user/characters4kalyeah/characters/';fs=dict(narda=R+'C01_Narda/polish/narda.json',jumong=R+'C02_Jumong/polish/jumong.json',inggo=R+'C03_Inggo/polish/inggo.json',jopay='site/jopay.json')
for nm,f in fs.items():
    D=json.load(open(f));v=np.frombuffer(base64.b64decode(D['v']),'f4').reshape(-1,3);p=np.array(D['part']);v=v[:len(p)]
    H=np.array(D['H']);n=D['names'];J=lambda b:H[n.index(b)];h,k,a=J('thigh_l'),J('calf_l'),J('foot_l');L=np.linalg.norm(h-k)
    print('\n%s thigh %.1f shin %.1f | hip joints apart %.2f, height of hip %.1f, knee x %.1f, ankle x %.1f | shoulder joints apart %.2f | parts %s'%(nm,L,np.linalg.norm(k-a),2*h[0]/L,h[2],k[0],a[0],2*J('upperarm_l')[0]/L,sorted(set(p))[:30]))
    for t in(1.5,1.35,1.2,1.1,1.0,.9,.8,.7,.6,.5,.3,.15,0):
        z=k[2]+t*(h[2]-k[2]);o='%5.2f '%t
        for q in('hips','shorts','leg','tank'):
            s=v[(p==q)&(np.abs(v[:,2]-z)<.9)]
            if len(s)<4:o+=' %-7s   -              '%q;continue
            if q in('leg',):s=s[s[:,0]>0];o+=' %-7s w %.2f d %.2f y%+.2f..%+.2f'%(q,np.ptp(s[:,0])/L,np.ptp(s[:,1])/L,(s[:,1].min()-h[1])/L,(s[:,1].max()-h[1])/L)
            else:o+=' %-7s w %.2f d %.2f y%+.2f..%+.2f'%(q,np.ptp(s[:,0])/L,np.ptp(s[:,1])/L,(s[:,1].min()-h[1])/L,(s[:,1].max()-h[1])/L)
        print(o)
