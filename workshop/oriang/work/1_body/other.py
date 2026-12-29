import json,base64,numpy as np
from mj import out
C='__REPO__/characters/'
d=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def hero(k):
    f={'nar':'C01_Narda/polish/narda.json','jum':'C02_Jumong/polish/jumong.json','ing':'C03_Inggo/polish/inggo.json'}[k];J=json.load(open(C+f));p=np.array(J['part']);v=d(J['v'],'<f4').reshape(-1,3).astype(float);n=len(v);T=d(J['T'],'<u4' if len(d(J['T'],'u1'))//4%3==0 and d(J['T'],'<u4').max()<n else '<u2').reshape(-1,3).astype(int);sr=np.array(d(J['src'],'<i4') if isinstance(J['src'],str) else J['src']);p=p if len(p)==n else p[sr];return J,v,T,p,sr
if __name__=='__main__':
    for k in('nar','jum','ing'):
        J,v,T,p,sr=hero(k);c=np.array(J['eyes']['l']['c']);print(k,c,len(v),v[p=='head'].min(0).round(1),v[p=='head'].max(0).round(1));t=T[np.isin(p,['head','scalp'])[T].all(1)];u,i=np.unique(v.round(3),axis=0,return_inverse=True);i=i.ravel();u=u-[0,0,c[2]-133.1];out('o_%s.json'%k,u,np.c_[i[t],-np.ones(len(t),int)],np.tile([.55,.5,.46],(len(u),1)))
