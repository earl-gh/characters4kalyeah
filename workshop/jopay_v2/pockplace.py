"""where the back pocket sits on the pants, Jopay against Inggo. python3 pockplace.py"""
import json,base64,numpy as np
from scipy.spatial import cKDTree
for nm,f in(('inggo','/home/user/characters4kalyeah/characters/C03_Inggo/polish/inggo.json'),('jopay','site/jopay.json')):
    D=json.load(open(f));b=lambda k,t,q:np.frombuffer(base64.b64decode(D[k]),t).reshape(-1,q);p=np.array(D['part']);v=b('v','f4',3)[:len(p)].astype(float);ww=b('ww','f4',4)[:len(p)];wi=b('wi','u1',4)[:len(p)];n=D['names'];H=dict(zip(n,np.array(D['H'])))
    hp,kn=H['thigh_l'],H['calf_l'];TH=np.linalg.norm(hp-kn);s=v[p=='shorts'];q=v[(p=='pocket')&(v[:,0]>0)];top=s[:,2].max();back=s[(s[:,1]>0)&(np.abs(s[:,0])<.8)];cr=s[np.abs(s[:,0])<1][:,2].min();w=np.abs(s[np.abs(s[:,2]-hp[2])<1.5][:,0]).max()
    I=np.where((p=='shorts')&(v[:,1]>0))[0];t=cKDTree(v[I]);tw=np.array([sum(ww[i][e] for e in range(4) if n[wi[i][e]].startswith('thigh_')) for i in I])
    print(nm,'thigh %.1f'%TH,'hip z %.1f x %.1f'%(hp[2],hp[0]),'waist-hip %.2f'%((top-hp[2])/TH),'crotch-hip %.2f'%((cr-hp[2])/TH),'hem-hip %.2f'%((s[:,2].min()-hp[2])/TH),'half width %.2f'%(w/TH))
    print('   pocket x %.1f..%.1f'%(q[:,0].min(),q[:,0].max()),'middle/half width %.2f'%(q[:,0].mean()/w),'x-hipx /thigh %.2f'%((q[:,0].mean()-hp[0])/TH),'top-hip %.2f bottom-hip %.2f'%((q[:,2].max()-hp[2])/TH,(q[:,2].min()-hp[2])/TH),'size/thigh %.2f x %.2f'%(np.ptp(q[:,0])/TH,np.ptp(q[:,2])/TH),'seat depth %.2f'%((s[:,1].max()-hp[1])/TH))
    c=np.array([q[:,0].mean(),0,0])
    for z in np.linspace(q[:,2].min(),q[:,2].max(),4):
        y=q[np.abs(q[:,2]-z)<1.5][:,1].max();j=t.query([c[0],y,z],k=4)[1];print('     z-hip %.2f thigh weight %.2f'%((z-hp[2])/TH,tw[j].mean()))
