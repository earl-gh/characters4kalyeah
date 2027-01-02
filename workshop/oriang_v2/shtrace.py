"""top line of the shoulders in cm: sheet (front and back figure), her model in the pose of the sheet, and the finished heroes as shares of neck to hip. python3 shtrace.py"""
import numpy as np,json,base64,sys
from PIL import Image
S=np.asarray(Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB')).astype(float);k=8.83
B='/home/user/characters4kalyeah/characters/'
def dec(s):return np.frombuffer(base64.b64decode(s),np.float32) if isinstance(s,str) else np.array(s,float)
def hero(f):
    N=json.load(open(f));H=dict(zip(N['K']['names'],np.array(N['K']['H']).reshape(-1,3)));V=dec(N['v']).reshape(-1,3);return N,H,V,np.array([str(q) for q in N['part']])
xs=np.arange(6,31,1.5)
bg=np.median(S[300:420,1180:1230],(0,1))
def sheet(cx,sg):
    o=[]
    for x in xs:
        c=int(round(cx+sg*x*k));col=S[400:900,c-1:c+2].mean(1);d=np.abs(col-bg).max(1);sat=col[:,0]-col[:,2];m=((d>26)|(sat>22));r=np.convolve(m,np.ones(14),'valid');i=np.where(r>=13)[0];o.append(152-(400+i[0]-98)/k if len(i) else np.nan)
    return np.array(o)
if __name__=='__main__':
    print('x       ',xs);fr=[sheet(1424,1),sheet(1424,-1),sheet(2304.5,1),sheet(2304.5,-1)]
    for n,a in zip(('front +','front -','back +','back -'),fr):print('sheet',n,a.round(1))
    N,H,V,p=hero(sys.argv[1] if len(sys.argv)>1 else 'site/oriang.json');ok=~np.array([any(t in q for t in('hair','head','sash','strap','ball','eye','bag','rope','pou','lash','sl_')) for q in p]);print(sorted(set(p)))
    for s in(1,-1):print('model',s,np.array([V[ok&(np.abs(V[:,0]*s-x)<.9)][:,2].max() if (ok&(np.abs(V[:,0]*s-x)<.9)).any() else np.nan for x in xs]).round(1))
    for h in('C01_Narda/polish/narda','C02_Jumong/polish/jumong','C03_Inggo/polish/inggo','C04_Jopay/polish/jopay',None):
        N,H,V,p=hero(B+h+'.json' if h else (sys.argv[1] if len(sys.argv)>1 else 'site/oriang.json'));t=H['neck_01'][2]-H['pelvis'][2];u=H['upperarm_l'];e=H['lowerarm_l'];ok=np.array([any(w in q for w in('arm','chest','body','tank','shirt','skin','psl')) for q in p])&(np.abs(V[:,1]-u[1])<9)
        q=[(V[ok&(np.abs(V[:,0]-x*t)<.9)][:,2].max()-H['neck_01'][2])/t if (ok&(np.abs(V[:,0]-x*t)<.9)).any() else np.nan for x in(.2,.25,.3,.35,.4,.45,.5,.55,.6)]
        ax=(e-u)/np.linalg.norm(e-u);W=V[ok&(np.abs((V-u)@ax)<1)&(V[:,0]>u[0]-6)];print((h or 'ORIANG')[:10],'joint x',(u[0]/t).round(2),'joint under neck',((H['neck_01'][2]-u[2])/t).round(3),'x/head',(u[0]/(N.get('hh') or 1)),'arm down deg',np.degrees(np.arctan2(u[2]-e[2],e[0]-u[0])).round(0),'top above joint',((V[ok&(np.abs(V[:,0]-u[0])<1)][:,2].max()-u[2])/t).round(3),'top line',np.round(q,3))
