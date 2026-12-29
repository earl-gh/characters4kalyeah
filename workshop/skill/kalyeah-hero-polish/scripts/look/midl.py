import json,base64,numpy as np
def load(f):
    J=json.load(open(f));d=lambda s,t:np.frombuffer(base64.b64decode(s),t);return J,d(J['v'],np.float32).reshape(-1,3).astype(float),d(J['nn'],np.float32).reshape(-1,3).astype(float),d(J['T'],np.uint16).reshape(-1,3).astype(int),d(J['src'],np.int32),np.array(J['part'],object)
if __name__=='__main__':
    for n,f in (('jum','../new_jum/site/jumong.json'),('ing','../new_ing/site/inggo.json'),('nar','../new_nrd/site/narda.json')):
        J,v,nn,T,sr,part=load(f);e=np.array(J['eyes']['l']['c']);k=(part=='head')&(abs(v[:,0])<.12)&(v[:,1]<-4)&(v[:,2]<e[2]+6)&(v[:,2]>e[2]-13)
        q=np.unique((v[k]-[0,0,e[2]]).round(2),axis=0);q=q[np.argsort(-q[:,2])];print(n,'eye',e,'verts',len(q));print(' '.join(f'{z:.2f}:{y:.2f}' for x,y,z in q))
