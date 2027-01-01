"""the side view of the bare face close up, painted and as a cut line, against accepted heroes. python3 pf.py"""
import sys;sys.argv=['h360.py']
exec(open('h360.py').read().split("if 'pic'")[0])
from PIL import Image,ImageDraw
C={'oriang':(119.3,13.42),'jopay':(141.56,16.38),'inggo':(123.73,13.9)}
im=Image.new('RGB',(1500,900),(255,255,255));d_=ImageDraw.Draw(im);col=dict(oriang=(220,40,30),jopay=(40,90,210),inggo=(30,150,60),before=(150,150,150))
E['before']=(np.load('t/b4/headj.npz',allow_pickle=True)['V'],tri(z['F']));C['before']=C['oriang'];q=np.linspace(-.02,1.75,240)
for k,xo in enumerate((.03,2.,4.)):
    for n,(v,t) in E.items():
        zc,h=C[n];s=h/13.42;y=np.full(len(q),60.)
        fr=t[v[t][:,:,1].max(1)<2];y=-60+ray(v,fr,np.c_[np.full(len(q),xo*s),np.full(len(q),-60.),zc+q*h],np.tile([0,1.,0],(len(q),1)),'near');yr=y[np.argmin(abs(q-1.2))]
        P=[(k*500+190+(a-yr)/h*480,850-b*470) for a,b in zip(y,q) if np.isfinite(a)];d_.line(P,fill=col[n],width=3)
        if k==0:
            f=lambda a,b:(lambda m:(round(float((y[m].min()-yr)/h*100),1),round(float(q[m][y[m].argmin()]),2)))((q>a)&(q<b)&np.isfinite(y));g=lambda a,b:(lambda m:(round(float((y[m].max()-yr)/h*100),1),round(float(q[m][y[m].argmax()]),2)))((q>a)&(q<b)&np.isfinite(y))
            print(f'{n:7} root {g(.85,1.15)} tip {f(.55,.85)} under nose {g(.42,.62)} upper lip {f(.33,.5)} lower lip {f(.24,.36)} dent {g(.13,.27)} chin {f(.04,.17)}')
im.save('t/pf1.png')
