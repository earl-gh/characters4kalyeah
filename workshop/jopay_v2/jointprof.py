"""height of shoulder and ankle on all four heroes, in one ruler. python3 jointprof.py"""
import json,base64,numpy as np
R='/home/user/characters4kalyeah/characters/';fs=dict(narda=R+'C01_Narda/polish/narda.json',jumong=R+'C02_Jumong/polish/jumong.json',inggo=R+'C03_Inggo/polish/inggo.json',jopay='site/jopay.json')
rows={}
def ad(k,n,x):rows.setdefault(k,{})[n]=x
for nm,f in fs.items():
    D=json.load(open(f));b=lambda k,t,q:np.frombuffer(base64.b64decode(D[k]),t).reshape(-1,q);v=b('v','f4',3).astype(float);p=np.array(D['part']);v=v[:len(p)];H=dict(zip(D['names'],np.array(D['H'],float)));g=lambda k:H[k]
    sh,hip,nk,hd=g('upperarm_l'),g('thigh_l'),g('neck_01'),g('head');T=nk[2]-hip[2];ad('torso hip to neck_01 cm',nm,T)
    for k in('spine_05','clavicle_l','upperarm_l','neck_02','head'):
        if k in H:ad(k+' over hip /torso',nm,(H[k][2]-hip[2])/T)
    ad('shoulder under neck_01 cm',nm,nk[2]-sh[2]);ad('shoulder x / torso',nm,sh[0]/T)
    he=v[p=='head'];c=he[(np.abs(he[:,0])<1.5)&(he[:,1]<he[:,1].min()+6)];ad('chin z over shoulder /torso',nm,(he[(np.abs(he[:,0])<2)&(he[:,1]<-6)][:,2].min()-sh[2])/T)
    # skin or cloth surface over the shoulder joint, and height of the armpit
    b_=v[np.isin(p,['chest','arm_l','tank'])]
    m=(np.abs(b_[:,0]-sh[0])<1.5)&(np.abs(b_[:,1]-sh[1])<3);ad('top of shoulder over joint /torso',nm,(b_[m][:,2].max()-sh[2])/T)
    for x in(.3,.5,.7,.85,1.,1.15):
        m=(np.abs(b_[:,0]-sh[0]*x)<1.);ad('outline at %.2f of shoulder x: over hip /torso'%x,nm,(b_[m][:,2].max()-hip[2])/T)
    sk=v[np.isin(p,['chest','arm_l'])];a=v[p=='arm_l'];ad('arm part top over joint',nm,(a[:,2].max()-sh[2]))
    kn,an,ba=g('calf_l'),g('foot_l'),g('ball_l') if 'ball_l' in H else None;le=v[(p=='leg')&(v[:,0]>0)];low=le[:,2].min();S=np.linalg.norm(an-kn);ft=np.ptp(le[le[:,2]<low+3][:,1])
    ad('foot length cm',nm,ft);ad('ankle joint over foot sole cm',nm,an[2]-low);ad('ankle joint / foot length',nm,(an[2]-low)/ft);ad('shin / thigh',nm,S/np.linalg.norm(kn-hip));ad('ankle / knee height',nm,(an[2]-low)/(kn[2]-low));ad('ankle y from heel /foot',nm,(le[le[:,2]<low+3][:,1].max()-an[1])/ft)
    # narrowest ring of the leg
    zs=np.arange(low+3,kn[2]-3,.5);w=[];d=[]
    for z in zs:
        r=le[np.abs(le[:,2]-z)<.9];w.append(np.ptp(r[:,0]) if len(r)>4 else np.nan);d.append(np.ptp(r[:,1]) if len(r)>4 else np.nan)
    i=np.nanargmin(np.array(w)*np.array(d));ad('narrowest ring over sole / foot length',nm,(zs[i]-low)/ft);ad('narrowest ring / knee height',nm,(zs[i]-low)/(kn[2]-low));ad('ring wide deep /foot',nm,w[i]/ft)
    ad('knee height / foot length',nm,(kn[2]-low)/ft)
    fr=le[le[:,1]<le[:,1].min()+ft*.55];ad('instep: skin height at mid foot /foot',nm,(le[(np.abs(le[:,1]-(le[le[:,2]<low+3][:,1].max()-ft*.45))<1)][:,2].max()-low)/ft)
print('%-46s'%'',*('%8s'%n for n in fs))
for k,r in rows.items():print('%-46s'%k,*('%8.3f'%r[n] if n in r else '       -' for n in fs))
