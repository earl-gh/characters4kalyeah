"""closes the loop between the sheet and the game: t/fs.png (sheet) and t/fc.png (her face in game light), same frame, 40 dots a cm. Writes tone.npy, a soft map to multiply the paint with.
Only skin that is free of hair in both pictures speaks, the rest is filled from the other side and from around. python3 tonemap.py [strength]"""
import sys,os,numpy as np,cv2
from PIL import Image,ImageDraw
from scipy import ndimage as nd
k_=float(sys.argv[1]) if len(sys.argv)>1 else .9;D=20
rd=lambda f:cv2.resize(np.asarray(Image.open(f).convert('RGB')).astype(np.float32),(600,600),interpolation=cv2.INTER_AREA);S,M=rd('t/fs.png'),rd('t/fc.png')
q=lambda x,z:((x+15)*D,(145-z)*D);X,Z=np.meshgrid((np.arange(600)+.5)/D-15,145-(np.arange(600)+.5)/D);u=np.abs(X)
def poly(Ps):
    m=Image.new('L',(600,600),0);d=ImageDraw.Draw(m);[d.polygon([q(*p) for p in P],fill=255) for P in Ps];return np.asarray(m)>0
H=np.load('ha_q.npz');hv=H['V'];hf=H['F'][:,:4];hair=poly([hv[f[f>=0]][:,[0,2]] for f in hf if hv[f[f>=0]][:,1].mean()<1])
free=poly([[(-9.3,130),(-9.1,133.6),(-8.9,134.9),(-8.5,135.9),(-7.9,136.45),(-6.9,136.75),(-5.9,136.9),(-4.6,137.05),(-3.6,137.35),(-2.6,137.75),(-1.4,137.9),(-.6,137.25),(.2,137.5),(1.1,137.35),(2.4,138.3),(3.6,138.6),(4.5,137.7),(5.4,137.05),(6.6,136.85),(7.6,136.6),(8.4,136.0),(8.9,135.1),(9.1,133.6),(9.5,130),(9.5,127),(8.2,123.6),(5.8,121.3),(3.,119.8),(0,119.3),(-3,119.8),(-5.8,121.3),(-8.2,123.6),(-9.5,127)]])
h=np.load('headj.npz',allow_pickle=True);V,tg,row=h['V'],h['tag'],h['row'];eyes=[]
for s in'lr':k=np.where((tg=='eye'+s)&(row==3))[0];p=V[k][:,[0,2]];c=p.mean(0);eyes.append(p[np.argsort(np.arctan2(p[:,1]-c[1],p[:,0]-c[0]))])
eye=poly(eyes);e=lambda m,cm:nd.distance_transform_edt(m)>cm*D
ok=e(free,.25)&(e(free,.95)|(Z<136.6))&e(~hair,.75)&(e(~eye,.05)|e(eye,.08))
L=np.log(np.clip(S,10,255))-np.log(np.clip(M,10,255))
# a dot is compared with its near surroundings: fine lines may sit half a mm apart without harm
g=lambda a,cm:nd.gaussian_filter(a,cm*D)
def soft(cm):w=g(ok*1.,cm);return np.stack([g(L[...,i]*ok,cm) for i in range(3)],-1)/np.maximum(w,1e-6)[...,None],w
R=None
ne=np.clip(nd.gaussian_filter(nd.binary_dilation(eye,iterations=12)*1.,5)+.7,0,1)[...,None];ed_=np.clip((u-(np.interp(Z,[119,121,123,125,128,136],[1,6,8.1,9.3,10.1,9.8])-3.1))/1.9,0,1)[...,None]
co=np.clip(1.6-np.minimum(np.hypot(X-4.7,Z-124.8),np.hypot(X+3.9,Z-124.35))/.8,0,1)[...,None];ne=np.maximum(ne,co)      # the corners of the mouth: there red and yellow are faults too
for cm in(6.,2.5,1.,.45,.2,.11):
    a,w=soft(cm);t=np.clip(w*2.2-.3,0,1)[...,None]
    if cm<2:a=ne*a+(1-ne)*a.mean(2,keepdims=True)      # small things only get lighter or darker, never another color
    if R is None:R=a
    else:
        d_=(a-R)*t;lim=.5 if cm>.9 else .26+.35*co;d_=d_*(co if cm<.15 else 1);R=R+np.clip(d_,-lim-.1,lim)
O=np.load('tone.npy') if os.path.exists('tone.npy') else 0
g0_=np.median(R[ok],0);R=R*(1-.75*ed_)+(.3*R.mean(2,keepdims=True)+.7*g0_)*.75*ed_      # the painted rim of the cheeks stays soft, from the side it is no rim
T=np.clip(O+k_*R,np.where(eye[...,None],np.log(.12),np.log([.35,.30,.28])),np.log([1.2,1.24,1.28])+np.clip((125-g(S.mean(2),.1))/40,0,1)[...,None]*np.log(2.));T=np.stack([g(T[...,i],.03) for i in range(3)],-1).astype(np.float32)
# along the line of the lips, toward the corners, the light edge of the lower lip takes the tone of the skin just below it, never more
ll=np.interp(X,[-4.15,-3.5,-3,-2,-1,0,1,2,3,4,4.5,4.95],[124.62,124.5,124.4,124.17,124.06,124.02,124.1,124.3,124.5,124.76,124.95,125.1]);dn=ll-Z
wl=np.clip((.42-dn)/.12,0,1)*np.clip((dn+.05)/.05,0,1)*np.clip((np.abs(X-.4)-1.6)/1.,0,1)*np.clip((4.75-np.abs(X-.4))/.5,0,1);r_=np.clip(((145-(ll-.5))*D).astype(int),0,599);B_=T[r_,np.arange(600)[None].repeat(600,0)]
B_=np.stack([nd.gaussian_filter1d(B_[...,i],3,axis=1) for i in range(3)],-1);T=(T+(np.minimum(0,(B_-T).mean(2)+.06)*wl)[...,None]).astype(np.float32)
import sys
if len(sys.argv)<2 or float(sys.argv[1])>0:np.save('tone.npy',T);np.save('tone0.npy',np.median(T[e(ok,.5)],0))      # strength 0 only measures
E=np.abs(S-M).mean(2);r=lambda m:round(float(E[m].mean()),1);print('mean difference of 255: skin',r(ok),'eyes',r(eye),'| over 20:',round(float((E[ok]>20).mean()*100),1),'% of the skin. mean tone sheet',S[ok].mean(0).round(),'game',M[ok].mean(0).round())
for n,m in(('white',(M.mean(2)>95)),('iris',M.mean(2)<=95)):m=m&e(eye,.1);print(n,'sheet',S[m].mean(0).round(),'game',M[m].mean(0).round())
Image.fromarray(np.hstack([S,M,np.exp(T)*150,ok[...,None]*S]).clip(0,255).astype(np.uint8)).save('t/tone.png')
