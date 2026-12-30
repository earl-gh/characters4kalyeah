"""painted hair and painted head as one mesh with one sheet: join.py HAIR out.json out.png"""
import sys,json,base64,numpy as np;from PIL import Image
D=lambda s,t,n:np.frombuffer(base64.b64decode(s),t).reshape(-1,n)
e=lambda a,t:base64.b64encode(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes()).decode()
def join(O,fj,fp,base='hp.json',tex='head_c.png'):
    m=np.load(O+'_m.npz');h=json.load(open(base));v,n,u,T=D(h['v'],'f4',3),D(h['nn'],'f4',3),D(h['uv'],'f4',2),D(h['T'],'u4' if h.get('wide') else 'u2',3)
    U=m['u'].astype(float).copy();U[:,1]=1-U[:,1];U[:,0]=.5+U[:,0]/2;u=u*[.5,1]
    json.dump(dict(wide=1,v=e(np.r_[v,m['v']],'f4'),nn=e(np.r_[n,m['n']],'f4'),uv=e(np.r_[u,U],'f4'),T=e(np.r_[T,m['i']+len(v)],'u4')),open(fj,'w'))
    a=Image.new('RGB',(4096,2048));a.paste(Image.open(tex).convert('RGB').resize((2048,2048)),(0,0));a.paste(Image.open(O+'_c.png').convert('RGB').resize((2048,2048)),(2048,0));a.save(fp)
join(*sys.argv[1:4])
